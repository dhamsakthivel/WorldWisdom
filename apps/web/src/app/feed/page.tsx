"use client";

import { useEffect, useRef, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { WisdomCard } from "@/components/WisdomCard";
import { api, type Card } from "@/lib/api";
import { t, type Lang } from "@/lib/i18n";
import { ensureToken, readPrefs, writePrefs } from "@/lib/session";

export default function FeedPage() {
  const [cards, setCards] = useState<Card[]>([]);
  const [cursor, setCursor] = useState<string | null>(null);
  const [lang, setLang] = useState<Lang>("en");
  const [mode, setMode] = useState<"personalized" | "sequential" | "discovery">("sequential");
  const [bookmarks, setBookmarks] = useState<Set<string>>(new Set());
  const [error, setError] = useState("");
  const loading = useRef(false);

  async function load(next?: string | null, replace = false) {
    if (loading.current) return;
    loading.current = true;
    try {
      const prefs = readPrefs();
      const page = await api.feed({
        mode: prefs.feedMode,
        lang: prefs.language,
        limit: "6",
        ...(next ? { cursor: next } : {}),
        ...(prefs.interests.length ? { interests: prefs.interests.join(",") } : {}),
      });
      setCards((current) => (replace ? page.items : [...current, ...page.items]));
      setCursor(page.next_cursor);
      setError("");
    } catch {
      setError("load");
    } finally {
      loading.current = false;
    }
  }

  useEffect(() => {
    const prefs = readPrefs();
    setLang(prefs.language);
    setMode(prefs.feedMode);
    (async () => {
      const token = await ensureToken();
      const me = await api.me(token);
      const saved = await api.bookmarks(token);
      setBookmarks(new Set(saved.items.map((item) => item.id)));
      const start = me.progress?.ordinal ? String(me.progress.ordinal) : undefined;
      await load(start, true);
    })().catch(() => setError("load"));
  }, []);

  async function toggleBookmark(card: Card) {
    const token = await ensureToken();
    if (bookmarks.has(card.id)) {
      await api.removeBookmark(token, card.id);
      setBookmarks((current) => {
        const next = new Set(current);
        next.delete(card.id);
        return next;
      });
    } else {
      await api.addBookmark(token, card.id);
      setBookmarks((current) => new Set(current).add(card.id));
    }
  }

  return (
    <AppShell>
      <div className="sticky top-0 z-10 flex justify-center gap-2 bg-[var(--ww-bg)] px-4 py-3 md:px-8">
        {(["personalized", "sequential", "discovery"] as const).map((item) => (
          <button
            key={item}
            className={`rounded-full px-3 py-1 text-sm ${mode === item ? "bg-[var(--ww-forest)] text-[var(--ww-ivory)]" : "border border-[var(--ww-line)]"}`}
            onClick={() => {
              writePrefs({ feedMode: item });
              setMode(item);
              setCards([]);
              load(null, true);
            }}
          >
            {t(lang, `feed.${item === "personalized" ? "personalized" : item === "sequential" ? "sequential" : "discovery"}`)}
          </button>
        ))}
      </div>
      {error && (
        <div className="p-6">
          <p>{t(lang, "error.load")}</p>
          <button className="mt-3 underline" onClick={() => load(null, true)}>
            {t(lang, "retry")}
          </button>
        </div>
      )}
      <div
        className="h-[calc(100dvh-13.75rem)] snap-y snap-mandatory overflow-y-auto md:h-[calc(100dvh-3.5rem)]"
        onScroll={(event) => {
          const el = event.currentTarget;
          const index = Math.round(el.scrollTop / el.clientHeight);
          const card = cards[index];
          if (card) {
            ensureToken().then((token) => api.progress(token, card.id)).catch(() => undefined);
          }
          if (el.scrollTop + el.clientHeight * 2 >= el.scrollHeight && cursor) {
            load(cursor);
          }
        }}
      >
        {cards.map((card) => (
          <WisdomCard
            key={card.id}
            card={card}
            lang={lang}
            bookmarked={bookmarks.has(card.id)}
            onBookmark={() => toggleBookmark(card)}
            onHelpful={() => ensureToken().then((token) => api.feedback(token, card.id))}
          />
        ))}
      </div>
    </AppShell>
  );
}
