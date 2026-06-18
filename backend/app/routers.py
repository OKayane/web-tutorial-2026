from app import auth
from app.model import Role, User
from app.schemas import UserCreate, UserRead, UserUpdate
from app.session import get_session
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

router = APIRouter()


@router.post(
    "/users/",
    response_model=UserRead,
    # 作成時は 201 (REST の慣習)。 デフォルトは 200
    status_code=status.HTTP_201_CREATED,
)
def create_user(
    data: UserCreate,
    # Depends(get_session): FastAPI の依存性注入。
    # リクエストのたびに get_session() が呼ばれて セッションが渡され、 レスポンス返却後に自動でクローズされる。
    # I/Oと密結合するインスタンスは関数の外でnewして引数で渡すのがベストプラクティス。(動作確認やテストがしやすくなる)
    session: Session = Depends(get_session),
) -> User:
    # ユーザー名の重複チェック (Chapter 3 で学んだ SQLAlchemy 2.x の SELECT 構文)
    # session.execute(...): クエリの実行。実行結果を返す。
    existing = session.execute(
        # select(User).where(...): クエリの組み立て
        select(User).where(User.username == data.username)
        # .scalar_one_or_none(): 実行結果から単一の値を取得 (無ければ None, 2件以上で例外)
    ).scalar_one_or_none()
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Username '{data.username}' is already taken",
        )

    # role_ids から Role を取得 (存在しない id があれば 404)
    roles: list[Role] = []
    for role_id in data.role_ids:
        role = session.execute(
            select(Role).where(Role.id == role_id)
        ).scalar_one_or_none()
        if role is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Role not found (id={role_id})",
            )
        roles.append(role)

    user = User(
        username=data.username,
        hashed_password=auth.hash_password(data.password),
        avatar_url=data.avatar_url,
        roles=roles,
    )
    session.add(user)
    session.commit()
    # commit 後に user を DB から再読み込み。
    # id, created, updated など、DB側で自動的に決まる値がモデルインスタンスに反映される
    session.refresh(user)
    # response_model=UserRead により、 SQLAlchemy のモデルを return しても FastAPI が UserRead に変換して返す
    return user


@router.get("/users/{user_id}", response_model=UserRead)
def read_user(
    user_id: int,
    session: Session = Depends(get_session),
) -> User:
    user = session.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User not found (id={user_id})",
        )
    return user


@router.get("/users/", response_model=list[UserRead])
def read_users(
    # クエリパラメータとして受け取り、 デフォルト値あり
    skip: int = 0,
    limit: int = 100,
    session: Session = Depends(get_session),
) -> list[User]:
    users = (
        session.execute(
            select(User).offset(skip).limit(limit).order_by(User.id)
            # .scalars().all(): ヒットしたレコードを全件取得
        )
        .scalars()
        .all()
    )
    return list(users)


@router.patch("/users/{user_id}", response_model=UserRead)
def update_user(
    user_id: int,
    data: "UserUpdate",
    session: Session = Depends(get_session),
) -> User:
    user = session.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User not found (id={user_id})",
        )

    # UserUpdate のフィールドはすべて Optional なので、 指定されたフィールドだけを更新する
    if data.password is not None:
        user.hashed_password = auth.hash_password(data.password)
    if data.avatar_url is not None:
        user.avatar_url = data.avatar_url
    if data.role_ids is not None:
        roles: list[Role] = []
        for role_id in data.role_ids:
            role = session.execute(
                select(Role).where(Role.id == role_id)
            ).scalar_one_or_none()
            if role is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Role not found (id={role_id})",
                )
            roles.append(role)
        # 多対多リレーションを丸ごと差し替え。 SQLAlchemy が中間テーブル user_roles の差分を計算して自動で INSERT / DELETE してくれる
        user.roles = roles

    session.add(user)
    session.commit()
    session.refresh(user)
    return user


# status_code=204 No Content: 削除成功時はボディなしが REST の慣習
@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    session: Session = Depends(get_session),
) -> None:  # None: レスポンスボディが無いので戻り値も None
    user = session.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User not found (id={user_id})",
        )
    # User モデルの cascade="all, delete-orphan" 設定により、 紐づく Items も自動削除される
    session.delete(user)
    session.commit()
