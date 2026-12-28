"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { t, type Lang } from "@/lib/i18n";
import { readPrefs, writePrefs } from "@/lib/session";

export default function SettingsPage() {
  const [lang, setLang] = useState<Lang>("en");
  const [theme, setTheme] = useState<"light" | "dark">("light");
  const [showOriginal, setShowOriginal] = useState(false);
  const [interests, setInterests] = useState<string[]>([]);

  useEffect(() => {
    const prefs = readPrefs();
    setLang(prefs.language);
    setTheme(prefs.theme);
    setShowOriginal(prefs.showOriginalVerse);
    setInterests(prefs.interests);
  }, []);

  return (
    <AppShell>
      <main className="mx-auto w-full max-w-3xl px-5 py-8">
        <h1 className="editorial text-4xl">Settings</h1>
        <h2 className="mt-8 text-xl">{t(lang, "settings.language")}</h2>
        <div className="mt-6 flex gap-2">
          {(["en", "ta", "hi"] as Lang[]).map((code) => (
            <button
              key={code}
              className={`rounded-full px-4 py-2 ${lang === code ? "bg-[var(--ww-forest)] text-[var(--ww-ivory)]" : "border border-[var(--ww-line)]"}`}
              onClick={() => {
                writePrefs({ language: code });
                setLang(code);
              }}
            >
              {code === "en" ? "English" : code === "ta" ? "தமிழ்" : "हिन्दी"}
            </button>
          ))}
        </div>
        <h2 className="mt-10 text-xl">{t(lang, "settings.original")}</h2>
        <p className="mt-2 text-sm text-[var(--ww-muted)]">{t(lang, "settings.originalHint")}</p>
        <div className="mt-4 flex flex-wrap gap-2">
          {[false, true].map((value) => (
            <button
              key={String(value)}
              className={`rounded-full px-4 py-2 ${showOriginal === value ? "bg-[var(--ww-forest)] text-[var(--ww-ivory)]" : "border border-[var(--ww-line)]"}`}
              onClick={() => {
                writePrefs({ showOriginalVerse: value });
                setShowOriginal(value);
              }}
            >
              {t(lang, value ? "settings.originalOpen" : "settings.originalClosed")}
            </button>
          ))}
        </div>
        <h2 className="mt-10 text-xl">{t(lang, "settings.topics")}</h2>
        <div className="mt-4 flex flex-wrap gap-2">
          {["interest.calm", "interest.work", "interest.love", "interest.courage", "interest.learning", "interest.purpose"].map((key) => {
            const active = interests.includes(key);
            return (
              <button
                key={key}
                className={`rounded-full px-4 py-2 text-sm ${active ? "bg-[var(--ww-gold)] text-[var(--ww-forest)]" : "border border-[var(--ww-line)]"}`}
                onClick={() => {
                  const next = active ? interests.filter((item) => item !== key) : [...interests, key];
                  setInterests(next);
                  writePrefs({ interests: next, feedMode: next.length ? "personalized" : "sequential" });
                }}
              >
                {t(lang, key)}
              </button>
            );
          })}
        </div>
        <h2 className="mt-10 text-xl">{t(lang, "settings.theme")}</h2>
        <div className="mt-4 flex gap-2">
          {(["light", "dark"] as const).map((value) => (
            <button
              key={value}
              className={`rounded-full px-4 py-2 ${theme === value ? "bg-[var(--ww-forest)] text-[var(--ww-ivory)]" : "border border-[var(--ww-line)]"}`}
              onClick={() => {
                writePrefs({ theme: value });
                setTheme(value);
              }}
            >
              {t(lang, value === "light" ? "theme.light" : "theme.dark")}
            </button>
          ))}
        </div>
        <p className="mt-10 text-sm text-[var(--ww-muted)]">{t(lang, "companion.disclaimer")}</p>
      </main>
    </AppShell>
  );
}
