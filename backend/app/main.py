from app.exception_handlers import register_exception_handlers
from app.logging_config import setup_logging
from app.middleware import RequestLoggingMiddleware
from app.routers import router
from fastapi import FastAPI

setup_logging()
app = FastAPI()

app.add_middleware(RequestLoggingMiddleware)
# カスタム例外ハンドラ (補足されていないエラーが発生した際に、ログを出しつつ安全なレスポンスを返す)
register_exception_handlers(app)

# /api/v1 プレフィックスでルーターを登録。
# こうしておくことで、APIのインターフェースを変更したい場合に破壊的変更を行わず v2(`/api/v2/...`) を用意する運用ができる
app.include_router(router, prefix="/api/v1")


# ヘルスチェック用にルートだけ残す。実際のリソース操作はすべて router 側に集約する
@app.get("/")
def read_root():
    return {"message": "Hello World"}
