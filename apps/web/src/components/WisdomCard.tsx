"use client";

import Link from "next/link";
import { useState } from "react";
import { assetUrl, type Card } from "@/lib/api";
import { t, type Lang } from "@/lib/i18n";
import { downloadWisdomCard } from "@/lib/shareCard";

function Icon({ path }: { path: string }) {
  return (
    <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
      <path d={path} strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export function WisdomCard({
  card,
  lang,
  bookmarked,
  showOriginalDefault,
  onBookmark,
}: {
  card: Card;
  lang: Lang;
  bookmarked: boolean;
  showOriginalDefault: boolean;
  onBookmark: () => void;
}) {
  const [speaking, setSpeaking] = useState(false);
  const [showOriginal, setShowOriginal] = useState(showOriginalDefault);
  const [sharing, setSharing] = useState(false);
  const reviewed = card.visual_status === "approved_pilot";
  const image = assetUrl(card.visual_asset_url || card.background_image);
  const verseClass = card.original_language === "ta" ? "tamil" : "";

  function speak() {
    if (typeof window === "undefined" || !window.speechSynthesis) return;
    if (speaking) {
      window.speechSynthesis.cancel();
      setSpeaking(false);
      return;
    }
    const spoken = reviewed
      ? `${card.headline}. ${card.simple_meaning?.body || ""}. ${card.practical_takeaway || ""}. ${card.original_text}`
      : card.original_text;
    const utterance = new SpeechSynthesisUtterance(spoken);
    utterance.lang = lang === "ta" ? "ta-IN" : lang === "hi" ? "hi-IN" : "en-IN";
    utterance.onend = () => setSpeaking(false);
    setSpeaking(true);
    window.speechSynthesis.speak(utterance);
  }

  async function share() {
    setSharing(true);
    try {
      await downloadWisdomCard(card, lang);
    } catch {
      const url = `${window.location.origin}${card.share_path}`;
      const text = `${card.headline || card.stable_ref}\n\n${card.simple_meaning?.body || card.original_text}\n${url}`;
      if (navigator.share) await navigator.share({ title: card.headline || card.stable_ref, text, url });
      else await navigator.clipboard.writeText(text);
    } finally {
      setSharing(false);
    }
  }

  return (
    <article className="flex min-h-full snap-start items-center justify-center px-3 py-3 md:px-8 md:py-6">
      <div className="flex w-full max-w-xl flex-col overflow-hidden rounded-[28px] border border-[var(--ww-line)] bg-[var(--ww-surface)] shadow-[0_18px_50px_rgba(16,40,32,0.12)] md:max-w-2xl">
        <div className={`relative w-full overflow-hidden bg-[var(--ww-forest)] ${showOriginal ? "h-[26vh] max-h-[220px] min-h-[160px]" : "h-[34vh] max-h-[280px] min-h-[200px]"} md:h-[380px] md:max-h-none`}>
          <img src={image} alt={card.visual_concept || card.stable_ref} className="h-full w-full object-cover" />
          {card.visual_format === "comparison" || card.visual_format === "sequence" ? (
            <div className="absolute inset-x-0 bottom-0 flex gap-1 bg-[linear-gradient(180deg,transparent,rgba(16,40,32,0.72))] px-3 pb-3 pt-8">
              {(card.visual_panels || []).slice(0, 4).map((panel) => (
                <span key={panel.label.en} className="rounded-full bg-black/35 px-2 py-1 text-[11px] text-[var(--ww-ivory)]">
                  {panel.label[lang] || panel.label.en}
                </span>
              ))}
            </div>
          ) : null}
        </div>
        <div className="flex flex-col gap-2 px-5 py-4">
          <div className="flex items-start justify-between gap-3">
            <p className="whitespace-nowrap text-[11px] tracking-[0.16em] text-[var(--ww-gold)] uppercase">
              {card.work.title} · {card.stable_ref}
            </p>
            {reviewed && (
              <button className="shrink-0 text-sm text-[var(--ww-muted)]" onClick={() => setShowOriginal((value) => !value)} aria-expanded={showOriginal}>
                {showOriginal ? t(lang, "card.hideOriginal") : t(lang, "card.original")}
              </button>
            )}
          </div>
          {reviewed ? (
            <>
              <h1 className="editorial text-[1.55rem] leading-tight text-[var(--ww-fg)] md:text-[2rem]">{card.headline}</h1>
              <p className="text-base leading-relaxed text-[var(--ww-fg)]">{card.simple_meaning?.body}</p>
              {card.practical_takeaway && <p className="text-base text-[var(--ww-sage)]">{card.practical_takeaway}</p>}
            </>
          ) : (
            <>
              <h1 className={`${verseClass} text-xl leading-snug md:text-2xl`}>{card.original_text}</h1>
              <p className="text-base text-[var(--ww-muted)]">{t(lang, "card.pending")}</p>
            </>
          )}
          {showOriginal && reviewed && <p className={`${verseClass} text-lg leading-snug text-[var(--ww-fg)]`}>{card.original_text}</p>}
          <div className="mt-2 flex items-center justify-between gap-3">
            <div className="flex items-center gap-2">
              <button
                className={`grid h-11 w-11 place-items-center rounded-full ${bookmarked ? "bg-[var(--ww-gold)] text-[var(--ww-forest)]" : "border border-[var(--ww-line)]"}`}
                onClick={onBookmark}
                aria-label={bookmarked ? t(lang, "card.bookmarked") : t(lang, "card.bookmark")}
              >
                <Icon path="M7 4.5h10a1 1 0 0 1 1 1V20l-6-3.2L6 20V5.5a1 1 0 0 1 1-1Z" />
              </button>
              <button
                className="grid h-11 w-11 place-items-center rounded-full border border-[var(--ww-line)]"
                onClick={speak}
                aria-label={speaking ? t(lang, "card.pause") : t(lang, "card.listen")}
              >
                <Icon path={speaking ? "M8 7h3v10H8zm5 0h3v10h-3z" : "M5 10v4h3l4 3V7L8 10H5zm11.5 2a3.5 3.5 0 0 0-1.8-3"} />
              </button>
              <button
                className="grid h-11 w-11 place-items-center rounded-full border border-[var(--ww-line)]"
                onClick={share}
                aria-label={t(lang, "card.share")}
                disabled={sharing}
              >
                <Icon path="M12 4v10m0-10 3.5 3.5M12 4 8.5 7.5M6 12v6h12v-6" />
              </button>
            </div>
            <Link href={`/study/${card.id}`} className="text-sm font-medium text-[var(--ww-fg)] underline-offset-4 hover:underline">
              {t(lang, "card.study")}
            </Link>
          </div>
        </div>
      </div>
    </article>
  );
}
