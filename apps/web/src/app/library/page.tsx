"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { api, type ChapterItem, type WorkItem } from "@/lib/api";
import { t, type Lang } from "@/lib/i18n";
import { readPrefs } from "@/lib/session";

export default function LibraryPage() {
  const [lang, setLang] = useState<Lang>("en");
  const [works, setWorks] = useState<WorkItem[]>([]);
  const [chapters, setChapters] = useState<ChapterItem[]>([]);

  useEffect(() => {
    setLang(readPrefs().language);
    api.works().then((data) => setWorks(data.items));
    api.chapters("work.thirukkural").then((data) => setChapters(data.items));
  }, []);

  return (
    <AppShell>
      <main className="mx-auto w-full max-w-5xl px-5 py-8">
        <h1 className="editorial text-4xl">{t(lang, "library.title")}</h1>
        <section className="mt-8">
          <h2 className="text-xl">Thirukkural · திருக்குறள்</h2>
          <div className="mt-4 grid gap-3 md:grid-cols-2">
            {chapters.map((chapter) => (
              <Link key={chapter.id} href={`/library/${chapter.id}`} className="rounded-2xl border border-[var(--ww-line)] p-4">
                <p className="text-xs text-[var(--ww-muted)]">Chapter {chapter.number}</p>
                <p className="tamil mt-1 text-lg">{chapter.title_original}</p>
                <p className="text-sm text-[var(--ww-muted)]">{chapter.title_en}</p>
              </Link>
            ))}
          </div>
        </section>
        <section className="mt-12">
          <h2 className="text-xl">Catalog</h2>
          <ul className="mt-4 divide-y divide-[var(--ww-line)]">
            {works.map((work) => (
              <li key={work.id} className="flex items-center justify-between py-3">
                <div>
                  <p>{work.title}</p>
                  <p className="text-sm text-[var(--ww-muted)]">{work.author}</p>
                </div>
                <span className="text-xs text-[var(--ww-muted)]">{work.available ? "Open" : t(lang, "library.coming")}</span>
              </li>
            ))}
          </ul>
        </section>
      </main>
    </AppShell>
  );
}
