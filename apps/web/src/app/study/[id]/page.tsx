"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { api, assetUrl, type Card, type StudySection } from "@/lib/api";
import { t, type Lang } from "@/lib/i18n";
import { readPrefs } from "@/lib/session";

const LABELS: Record<string, string> = {
  quick: "study.quick",
  meaning: "study.meaning",
  core: "study.core",
  original: "study.original",
  translation: "study.translation",
  related: "study.related",
  modern: "study.modern",
  action: "study.action",
};

export default function StudyPage() {
  const params = useParams<{ id: string }>();
  const [lang, setLang] = useState<Lang>("en");
  const [card, setCard] = useState<Card | null>(null);
  const [sections, setSections] = useState<StudySection[]>([]);
  const [disclaimer, setDisclaimer] = useState("");
  const [level, setLevel] = useState<"quick" | "simple" | "deep">("quick");

  useEffect(() => {
    const prefs = readPrefs();
    setLang(prefs.language);
    api.study(params.id, prefs.language).then((data) => {
      setCard(data.passage);
      setSections(data.sections);
      setDisclaimer(data.disclaimer);
    });
  }, [params.id]);

  const visible = sections.filter((section) => {
    if (section.id === "quick") return false;
    if (level === "quick") return ["meaning", "action"].includes(section.id);
    if (level === "simple") return ["meaning", "core", "action", "modern"].includes(section.id);
    return true;
  });

  return (
    <AppShell>
      <main className="mx-auto w-full max-w-2xl px-5 py-8">
        <Link href="/feed" className="text-sm text-[var(--ww-muted)]">
          ← {t(lang, "nav.feed")}
        </Link>
        {card && (
          <>
            <img
              src={assetUrl(card.visual_asset_url || card.background_image)}
              alt={card.visual_concept || card.stable_ref}
              className="mt-5 h-56 w-full rounded-[24px] object-cover md:h-72"
            />
            <p className="mt-4 text-sm text-[var(--ww-gold)]">{card.stable_ref}</p>
            <h1 className="editorial mt-2 text-3xl leading-tight md:text-4xl">{card.headline || card.original_text}</h1>
          </>
        )}
        <div className="mt-6 flex flex-wrap gap-2">
          {(["quick", "simple", "deep"] as const).map((value) => (
            <button
              key={value}
              className={`rounded-full px-4 py-2 text-sm ${level === value ? "bg-[var(--ww-forest)] text-[var(--ww-ivory)]" : "border border-[var(--ww-line)]"}`}
              onClick={() => setLevel(value)}
            >
              {t(lang, `study.level.${value}`)}
            </button>
          ))}
        </div>
        <p className="mt-4 text-sm text-[var(--ww-muted)]">{disclaimer}</p>
        <div className="mt-8 space-y-8">
          {visible.map((section) => (
            <section key={section.id}>
              <p className="text-xs uppercase tracking-[0.16em] text-[var(--ww-sage)]">
                {t(lang, `study.kind.${section.source_kind === "quotation" ? "quotation" : section.source_kind === "translation" ? "translation" : "editorial"}`)}
              </p>
              <h2 className="editorial mt-1 text-2xl">{t(lang, LABELS[section.id] || section.id)}</h2>
              {section.body && (
                <p className={`mt-3 whitespace-pre-wrap text-base leading-relaxed ${section.id === "original" ? "tamil text-xl" : ""}`}>
                  {section.body}
                </p>
              )}
              {Array.isArray(section.items) && (
                <ul className="mt-3 space-y-3">
                  {section.items.map((item, index) => (
                    <li key={index} className="rounded-2xl border border-[var(--ww-line)] p-4 text-sm leading-relaxed">
                      {typeof item === "object" && item && "text" in item
                        ? `${(item as { translator?: string }).translator || ""}: ${(item as { text: string }).text}`
                        : typeof item === "object" && item && "original_text" in item
                          ? `${String((item as { stable_ref?: string }).stable_ref || "")}: ${String((item as { original_text?: string }).original_text || "")}`
                          : JSON.stringify(item)}
                    </li>
                  ))}
                </ul>
              )}
            </section>
          ))}
        </div>
      </main>
    </AppShell>
  );
}
