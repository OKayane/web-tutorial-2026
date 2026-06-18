from app.model import RoleType
from pydantic import BaseModel, ConfigDict

# ===== Role =====


class RoleRead(BaseModel):
    """レスポンスで返す Role"""

    id: int
    name: RoleType

    # SQLAlchemy のモデル (= ORM オブジェクト) からも model_validate(...) できるようにする
    model_config = ConfigDict(from_attributes=True)


# ===== User =====


# username / avatar_url は Create / Read で共通なので、 ベースクラスにまとめて DRY 原則に従う
class UserBase(BaseModel):
    """User の共通フィールド (Create / Read で共有)"""

    username: str
    avatar_url: str | None = None


# password は UserCreate のみに置く (平文パスワードはレスポンスに含めない)
class UserCreate(UserBase):
    """POST /api/v1/users/ のリクエストボディ"""

    password: str
    role_ids: list[int]


# 全フィールドが Optional: 部分更新 (クライアントが password だけ変えたい等) に対応する
class UserUpdate(BaseModel):
    """PATCH /api/v1/users/{user_id} のリクエストボディ"""

    password: str | None = None
    avatar_url: str | None = None
    role_ids: list[int] | None = None


class UserRead(UserBase):
    """GET レスポンスとして返す User"""

    id: int
    roles: list[RoleRead]

    # from_attributes=True で SQLAlchemy のモデルから直接 Pydantic モデルに変換できるようにする
    # UserRead.model_validate(user_orm_instance) のような使い方
    model_config = ConfigDict(from_attributes=True)


class UserLogin(BaseModel):
    """POST /api/v1/login のリクエストボディ"""

    username: str
    password: str


class ItemCreate(BaseModel):
    """POST /api/v1/items/ のリクエストボディ"""

    title: str
    content: str


class ItemUpdate(BaseModel):
    """PATCH /api/v1/items/{item_id} のリクエストボディ"""

    title: str | None = None
    content: str | None = None


class ItemRead(BaseModel):
    """GET レスポンスとして返す Item"""

    id: int
    user_id: int
    title: str
    content: str

    model_config = ConfigDict(from_attributes=True)
