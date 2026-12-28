export const INTEREST_CHAPTERS: Record<string, number[]> = {
  "interest.calm": [13, 16, 17, 29, 30, 31],
  "interest.work": [60, 61, 62, 63, 76],
  "interest.love": [5, 8, 9, 11, 79, 80, 81],
  "interest.courage": [60, 61, 62, 63],
  "interest.learning": [40, 41, 42, 43],
  "interest.purpose": [2, 4, 21, 23, 100],
};

export const INTEREST_PILOT: Record<string, string[]> = {
  "interest.calm": ["tk.0156", "tk.0161", "tk.0291", "tk.0311", "tk.0034"],
  "interest.work": ["tk.0501", "tk.0595", "tk.0701", "tk.0391"],
  "interest.love": ["tk.0072", "tk.0081", "tk.0101", "tk.0221", "tk.0801"],
  "interest.courage": ["tk.0156", "tk.0311", "tk.0131", "tk.0595"],
  "interest.learning": ["tk.0391", "tk.0396", "tk.0701", "tk.0034"],
  "interest.purpose": ["tk.0011", "tk.0017", "tk.0221", "tk.1001", "tk.0595"],
};

export function interestKeys(raw?: string | null): string[] {
  if (!raw) return [];
  return raw
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean);
}

export function rankByInterests<T extends { id: string; ordinal: number; chapter?: { number?: number | null } }>(
  cards: T[],
  interests: string[],
): T[] {
  if (!interests.length) return cards;
  const pilot = new Set(interests.flatMap((key) => INTEREST_PILOT[key] || []));
  const chapters = new Set(interests.flatMap((key) => INTEREST_CHAPTERS[key] || []));
  return [...cards].sort((a, b) => score(b) - score(a) || a.ordinal - b.ordinal);

  function score(card: T) {
    if (pilot.has(card.id)) return 3;
    if (chapters.has(card.chapter?.number || 0)) return 2;
    return 1;
  }
}
