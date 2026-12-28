import pilot from "@/data/visual-pilot.json";
import type { Card } from "@/lib/api";
import type { Lang } from "@/lib/i18n";

type Localized = { en: string; ta: string; hi: string };

type PilotItem = {
  id: string;
  headline: Localized;
  simple_meaning: Localized;
  core_message: Localized;
  practical_takeaway: Localized;
  optional_modern_example?: Localized;
  visual_concept: string;
  image_generation_prompt: string;
  visual_asset_url: string;
  visual_format: Card["visual_format"];
  visual_panels?: Card["visual_panels"];
  scenario?: Card["scenario"];
  related_passages?: string[];
  editorial_review_status: string;
  meaning_kind: string;
};

const items = Object.fromEntries((pilot.items as PilotItem[]).map((item) => [item.id, item]));

const FALLBACKS = [
  "/assets/images/bg-monsoon-fields.jpg",
  "/assets/images/bg-banyan-grove.jpg",
  "/assets/images/bg-river-night.jpg",
  "/assets/images/bg-courtyard.jpg",
  "/assets/images/bg-temple-dawn.jpg",
  "/assets/images/bg-study-desk.jpg",
];

function text(block: Localized | undefined, lang: Lang) {
  if (!block) return null;
  return block[lang] || block.en;
}

export function applyVisual(card: Card, lang: Lang = "en"): Card {
  const item = items[card.id];
  if (!item) {
    const chapter = card.chapter.number || 1;
    return {
      ...card,
      visual_status: "pending_review",
      headline: null,
      core_message: null,
      practical_takeaway: null,
      optional_modern_example: null,
      visual_format: "single",
      visual_asset_url: FALLBACKS[(chapter - 1) % FALLBACKS.length],
      visual_asset_kind: "curated_fallback",
      editorial_review_status: "pending_review",
      simple_meaning: null,
      practical_application: null,
      background_image: FALLBACKS[(chapter - 1) % FALLBACKS.length],
    };
  }
  return {
    ...card,
    visual_status: "approved_pilot",
    headline: text(item.headline, lang),
    simple_meaning: {
      body: text(item.simple_meaning, lang) || "",
      source_kind: "editorial",
      provenance: "World Wisdom editorial explanation grounded in approved public-domain translations",
    },
    core_message: text(item.core_message, lang),
    practical_takeaway: text(item.practical_takeaway, lang),
    practical_application: { body: text(item.practical_takeaway, lang) || "" },
    optional_modern_example: text(item.optional_modern_example, lang),
    visual_concept: item.visual_concept,
    visual_format: item.visual_format,
    visual_asset_url: item.visual_asset_url,
    visual_asset_kind: "passage_specific",
    visual_panels: item.visual_panels || [],
    scenario: item.scenario,
    related_passage_ids: item.related_passages || [],
    editorial_review_status: item.editorial_review_status,
    meaning_kind: item.meaning_kind,
    background_image: item.visual_asset_url,
  };
}
