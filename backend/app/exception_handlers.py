"""グローバルな例外ハンドラ。"""

import structlog
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

logger = structlog.get_logger()


def register_exception_handlers(app: FastAPI) -> None:
    """FastAPI アプリにカスタム例外ハンドラを登録する。"""

    # FastAPI の他のハンドラ (HTTPException 用など) で 処理されなかった全ての例外をキャッチする
    @app.exception_handler(Exception)
    async def unhandled_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        """未処理の例外をキャッチし、500 を返す。

        - ユーザーには汎用メッセージだけ返す(スタックトレースを漏らさない)
        - ログにはスタックトレース含む詳細を残す
        """
        logger.error(
            "unhandled_exception",
            exc_type=type(exc).__name__,
            exc_message=str(exc),
            exc_info=exc,  # structlog がスタックトレースを整形して JSON に含めてくれる
        )
        # レスポンスは汎用メッセージだけ。 攻撃者にバグの詳細 (ファイルパス・変数の値など) を教えない
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal Server Error"},
        )
