import { NextRequest, NextResponse } from "next/server";

// 認証なしでアクセスできるパス。 matcher に含まれていても明示的に通す
const PUBLIC_PATHS = ["/login"];

export function proxy(request: NextRequest) {
  const { pathname } = request.nextUrl;

  // 公開パスはそのまま通す
  if (PUBLIC_PATHS.some((p) => pathname === p || pathname.startsWith(`${p}/`))) {
    return NextResponse.next();
  }

  // Cookie の有無のチェックだけ。 JWT の decode / 署名検証は backend に任せる。 (検証ロジックを2箇所で持たない)
  const hasToken = request.cookies.has("access_token");

  if (!hasToken) {
    const loginUrl = new URL("/login", request.url);
    return NextResponse.redirect(loginUrl);
  }

  return NextResponse.next();
}

// Next.js の内部パス・画像系の静的アセットは除外する (無駄なオーバーヘッドを避ける)
export const config = {
  // matcher: proxy でアクセスを制限するパスを正規表現で指定
  matcher: [
    "/((?!_next/static|_next/image|favicon.ico|.*\\.png$|.*\\.jpg$|.*\\.svg$).*)",
  ],
};