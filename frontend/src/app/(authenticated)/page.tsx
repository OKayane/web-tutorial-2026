// ファイル名が `page.tsx` だと、Next.js は コンポーネントを 1 つのページとして扱います
import Link from "next/link";
import { Counter } from "@/components/Counter";
import { Button } from "@/components/ui/button";
import { redirect } from "next/navigation";

export default function HomePage() {
  // 認証済みユーザーのトップはアイテム管理画面とする
  redirect("/items");
}
