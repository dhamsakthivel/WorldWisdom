"use client";

import { useEffect, useState } from "react";
import type { Card } from "@/lib/api";
import { t, type Lang } from "@/lib/i18n";
import { downloadWisdomCard } from "@/lib/shareCard";
import { readPrefs } from "@/lib/session";

export function ShareActions({ card }: { card: Card }) {
  const [lang, setLang] = useState<Lang>("en");
  const [showOriginal, setShowOriginal] = useState(false);

  useEffect(() => {
    setLang(readPrefs().language);
  }, []);
  const verseClass = card.original_language === "ta" ? "tamil" : "";

  return (
    <div className="mt-6">
      <button className="text-sm text-[var(--ww-muted)]" onClick={() => setShowOriginal((value) => !value)} aria-expanded={showOriginal}>
        {showOriginal ? t(lang, "card.hideOriginal") : t(lang, "card.original")}
      </button>
      {showOriginal && <p className={`${verseClass} mt-3 text-xl leading-snug`}>{card.original_text}</p>}
      <div className="mt-8 flex flex-wrap gap-3">
        <button
          className="rounded-full bg-[var(--ww-gold)] px-5 py-3 text-[var(--ww-forest)]"
          onClick={() => downloadWisdomCard(card, lang)}
        >
          {t(lang, "share.download")}
        </button>
      </div>
    </div>
  );
}
