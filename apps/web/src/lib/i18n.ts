import en from "../locales/en.json";
import ta from "../locales/ta.json";
import hi from "../locales/hi.json";

const tables = { en, ta, hi } as const;

export type Lang = keyof typeof tables;

export function t(lang: Lang, key: string) {
  const table = tables[lang] as Record<string, string>;
  return table[key] || (tables.en as Record<string, string>)[key] || key;
}
