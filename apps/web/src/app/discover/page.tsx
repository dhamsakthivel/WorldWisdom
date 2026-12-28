"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { api } from "@/lib/api";
import { t, type Lang } from "@/lib/i18n";
import { readPrefs } from "@/lib/session";

export default function DiscoverPage() {
  const [lang, setLang] = useState<Lang>("en");
  const [topics, setTopics] = useState<{ id: string; name_en: string; name_ta?: string; name_hi?: string }[]>([]);

  useEffect(() => {
    setLang(readPrefs().language);
    api.topics().then((data) => setTopics(data.items));
  }, []);

  return (
    <AppShell>
      <main className="mx-auto w-full max-w-4xl px-5 py-8">
        <h1 className="editorial text-4xl">{t(lang, "discover.title")}</h1>
        <p className="mt-3 max-w-2xl text-[var(--ww-muted)]">
          Life topics connect teachings without treating traditions as identical. Search remains available for direct passage lookup.
        </p>
        <div className="mt-8 grid gap-3 sm:grid-cols-2">
          {topics.map((topic) => (
            <Link key={topic.id} href={`/search?q=${encodeURIComponent(topic.name_en)}`} className="rounded-2xl border border-[var(--ww-line)] p-5">
              <p className="editorial text-2xl">{lang === "ta" ? topic.name_ta : lang === "hi" ? topic.name_hi : topic.name_en}</p>
              {lang !== "en" && <p className="mt-1 text-sm text-[var(--ww-muted)]">{topic.name_en}</p>}
            </Link>
          ))}
        </div>
      </main>
    </AppShell>
  );
}
