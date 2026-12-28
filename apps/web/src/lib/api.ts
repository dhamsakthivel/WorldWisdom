export const API_URL = process.env.NEXT_PUBLIC_API_URL || "";

export type Card = {
  id: string;
  stable_ref: string;
  ordinal: number;
  work: { id: string; title: string; title_original?: string | null; author?: string | null };
  chapter: {
    id: string;
    number: number | null;
    title_original?: string | null;
    title_en?: string | null;
    division_label?: string | null;
  };
  original_language: string;
  original_text: string;
  original_lines?: string[] | null;
  translation?: { text: string; translator?: string | null; edition_id: string } | null;
  translations: { text: string; translator?: string | null; kind: string; edition_id: string }[];
  simple_meaning?: { body: string; source_kind: string; provenance?: string | null } | null;
  practical_application?: { body: string } | null;
  background_image?: string | null;
  share_path: string;
  headline?: string | null;
  core_message?: string | null;
  practical_takeaway?: string | null;
  optional_modern_example?: string | null;
  visual_concept?: string | null;
  visual_format?: "single" | "comparison" | "sequence" | "story" | "scenario" | "animation";
  visual_asset_url?: string | null;
  visual_asset_kind?: "passage_specific" | "curated_fallback";
  visual_status?: "approved_pilot" | "pending_review";
  visual_panels?: { label: { en: string; ta: string; hi: string }; image: string }[];
  scenario?: {
    prompt: { en: string; ta: string; hi: string };
    choices: { label: { en: string; ta: string; hi: string }; result: { en: string; ta: string; hi: string } }[];
  } | null;
  related_passage_ids?: string[];
  editorial_review_status?: string;
  meaning_kind?: string;
};

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
    cache: "no-store",
  });
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export function assetUrl(path?: string | null) {
  if (!path) return "/assets/images/bg-monsoon-fields.jpg";
  if (path.startsWith("http")) return path;
  return path.startsWith("/") ? path : `/${path}`;
}

const BOOKMARKS_KEY = "ww.bookmarks";
const PROGRESS_KEY = "ww.progress";

function localBookmarkIds(): string[] {
  if (typeof window === "undefined") return [];
  try {
    return JSON.parse(localStorage.getItem(BOOKMARKS_KEY) || "[]");
  } catch {
    return [];
  }
}

export const api = {
  feed: (params: Record<string, string>) =>
    request<{ items: Card[]; next_cursor: string | null }>(`/v1/feed?${new URLSearchParams(params)}`),
  passage: (id: string) => request<Card>(`/v1/passages/${id}`),
  study: (id: string, lang = "en") =>
    request<{ passage: Card; sections: StudySection[]; disclaimer: string }>(`/v1/passages/${id}/study?lang=${encodeURIComponent(lang)}`),
  works: () => request<{ items: WorkItem[] }>(`/v1/works`),
  chapters: (workId: string) => request<{ items: ChapterItem[] }>(`/v1/works/${workId}/chapters`),
  chapterPassages: (chapterId: string, lang = "en") =>
    request<{ items: Card[] }>(`/v1/chapters/${chapterId}/passages?lang=${encodeURIComponent(lang)}`),
  search: (q: string, lang = "en") =>
    request<{ items: Card[] }>(`/v1/search?q=${encodeURIComponent(q)}&lang=${encodeURIComponent(lang)}`),
  topics: () => request<{ items: { id: string; name_en: string; name_ta?: string; name_hi?: string }[] }>(`/v1/topics`),
  guest: () => request<{ token: string }>(`/v1/guest/session`, { method: "POST" }),
  bookmarks: async (token: string) => {
    if (!API_URL && typeof window !== "undefined") {
      const ids = localBookmarkIds();
      const items = await Promise.all(ids.map((id) => request<Card>(`/v1/passages/${id}`)));
      return { items };
    }
    return request<{ items: Card[] }>(`/v1/bookmarks`, { headers: { Authorization: `Bearer ${token}` } });
  },
  addBookmark: async (token: string, passage_id: string) => {
    if (!API_URL && typeof window !== "undefined") {
      const ids = new Set(localBookmarkIds());
      ids.add(passage_id);
      localStorage.setItem(BOOKMARKS_KEY, JSON.stringify([...ids]));
      return { ok: true };
    }
    return request(`/v1/bookmarks`, { method: "POST", headers: { Authorization: `Bearer ${token}` }, body: JSON.stringify({ passage_id }) });
  },
  removeBookmark: async (token: string, passage_id: string) => {
    if (!API_URL && typeof window !== "undefined") {
      localStorage.setItem(BOOKMARKS_KEY, JSON.stringify(localBookmarkIds().filter((id) => id !== passage_id)));
      return { ok: true };
    }
    return request(`/v1/bookmarks/${passage_id}`, { method: "DELETE", headers: { Authorization: `Bearer ${token}` } });
  },
  progress: async (token: string, passage_id: string) => {
    if (!API_URL && typeof window !== "undefined") {
      localStorage.setItem(PROGRESS_KEY, passage_id);
      return { ok: true };
    }
    return request(`/v1/progress`, { method: "POST", headers: { Authorization: `Bearer ${token}` }, body: JSON.stringify({ passage_id }) });
  },
  feedback: (token: string, passage_id: string) =>
    request(`/v1/feedback`, { method: "POST", headers: { Authorization: `Bearer ${token}` }, body: JSON.stringify({ passage_id, helpful: true }) }),
  preferences: (token: string, payload: Record<string, unknown>) =>
    request(`/v1/preferences`, { method: "POST", headers: { Authorization: `Bearer ${token}` }, body: JSON.stringify(payload) }),
  me: async (token: string) => {
    if (!API_URL && typeof window !== "undefined") {
      const passage_id = localStorage.getItem(PROGRESS_KEY);
      const ordinal = passage_id?.startsWith("tk.") ? Number(passage_id.slice(3)) : null;
      return { progress: passage_id && ordinal ? { passage_id, ordinal } : null };
    }
    return request<{ progress?: { ordinal: number; passage_id: string } | null }>(`/v1/me`, { headers: { Authorization: `Bearer ${token}` } });
  },
  share: (id: string) => request<{ title: string; text: string; url_path: string; card: Card }>(`/v1/share/${id}`),
};

export type StudySection = {
  id: string;
  source_kind: string;
  body?: string | null;
  provenance?: string | null;
  items?: unknown[];
};

export type WorkItem = {
  id: string;
  slug: string;
  title: string;
  title_original?: string | null;
  author?: string | null;
  original_language: string;
  publication_status: string;
  available: boolean;
};

export type ChapterItem = {
  id: string;
  number: number;
  title_original?: string | null;
  title_en?: string | null;
  division_label?: string | null;
};
