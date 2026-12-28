import catalog from "@/data/catalog.json";
import type { Card, ChapterItem, StudySection, WorkItem } from "@/lib/api";

type Catalog = {
  cards: Card[];
  studies: Record<string, { passage: Card; sections: StudySection[]; disclaimer: string }>;
  works: WorkItem[];
  chapters: ChapterItem[];
  topics: { id: string; name_en: string; name_ta?: string; name_hi?: string }[];
};

const data = catalog as Catalog;

export function catalogFeed(mode: string, cursor: string | null, limit: number) {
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
  return { mode, items: slice, next_cursor: next };
}

export function catalogPassage(id: string) {
  return data.cards.find((card) => card.id === id) || null;
}

export function catalogStudy(id: string) {
  return data.studies[id] || null;
}

export function catalogWorks() {
  return { items: data.works };
}

export function catalogChapters(workId: string) {
  if (workId !== "work.thirukkural") return { items: [] as ChapterItem[] };
  return { items: data.chapters };
}

export function catalogChapterPassages(chapterId: string) {
  return { items: data.cards.filter((card) => card.chapter.id === chapterId) };
}

export function catalogSearch(q: string) {
  const needle = q.trim().toLowerCase();
  const items = data.cards
    .filter((card) => {
      const hay = `${card.stable_ref} ${card.original_text} ${card.translation?.text || ""} ${card.simple_meaning?.body || ""}`.toLowerCase();
      return hay.includes(needle);
    })
    .slice(0, 30);
  return { query: q, items };
}

export function catalogTopics() {
  return { items: data.topics };
}
