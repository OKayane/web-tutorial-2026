from collections.abc import Generator

from app.config import env
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

engine = create_engine(env.database_url)
SessionLocal = sessionmaker(autocommit=False, autoflush=True, bind=engine)


# FastAPI の依存性注入 (Depends) で使うことを想定したジェネレータ関数。
# yield で セッションを渡し、 リクエスト処理が終わったら finally で必ず close する。
# Chapter 5 (CRUD) で def some_route(session: Session = Depends(get_session)) のように使う
def get_session() -> Generator[Session, None, None]:
    """1 リクエスト 1 セッションで使うジェネレータ。
    後の章で FastAPI の `Depends` と組み合わせて使う。
    """
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
