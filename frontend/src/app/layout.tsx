import type { Metadata } from "next";
import { Inter, Noto_Sans_JP, Geist_Mono } from "next/font/google";  // <- 追加
import "./globals.css";

/* 追加 -->*/
// Inter: 英数字用の sans-serif。 <body> 全体や見出しなど通常テキスト用。
// Inter({ subsets, variable }) の戻り値は、 指定した CSS 変数 (--font-inter) を
// 有効化するためのクラス名とフォント設定を一括で扱う Wrapper。
// subsets: ["latin"] = 取り込むサブセット (latin は基本ラテン文字)
const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
});

// Noto_Sans_JP: 日本語用の sans-serif。 Inter は日本語グリフを持たないので組み合わせる。
// 日本語グリフはフォントファイル本体に含まれているので subsets: ["latin"] だけで OK
const notoSansJP = Noto_Sans_JP({
  subsets: ["latin"],
  variable: "--font-noto-sans-jp",
});

// Geist_Mono: コード表示用の monospace。 <code> や <pre> で使われる
const geistMono = Geist_Mono({
  subsets: ["latin"],
  variable: "--font-geist-mono",
});
/* <-- 追加 */

export const metadata: Metadata = {
  title: "Web Tutorial v2",
  description: "Next.js + Tailwind + shadcn/ui のチュートリアル",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    // 各フォントの .variable は「CSS 変数を有効化するクラス名」を返す。
    // テンプレートリテラルで連結して <html> に渡すと 3 つの CSS 変数が同時に有効になる
    <html
      lang="ja"
      className={`${inter.variable} ${notoSansJP.variable} ${geistMono.variable}`}
    >
      <body>{children}</body>
    </html>
  );
}