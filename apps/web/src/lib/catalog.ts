import catalog from "@/data/catalog.json";
import type { Card, ChapterItem, StudySection, WorkItem } from "@/lib/api";
import type { Lang } from "@/lib/i18n";
import { interestKeys, rankByInterests } from "@/lib/topics";
import { applyVisual } from "@/lib/visual";

type Catalog = {
  cards: Card[];
  studies: Record<string, { passage: Card; sections: StudySection[]; disclaimer: string }>;
  works: WorkItem[];
  chapters: ChapterItem[];
  topics: { id: string; name_en: string; name_ta?: string; name_hi?: string }[];
};

const data = catalog as Catalog;

function langOf(value?: string | null): Lang {
  return value === "ta" || value === "hi" ? value : "en";
}

export function catalogFeed(mode: string, cursor: string | null, limit: number, lang = "en", interests = "") {
  const keys = interestKeys(interests);
  if (mode === "personalized" && keys.length) {
    const start = cursor && /^\d+$/.test(cursor) ? Number(cursor) : 0;
    const ordered = rankByInterests(data.cards, keys);
    const slice = ordered.slice(start, start + limit);
    const next = start + slice.length < ordered.length ? String(start + slice.length) : null;
    return { mode, items: slice.map((card) => applyVisual(card, langOf(lang))), next_cursor: next };
  }
  const start = cursor && /^\d+$/.test(cursor) ? Number(cursor) : 1;
  const ordered = mode === "discovery" ? [...data.cards].reverse() : data.cards;
  const slice =
    mode === "discovery"
      ? ordered.slice(Math.max(start - 1, 0), Math.max(start - 1, 0) + limit)
      : ordered.filter((card) => card.ordinal >= start).slice(0, limit);
  const next =
    slice.length === limit
      ? mode === "discovery"
        ? String(start + slice.length)
        : String(slice[slice.length - 1].ordinal + 1)
      : null;
  return { mode, items: slice.map((card) => applyVisual(card, langOf(lang))), next_cursor: next };
}

export function catalogPassage(id: string, lang = "en") {
  const card = data.cards.find((item) => item.id === id);
  return card ? applyVisual(card, langOf(lang)) : null;
}

export function catalogStudy(id: string, lang = "en") {
  const passage = catalogPassage(id, lang);
  if (!passage) return null;
  const related = (passage.related_passage_ids || [])
    .map((relatedId) => catalogPassage(relatedId, lang))
    .filter((card): card is Card => Boolean(card))
    .map((card) => ({ id: card.id, stable_ref: card.stable_ref, original_text: card.original_text }));
  const sections: StudySection[] =
    passage.visual_status === "approved_pilot"
      ? [
          { id: "quick", source_kind: "editorial", body: passage.headline },
          { id: "meaning", source_kind: "editorial", body: passage.simple_meaning?.body },
          { id: "core", source_kind: "editorial", body: passage.core_message },
          { id: "original", source_kind: "quotation", body: passage.original_text },
          { id: "translation", source_kind: "translation", items: passage.translations },
          { id: "related", source_kind: "quotation", items: related },
          ...(passage.optional_modern_example
            ? [{ id: "modern", source_kind: "editorial", body: passage.optional_modern_example }]
            : []),
          ...(passage.practical_takeaway ? [{ id: "action", source_kind: "editorial", body: passage.practical_takeaway }] : []),
        ]
      : [
          { id: "original", source_kind: "quotation", body: passage.original_text },
          { id: "translation", source_kind: "translation", items: passage.translations },
          { id: "related", source_kind: "quotation", items: related },
          {
            id: "meaning",
            source_kind: "editorial",
            body: "A reviewed modern-language explanation for this teaching is still in editorial review.",
          },
        ];
  return {
    passage,
    sections,
    disclaimer: "Original quotations, translations, and World Wisdom editorial reflections are labeled separately.",
  };
}

export function catalogWorks() {
  return { items: data.works };
}

export function catalogChapters(workId: string) {
  if (workId !== "work.thirukkural") return { items: [] as ChapterItem[] };
  return { items: data.chapters };
}

export function catalogChapterPassages(chapterId: string, lang = "en") {
  return { items: data.cards.filter((card) => card.chapter.id === chapterId).map((card) => applyVisual(card, langOf(lang))) };
}

export function catalogSearch(q: string, lang = "en") {
  const needle = q.trim().toLowerCase();
  const items = data.cards
    .map((card) => applyVisual(card, langOf(lang)))
    .filter((card) => {
      const hay = `${card.stable_ref} ${card.original_text} ${card.headline || ""} ${card.simple_meaning?.body || ""} ${card.translation?.text || ""}`.toLowerCase();
      return hay.includes(needle);
    })
    .slice(0, 30);
  return { query: q, items };
}

export function catalogTopics() {
  return { items: data.topics };
}
