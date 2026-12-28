import type { Metadata } from "next";
import Link from "next/link";
import { API_URL, assetUrl, type Card } from "@/lib/api";
import { catalogPassage } from "@/lib/catalog";

async function load(id: string): Promise<Card | null> {
  if (!API_URL) return catalogPassage(id);
  const response = await fetch(`${API_URL}/v1/passages/${id}`, { cache: "no-store" });
  if (!response.ok) return catalogPassage(id);
  return response.json();
}

export async function generateMetadata({ params }: { params: Promise<{ id: string }> }): Promise<Metadata> {
  const { id } = await params;
  const card = await load(id);
  if (!card) return { title: "World Wisdom" };
  return {
    title: `${card.stable_ref} · World Wisdom`,
    description: card.translation?.text || card.original_text,
    openGraph: {
      title: card.stable_ref,
      description: card.translation?.text || card.original_text,
      images: [assetUrl(card.background_image)],
    },
  };
}

export default async function PublicPassagePage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const card = await load(id);
  if (!card) {
    return <main className="p-8">This teaching is not available.</main>;
  }
  return (
    <main className="relative min-h-screen">
      <img src={assetUrl(card.background_image)} alt="" className="absolute inset-0 h-full w-full object-cover" />
      <div className="absolute inset-0 bg-[rgba(16,40,32,0.78)]" />
      <article className="relative z-10 mx-auto flex min-h-screen max-w-3xl flex-col justify-end px-6 py-16 text-[var(--ww-ivory)]">
        <p className="text-sm tracking-[0.18em] text-[var(--ww-gold)] uppercase">{card.work.title}</p>
        <h1 className="tamil mt-4 text-4xl leading-snug">{card.original_text}</h1>
        <p className="editorial mt-6 text-xl">{card.translation?.text}</p>
        <p className="mt-4 text-sm text-white/80">{card.simple_meaning?.body}</p>
        <div className="mt-8 flex gap-3">
          <Link href={`/study/${card.id}`} className="rounded-full bg-[var(--ww-gold)] px-5 py-3 text-[var(--ww-forest)]">
            Deep study
          </Link>
          <Link href="/feed" className="rounded-full border border-white/30 px-5 py-3">
            Open feed
          </Link>
        </div>
      </article>
    </main>
  );
}
