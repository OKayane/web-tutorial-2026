FROM python:3.12-slim

# uv の公式イメージから uv バイナリだけを取り出す
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /uvx /bin/

# 作業ディレクトリ
WORKDIR /opt/backend

# 依存定義をコピーして先にインストール
# --locked: uv.lock が pyproject.toml と整合していることを検証
# --no-install-project: アプリ自身のコード (app/) はまだインストールせず、
#                       ソース変更時に依存の再インストールが走らないようにする
COPY backend/pyproject.toml backend/uv.lock backend/.python-version ./
RUN uv sync --locked --no-install-project

# アプリのソースコードをコピー
COPY backend/app /opt/backend/app

# Uvicorn を起動。 --reload はファイル変更を検知して自動再起動する開発用フラグ
CMD ["uv", "run", "uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"]