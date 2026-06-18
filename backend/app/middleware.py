"""カスタムミドルウェア。"""

import time
import uuid

import structlog
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.types import ASGIApp

logger = structlog.get_logger()


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """リクエストごとにリクエスト ID を付与し、アクセスログを出力する。"""

    def __init__(self, app: ASGIApp) -> None:
        super().__init__(app)

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        # リクエストごとにランダムな UUID を生成 (高カーディナリティで追跡に最適)
        request_id = str(uuid.uuid4())

        # FastAPI (uvicorn) はリクエストを処理する worker を再利用するため、 前のリクエストの contextvars を消去する
        structlog.contextvars.clear_contextvars()

        # contextvars にバインドした値は、 このリクエスト処理中のあらゆるログに自動でマージされる
        # (エンドポイント内で logger.info("something") を呼んでも request_id が自動で含まれる)
        structlog.contextvars.bind_contextvars(request_id=request_id)

        # 処理時間の計測開始
        start_time = time.perf_counter()

        # リクエスト処理を実行
        response = await call_next(request)

        # 処理時間を計算 (パフォーマンス監視の基本。 レスポンスが遅いエンドポイントを特定するのに使う)
        duration_ms = round((time.perf_counter() - start_time) * 1000, 2)

        # レスポンスヘッダにリクエスト ID を追加。
        # フロントが「このリクエストでエラーが出た」と問い合わせるときに、 このヘッダの値を伝えれば
        # バックエンドのログをピンポイントで特定できる
        response.headers["X-Request-ID"] = request_id

        # アクセスログを出力
        await logger.ainfo(
            "request_completed",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=duration_ms,
        )

        return response
