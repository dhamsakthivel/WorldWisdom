"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { api, type Card } from "@/lib/api";
import { t, type Lang } from "@/lib/i18n";
import { ensureToken, readPrefs } from "@/lib/session";

export default function BookmarksPage() {
  const [lang, setLang] = useState<Lang>("en");
  const [items, setItems] = useState<Card[]>([]);

  useEffect(() => {
    setLang(readPrefs().language);
    ensureToken()
      .then((token) => api.bookmarks(token))
      .then((data) => setItems(data.items));
  }, []);

  return (
    <AppShell>
      <main className="mx-auto w-full max-w-3xl px-5 py-8">
        <h1 className="editorial text-4xl">{t(lang, "bookmarks.title")}</h1>
        {items.length === 0 && <p className="mt-6 text-[var(--ww-muted)]">{t(lang, "bookmarks.empty")}</p>}
        <div className="mt-6 space-y-4">
          {items.map((card) => (
            <Link key={card.id} href={`/study/${card.id}`} className="block rounded-2xl border border-[var(--ww-line)] p-4">
              <p className="text-xs text-[var(--ww-gold)]">{card.stable_ref}</p>
              {card.headline && <p className="editorial mt-2 text-xl">{card.headline}</p>}
              <p className="tamil mt-2">{card.original_text}</p>
            </Link>
          ))}
        </div>
      </main>
    </AppShell>
  );
}
