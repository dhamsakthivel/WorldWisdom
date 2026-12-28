"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { t, type Lang } from "@/lib/i18n";
import { readPrefs, writePrefs } from "@/lib/session";

const INTERESTS = ["interest.calm", "interest.work", "interest.love", "interest.courage", "interest.learning", "interest.purpose"];

export default function OnboardingPage() {
  const router = useRouter();
  const [step, setStep] = useState(0);
  const [lang, setLang] = useState<Lang>("en");
  const [interests, setInterests] = useState<string[]>([]);

  useEffect(() => {
    const prefs = readPrefs();
    if (prefs.onboardingComplete) router.replace("/feed");
    setLang(prefs.language);
  }, [router]);

  function chooseLang(next: Lang) {
    setLang(next);
    writePrefs({ language: next });
  }

  function finish() {
    writePrefs({ onboardingComplete: true, interests, language: lang, feedMode: interests.length ? "personalized" : "sequential" });
    router.push("/feed");
  }

  return (
    <main className="relative min-h-screen overflow-hidden">
      <img src="/assets/images/bg-library-hall.jpg" alt="" className="absolute inset-0 h-full w-full object-cover" />
      <div className="absolute inset-0 bg-[rgba(16,40,32,0.72)]" />
      <div className="relative z-10 mx-auto flex min-h-screen max-w-xl flex-col justify-end px-6 py-12 text-[var(--ww-ivory)]">
        <p className="text-sm tracking-[0.2em] text-[var(--ww-gold)] uppercase">World Wisdom</p>
        <h1 className="editorial mt-3 text-4xl">Ancient Wisdom. Modern Life.</h1>
        {step === 0 && (
          <section className="mt-10">
            <h2 className="text-xl">{t(lang, "onboarding.language")}</h2>
            <div className="mt-4 grid gap-3">
              {[
                ["en", "English"],
                ["ta", "தமிழ்"],
                ["hi", "हिन्दी"],
              ].map(([code, label]) => (
                <button
                  key={code}
                  className={`rounded-2xl border px-4 py-3 text-left ${lang === code ? "border-[var(--ww-gold)] bg-white/10" : "border-white/20"}`}
                  onClick={() => chooseLang(code as Lang)}
                >
                  {label}
                </button>
              ))}
            </div>
            <button className="mt-8 rounded-full bg-[var(--ww-gold)] px-5 py-3 text-[var(--ww-forest)]" onClick={() => setStep(1)}>
              {t(lang, "onboarding.continue")}
            </button>
          </section>
        )}
        {step === 1 && (
          <section className="mt-10">
            <h2 className="text-xl">{t(lang, "onboarding.interests")}</h2>
            <p className="mt-2 text-sm text-white/70">{t(lang, "onboarding.interestsHint")}</p>
            <div className="mt-4 flex flex-wrap gap-2">
              {INTERESTS.map((key) => {
                const active = interests.includes(key);
                return (
                  <button
                    key={key}
                    className={`rounded-full px-4 py-2 text-sm ${active ? "bg-[var(--ww-gold)] text-[var(--ww-forest)]" : "border border-white/25"}`}
                    onClick={() => setInterests((current) => (active ? current.filter((item) => item !== key) : [...current, key]))}
                  >
                    {t(lang, key)}
                  </button>
                );
              })}
            </div>
            <div className="mt-8 flex gap-3">
              <button className="rounded-full bg-[var(--ww-gold)] px-5 py-3 text-[var(--ww-forest)]" onClick={finish}>
                {t(lang, "onboarding.begin")}
              </button>
              <button className="rounded-full border border-white/30 px-5 py-3" onClick={finish}>
                {t(lang, "onboarding.skip")}
              </button>
            </div>
          </section>
        )}
      </div>
    </main>
  );
}
