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

  function speak() {
    if (typeof window === "undefined" || !window.speechSynthesis) return;
    if (speaking) {
      window.speechSynthesis.cancel();
      setSpeaking(false);
      return;
    }
    const utterance = new SpeechSynthesisUtterance(`${card.original_text}. ${card.translation?.text || ""}`);
    utterance.lang = "ta-IN";
    utterance.onend = () => setSpeaking(false);
    setSpeaking(true);
    window.speechSynthesis.speak(utterance);
  }

  async function share() {
    const url = `${window.location.origin}${card.share_path}`;
    const text = `${card.original_text}\n\n${card.translation?.text || ""}\n${url}`;
    if (navigator.share) {
      await navigator.share({ title: card.stable_ref, text, url });
    } else {
      await navigator.clipboard.writeText(text);
    }
  }

  return (
    <article className="relative flex min-h-[calc(100dvh-7.5rem)] snap-start flex-col justify-end overflow-hidden md:min-h-[calc(100dvh-3.5rem)]">
      <img src={assetUrl(card.background_image)} alt="" className="absolute inset-0 h-full w-full object-cover" />
      <div className="absolute inset-0 bg-[linear-gradient(180deg,rgba(23,33,39,0.18),rgba(16,40,32,0.88))]" />
      <div className="relative z-10 mx-auto flex w-full max-w-3xl flex-col gap-4 px-5 pb-8 pt-16 text-[var(--ww-ivory)] md:pb-12">
        <p className="text-xs tracking-[0.18em] text-[var(--ww-gold)] uppercase">
          {card.work.title} · {card.stable_ref}
        </p>
        <p className="text-sm text-[var(--ww-ivory)]/80">
          {card.chapter.title_original} · {card.chapter.title_en}
        </p>
        <h1 className="tamil text-3xl leading-snug md:text-4xl">{card.original_text}</h1>
        <p className="editorial text-lg leading-relaxed text-[var(--ww-ivory)]/95">{card.translation?.text}</p>
        <p className="text-sm leading-relaxed text-[var(--ww-ivory)]/80">{card.simple_meaning?.body}</p>
        <p className="text-sm text-[var(--ww-gold)]">{card.practical_application?.body}</p>
        <div className="flex flex-wrap gap-2 pt-2">
          <button className="rounded-full bg-[var(--ww-gold)] px-4 py-2 text-sm text-[var(--ww-forest)]" onClick={onBookmark}>
            {bookmarked ? t(lang, "card.bookmarked") : t(lang, "card.bookmark")}
          </button>
          <Link href={`/study/${card.id}`} className="rounded-full border border-white/30 px-4 py-2 text-sm">
            {t(lang, "card.study")}
          </Link>
          <button className="rounded-full border border-white/30 px-4 py-2 text-sm" onClick={speak}>
            {speaking ? t(lang, "card.pause") : t(lang, "card.listen")}
          </button>
          <button className="rounded-full border border-white/30 px-4 py-2 text-sm" onClick={share}>
            {t(lang, "card.share")}
          </button>
          <button className="rounded-full border border-white/30 px-4 py-2 text-sm" onClick={onHelpful}>
            {t(lang, "card.helpful")}
          </button>
        </div>
      </div>
    </article>
  );
}
