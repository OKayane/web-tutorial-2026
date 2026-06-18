from pydantic_settings import BaseSettings


# BaseSettings: pydantic-settings の基底クラス。
# インスタンス化時に環境変数を自動で読み込んでフィールドにセットする。
# pydantic-settings は大文字小文字を区別しないので、 db_user は環境変数 DB_USER とマッチする
class Environment(BaseSettings):
    """環境変数から読み込まれる設定オブジェクト"""

    db_user: str
    db_password: str
    db_host: str
    db_port: str
    db_name: str

    # @property で SQLAlchemy 用の接続 URL を1箇所にまとめる。
    # Alembic からも FastAPI アプリからも同じロジックが使える
    @property
    def database_url(self) -> str:
        """SQLAlchemy 用の接続 URL を組み立てる"""
        return f"postgresql+psycopg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"


# 引数なしで初期化できるが、mypy/Pylance はそれを認識できないので `type: ignore[call-arg]` で警告を抑制する
env = Environment()  # type: ignore[call-arg]
