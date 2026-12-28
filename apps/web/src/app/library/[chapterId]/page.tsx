"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { api, type Card } from "@/lib/api";

export default function ChapterPage() {
  const params = useParams<{ chapterId: string }>();
  const [items, setItems] = useState<Card[]>([]);

  useEffect(() => {
    api.chapterPassages(params.chapterId).then((data) => setItems(data.items));
  }, [params.chapterId]);

  return (
    <AppShell>
      <main className="mx-auto w-full max-w-3xl px-5 py-8">
        <Link href="/library" className="text-sm text-[var(--ww-muted)]">
          ← Library
        </Link>
        <div className="mt-6 space-y-6">
          {items.map((card) => (
            <Link key={card.id} href={`/study/${card.id}`} className="block rounded-2xl border border-[var(--ww-line)] p-5">
              <p className="text-xs text-[var(--ww-gold)]">{card.stable_ref}</p>
              <p className="tamil mt-2 text-xl">{card.original_text}</p>
              <p className="mt-2 text-sm text-[var(--ww-muted)]">{card.translation?.text}</p>
            </Link>
          ))}
        </div>
      </main>
    </AppShell>
  );
}
