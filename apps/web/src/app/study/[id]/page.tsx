"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { api, type Card, type StudySection } from "@/lib/api";
import { t, type Lang } from "@/lib/i18n";
import { readPrefs } from "@/lib/session";

const LABELS: Record<string, string> = {
  original: "study.original",
  translation: "study.translation",
  meaning: "study.meaning",
  context: "study.context",
  expressions: "study.expressions",
  alternatives: "study.alternatives",
  related: "study.related",
  relevance: "study.relevance",
  reflection: "study.reflection",
  action: "study.action",
};

export default function StudyPage() {
  const params = useParams<{ id: string }>();
  const [lang, setLang] = useState<Lang>("en");
  const [card, setCard] = useState<Card | null>(null);
  const [sections, setSections] = useState<StudySection[]>([]);
  const [disclaimer, setDisclaimer] = useState("");

  useEffect(() => {
    setLang(readPrefs().language);
    api.study(params.id).then((data) => {
      setCard(data.passage);
      setSections(data.sections);
      setDisclaimer(data.disclaimer);
    });
  }, [params.id]);

  return (
    <AppShell>
      <main className="mx-auto w-full max-w-3xl px-5 py-8">
        <Link href="/feed" className="text-sm text-[var(--ww-muted)]">
          ← {t(lang, "nav.feed")}
        </Link>
        {card && (
          <>
            <p className="mt-4 text-sm text-[var(--ww-gold)]">{card.stable_ref}</p>
            <h1 className="tamil mt-2 text-3xl leading-snug">{card.original_text}</h1>
          </>
        )}
        <p className="mt-4 text-sm text-[var(--ww-muted)]">{disclaimer}</p>
        <div className="mt-8 space-y-8">
          {sections.map((section) => (
            <section key={section.id}>
              <p className="text-xs uppercase tracking-[0.16em] text-[var(--ww-sage)]">
                {t(lang, `study.kind.${section.source_kind === "quotation" ? "quotation" : section.source_kind === "translation" ? "translation" : "editorial"}`)}
              </p>
              <h2 className="editorial mt-1 text-2xl">{t(lang, LABELS[section.id] || section.id)}</h2>
              {section.body && <p className="mt-3 whitespace-pre-wrap leading-relaxed">{section.body}</p>}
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
