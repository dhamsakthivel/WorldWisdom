"use client";

import { api } from "./api";

const TOKEN_KEY = "ww.guest.token";
const PREFS_KEY = "ww.prefs";

export type Prefs = {
  language: "en" | "ta" | "hi";
  theme: "light" | "dark";
  onboardingComplete: boolean;
  interests: string[];
  feedMode: "personalized" | "sequential" | "discovery";
  showOriginalVerse: boolean;
};

const defaultPrefs: Prefs = {
  language: "en",
  theme: "light",
  onboardingComplete: false,
  interests: [],
  feedMode: "sequential",
  showOriginalVerse: false,
};

export function readPrefs(): Prefs {
  if (typeof window === "undefined") return defaultPrefs;
  try {
    return { ...defaultPrefs, ...JSON.parse(localStorage.getItem(PREFS_KEY) || "{}") };
  } catch {
    return defaultPrefs;
  }
}

export function writePrefs(prefs: Partial<Prefs>) {
  const next = { ...readPrefs(), ...prefs };
  localStorage.setItem(PREFS_KEY, JSON.stringify(next));
  document.documentElement.dataset.theme = next.theme;
  document.documentElement.lang = next.language;
  window.dispatchEvent(new Event("ww-prefs"));
  return next;
}

export async function ensureToken(): Promise<string> {
  const existing = localStorage.getItem(TOKEN_KEY);
  if (existing) return existing;
  const session = await api.guest();
  localStorage.setItem(TOKEN_KEY, session.token);
  return session.token;
}
