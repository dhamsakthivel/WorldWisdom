"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { api, type Card } from "@/lib/api";
import { t, type Lang } from "@/lib/i18n";
import { readPrefs } from "@/lib/session";

function SearchInner() {
  const params = useSearchParams();
  const [lang, setLang] = useState<Lang>("en");
  const [q, setQ] = useState(params.get("q") || "");
  const [items, setItems] = useState<Card[]>([]);

  async function run(query: string) {
    if (!query.trim()) return;
    const data = await api.search(query.trim(), readPrefs().language);
    setItems(data.items);
  }

  useEffect(() => {
    setLang(readPrefs().language);
    if (params.get("q")) run(params.get("q") || "");
  }, [params]);

  return (
    <AppShell>
      <main className="mx-auto w-full max-w-3xl px-5 py-8">
        <h1 className="editorial text-4xl">{t(lang, "search.placeholder")}</h1>
        <form
          className="mt-6 flex gap-2"
          onSubmit={(event) => {
            event.preventDefault();
            run(q);
          }}
        >
          <input
            value={q}
            onChange={(event) => setQ(event.target.value)}
            className="flex-1 rounded-full border border-[var(--ww-line)] bg-transparent px-4 py-3"
            placeholder={t(lang, "search.placeholder")}
          />
          <button className="rounded-full bg-[var(--ww-forest)] px-5 py-3 text-[var(--ww-ivory)]">Search</button>
        </form>
        <div className="mt-8 space-y-4">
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

export default function SearchPage() {
  return (
    <Suspense>
      <SearchInner />
    </Suspense>
  );
}
