"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { t, type Lang } from "@/lib/i18n";
import { readPrefs } from "@/lib/session";

export default function GamePage() {
  const [lang, setLang] = useState<Lang>("en");
  useEffect(() => setLang(readPrefs().language), []);
  return (
    <AppShell>
      <main className="mx-auto w-full max-w-3xl px-5 py-8">
        <h1 className="editorial text-4xl">{t(lang, "game.title")}</h1>
        <p className="mt-4 max-w-2xl leading-relaxed text-[var(--ww-muted)]">{t(lang, "game.body")}</p>
      </main>
    </AppShell>
  );
}
