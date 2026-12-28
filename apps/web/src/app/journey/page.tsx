"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { api } from "@/lib/api";
import { t, type Lang } from "@/lib/i18n";
import { ensureToken, readPrefs } from "@/lib/session";

export default function JourneyPage() {
  const [lang, setLang] = useState<Lang>("en");
  const [ordinal, setOrdinal] = useState<number | null>(null);

  useEffect(() => {
    setLang(readPrefs().language);
    ensureToken()
      .then((token) => api.me(token))
      .then((me) => setOrdinal(me.progress?.ordinal ?? null));
  }, []);

  return (
    <AppShell>
      <main className="mx-auto w-full max-w-3xl px-5 py-8">
        <h1 className="editorial text-4xl">{t(lang, "journey.title")}</h1>
        <p className="mt-4 max-w-2xl leading-relaxed text-[var(--ww-muted)]">{t(lang, "journey.body")}</p>
        <div className="mt-8 rounded-3xl border border-[var(--ww-line)] p-6">
          <p className="text-sm text-[var(--ww-muted)]">Last read</p>
          <p className="editorial mt-2 text-3xl">{ordinal ? `Thirukkural ${ordinal}` : "Not started"}</p>
        </div>
        <p className="mt-6 text-sm text-[var(--ww-muted)]">{t(lang, "guest.sync")}</p>
      </main>
    </AppShell>
  );
}
