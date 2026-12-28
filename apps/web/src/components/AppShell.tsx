"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { t, type Lang } from "@/lib/i18n";
import { readPrefs, writePrefs } from "@/lib/session";

const NAV = [
  { href: "/feed", key: "nav.feed" },
  { href: "/discover", key: "nav.discover" },
  { href: "/game", key: "nav.game" },
  { href: "/library", key: "nav.library" },
  { href: "/journey", key: "nav.journey" },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const [lang, setLang] = useState<Lang>("en");

  useEffect(() => {
    const prefs = readPrefs();
    setLang(prefs.language);
    writePrefs(prefs);
    document.documentElement.dataset.theme = prefs.theme;
    const syncTheme = () => {
      document.documentElement.dataset.theme = readPrefs().theme;
    };
    window.addEventListener("storage", syncTheme);
    window.addEventListener("ww-prefs", syncTheme);
    return () => {
      window.removeEventListener("storage", syncTheme);
      window.removeEventListener("ww-prefs", syncTheme);
    };
  }, []);

  const feed = pathname.startsWith("/feed");

  return (
    <div className={`${feed ? "h-dvh overflow-hidden" : "min-h-screen"} md:grid md:grid-cols-[240px_1fr]`}>
      <aside className="hidden md:sticky md:top-0 md:flex md:h-screen md:flex-col md:gap-6 md:overflow-y-auto md:border-r md:border-[var(--ww-line)] md:bg-[var(--ww-forest)] md:px-6 md:py-8 md:text-[var(--ww-ivory)]">
        <div>
          <p className="editorial text-2xl">World Wisdom</p>
          <p className="mt-1 text-sm text-[var(--ww-gold)]">Ancient Wisdom. Modern Life.</p>
        </div>
        <nav className="flex flex-col gap-2" aria-label="Primary">
          {NAV.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className={`rounded-full px-3 py-2 text-sm ${pathname.startsWith(item.href) ? "bg-[var(--ww-gold)] text-[var(--ww-forest)]" : "hover:bg-white/10"}`}
            >
              {t(lang, item.key)}
            </Link>
          ))}
        </nav>
        <div className="mt-auto flex flex-col gap-2 text-sm">
          <Link href="/search">{t(lang, "search.placeholder")}</Link>
          <Link href="/bookmarks">{t(lang, "bookmarks.title")}</Link>
          <Link href="/settings">Settings</Link>
        </div>
      </aside>
      <div className={`flex flex-col pb-24 md:pb-0 ${feed ? "h-dvh overflow-hidden" : "min-h-screen"}`}>
        <div className="flex items-center justify-end gap-4 px-4 py-3 text-sm md:hidden">
          <Link href="/search">{t(lang, "search.placeholder")}</Link>
          <Link href="/bookmarks">{t(lang, "bookmarks.title")}</Link>
          <Link href="/settings">Settings</Link>
        </div>
        {children}
      </div>
      <nav
        className="fixed inset-x-0 bottom-0 z-20 grid grid-cols-5 border-t border-[var(--ww-line)] bg-[var(--ww-surface)] px-1 py-2 md:hidden"
        aria-label="Primary"
      >
        {NAV.map((item) => (
          <Link
            key={item.href}
            href={item.href}
            className={`whitespace-nowrap px-1 text-center text-[10px] leading-tight ${pathname.startsWith(item.href) ? "font-semibold text-[var(--ww-forest)]" : "text-[var(--ww-muted)]"}`}
          >
            {t(lang, item.key)}
          </Link>
        ))}
      </nav>
    </div>
  );
}
