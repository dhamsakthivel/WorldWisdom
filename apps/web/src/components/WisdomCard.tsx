"use client";

import Link from "next/link";
import { useState } from "react";
import { assetUrl, type Card } from "@/lib/api";
import { t, type Lang } from "@/lib/i18n";

export function WisdomCard({
  card,
  lang,
  bookmarked,
  onBookmark,
  onHelpful,
}: {
  card: Card;
  lang: Lang;
  bookmarked: boolean;
  onBookmark: () => void;
  onHelpful: () => void;
}) {
  const [speaking, setSpeaking] = useState(false);
  const [showOriginal, setShowOriginal] = useState(false);
  const [showMore, setShowMore] = useState(false);
  const [choice, setChoice] = useState<number | null>(null);
  const reviewed = card.visual_status === "approved_pilot";
  const image = assetUrl(card.visual_asset_url || card.background_image);

  function speak() {
    if (typeof window === "undefined" || !window.speechSynthesis) return;
    if (speaking) {
      window.speechSynthesis.cancel();
      setSpeaking(false);
      return;
    }
    const spoken = reviewed
      ? `${card.headline}. ${card.simple_meaning?.body || ""}. ${card.original_text}`
      : card.original_text;
    const utterance = new SpeechSynthesisUtterance(spoken);
    utterance.lang = lang === "ta" ? "ta-IN" : lang === "hi" ? "hi-IN" : "en-IN";
    utterance.onend = () => setSpeaking(false);
    setSpeaking(true);
    window.speechSynthesis.speak(utterance);
  }

  async function share() {
    const url = `${window.location.origin}${card.share_path}`;
    const text = `${card.headline || card.stable_ref}\n\n${card.simple_meaning?.body || card.original_text}\n${url}`;
    if (navigator.share) {
      await navigator.share({ title: card.headline || card.stable_ref, text, url });
    } else {
      await navigator.clipboard.writeText(text);
    }
  }

  return (
    <article className="flex h-[calc(100dvh-13.75rem)] snap-start items-stretch justify-center px-3 py-2 md:h-[calc(100dvh-3.5rem)] md:items-center md:px-8 md:py-6">
      <div className="flex h-full w-full max-w-xl flex-col overflow-hidden rounded-[28px] border border-[var(--ww-line)] bg-[var(--ww-surface)] shadow-[0_18px_50px_rgba(16,40,32,0.12)] md:h-[min(820px,calc(100dvh-5.5rem))] md:max-w-2xl">
        <div className={`relative w-full shrink-0 overflow-hidden bg-[var(--ww-forest)] ${showOriginal || showMore ? "h-[34%] md:h-[42%]" : "h-[48%] md:h-[54%]"}`}>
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
        <div className="flex min-h-0 flex-1 flex-col gap-1.5 overflow-hidden px-4 py-3 md:gap-2 md:px-5 md:py-4">
          <p className="text-[11px] tracking-[0.16em] text-[var(--ww-gold)] uppercase">
            {card.work.title} · {card.stable_ref}
          </p>
          {reviewed ? (
            <>
              <h1 className="editorial text-[1.45rem] leading-tight text-[var(--ww-fg)] md:text-[2rem]">{card.headline}</h1>
              <p className="text-base leading-relaxed text-[var(--ww-fg)]">{card.simple_meaning?.body}</p>
              {card.practical_takeaway && !showOriginal && <p className="text-base text-[var(--ww-sage)]">{card.practical_takeaway}</p>}
            </>
          ) : (
            <>
              <h1 className="tamil text-xl leading-snug md:text-2xl">{card.original_text}</h1>
              <p className="text-base text-[var(--ww-muted)]">{t(lang, "card.pending")}</p>
            </>
          )}
          {showOriginal && reviewed && <p className="tamil mt-1 text-lg leading-snug text-[var(--ww-fg)]">{card.original_text}</p>}
          {showMore && reviewed && (
            <div className="space-y-2 text-sm leading-relaxed text-[var(--ww-muted)]">
              {card.core_message && <p>{card.core_message}</p>}
              {card.optional_modern_example && (
                <p>
                  <span className="font-semibold text-[var(--ww-fg)]">{t(lang, "card.editorial")}: </span>
                  {card.optional_modern_example}
                </p>
              )}
              {card.scenario && (
                <div className="space-y-2">
                  <p className="text-[var(--ww-fg)]">{card.scenario.prompt[lang] || card.scenario.prompt.en}</p>
                  <div className="flex flex-wrap gap-2">
                    {card.scenario.choices.map((item, index) => (
                      <button
                        key={item.label.en}
                        className="rounded-full border border-[var(--ww-line)] px-3 py-1"
                        onClick={() => setChoice(index)}
                      >
                        {item.label[lang] || item.label.en}
                      </button>
                    ))}
                  </div>
                  {choice !== null && <p>{card.scenario.choices[choice].result[lang] || card.scenario.choices[choice].result.en}</p>}
                </div>
              )}
            </div>
          )}
          <div className="mt-auto flex flex-wrap gap-1.5 pt-1 md:gap-2">
            {reviewed && (
              <button
                className={`rounded-full border px-2.5 py-1.5 text-sm md:px-3 md:py-2 ${showOriginal ? "border-[var(--ww-forest)] bg-[var(--ww-forest)] text-[var(--ww-ivory)]" : "border-[var(--ww-line)]"}`}
                onClick={() => setShowOriginal((value) => !value)}
              >
                {t(lang, "card.original")}
              </button>
            )}
            {reviewed && (
              <button className="rounded-full border border-[var(--ww-line)] px-2.5 py-1.5 text-sm md:px-3 md:py-2" onClick={() => setShowMore((value) => !value)}>
                {t(lang, "card.more")}
              </button>
            )}
            <button className="rounded-full bg-[var(--ww-gold)] px-2.5 py-1.5 text-sm text-[var(--ww-forest)] md:px-3 md:py-2" onClick={onBookmark}>
              {bookmarked ? t(lang, "card.bookmarked") : t(lang, "card.bookmark")}
            </button>
            <button className="rounded-full border border-[var(--ww-line)] px-2.5 py-1.5 text-sm md:px-3 md:py-2" onClick={speak}>
              {speaking ? t(lang, "card.pause") : t(lang, "card.listen")}
            </button>
            <button className="rounded-full border border-[var(--ww-line)] px-2.5 py-1.5 text-sm md:px-3 md:py-2" onClick={share}>
              {t(lang, "card.share")}
            </button>
            <Link href={`/study/${card.id}`} className="rounded-full border border-[var(--ww-line)] px-2.5 py-1.5 text-sm md:px-3 md:py-2">
              {t(lang, "card.study")}
            </Link>
            <button className="sr-only" onClick={onHelpful}>
              {t(lang, "card.helpful")}
            </button>
          </div>
        </div>
      </div>
    </article>
  );
}
