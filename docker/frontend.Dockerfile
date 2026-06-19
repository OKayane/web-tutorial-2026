FROM node:22-bookworm-slim

# pnpm の対話型プロンプトを抑制する
ENV CI=true

# corepack を有効化して pnpm を使えるようにする 
# corepack(https://nodejs.org/api/corepack.html) は Node.js v16.9.0 以降に同梱されているパッケージマネージャ管理ツール
#   - corepack enable: pnpm コマンドを利用可能にする
#   - corepack prepare pnpm@11.1 --activate: pnpm を事前ダウンロード + キャッシュしてデフォルト設定
RUN corepack enable && corepack prepare pnpm@11.1 --activate

WORKDIR /opt/frontend

# 依存定義をコピーしてインストール。 pnpm-workspace.yaml の allowBuilds 設定が
# pnpm install 実行時に有効になるよう、 依存ファイル群と一緒に先にコピーする。
COPY frontend/package.json frontend/pnpm-lock.yaml frontend/pnpm-workspace.yaml ./
# --frozen-lockfile: pnpm-lock.yaml を厳密に守ってインストール (CI でも同じ挙動)
RUN pnpm install --frozen-lockfile

# アプリのソースをコピー
COPY frontend ./

EXPOSE 3000

# 開発サーバーを起動。
# --hostname 0.0.0.0: デフォルトの localhost (127.0.0.1) ではコンテナ外から届かないので 0.0.0.0 で待ち受け
CMD ["pnpm", "dev", "--hostname", "0.0.0.0"]