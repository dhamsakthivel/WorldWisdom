export const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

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
  if (!path) return "/assets/images/bg-palm-leaf.jpg";
  if (path.startsWith("http")) return path;
  return `${API_URL}${path}`;
}

export const api = {
  feed: (params: Record<string, string>) =>
    request<{ items: Card[]; next_cursor: string | null }>(`/v1/feed?${new URLSearchParams(params)}`),
  passage: (id: string) => request<Card>(`/v1/passages/${id}`),
  study: (id: string) => request<{ passage: Card; sections: StudySection[]; disclaimer: string }>(`/v1/passages/${id}/study`),
  works: () => request<{ items: WorkItem[] }>(`/v1/works`),
  chapters: (workId: string) => request<{ items: ChapterItem[] }>(`/v1/works/${workId}/chapters`),
  chapterPassages: (chapterId: string) => request<{ items: Card[] }>(`/v1/chapters/${chapterId}/passages`),
  search: (q: string) => request<{ items: Card[] }>(`/v1/search?q=${encodeURIComponent(q)}`),
  topics: () => request<{ items: { id: string; name_en: string; name_ta?: string; name_hi?: string }[] }>(`/v1/topics`),
  guest: () => request<{ token: string }>(`/v1/guest/session`, { method: "POST" }),
  bookmarks: (token: string) => request<{ items: Card[] }>(`/v1/bookmarks`, { headers: { Authorization: `Bearer ${token}` } }),
  addBookmark: (token: string, passage_id: string) =>
    request(`/v1/bookmarks`, { method: "POST", headers: { Authorization: `Bearer ${token}` }, body: JSON.stringify({ passage_id }) }),
  removeBookmark: (token: string, passage_id: string) =>
    request(`/v1/bookmarks/${passage_id}`, { method: "DELETE", headers: { Authorization: `Bearer ${token}` } }),
  progress: (token: string, passage_id: string) =>
    request(`/v1/progress`, { method: "POST", headers: { Authorization: `Bearer ${token}` }, body: JSON.stringify({ passage_id }) }),
  feedback: (token: string, passage_id: string) =>
    request(`/v1/feedback`, { method: "POST", headers: { Authorization: `Bearer ${token}` }, body: JSON.stringify({ passage_id, helpful: true }) }),
  preferences: (token: string, payload: Record<string, unknown>) =>
    request(`/v1/preferences`, { method: "POST", headers: { Authorization: `Bearer ${token}` }, body: JSON.stringify(payload) }),
  me: (token: string) => request<{ progress?: { ordinal: number; passage_id: string } | null }>(`/v1/me`, { headers: { Authorization: `Bearer ${token}` } }),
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
