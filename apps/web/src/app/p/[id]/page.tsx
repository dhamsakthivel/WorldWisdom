import type { Metadata } from "next";
import Link from "next/link";
import { ShareActions } from "@/components/ShareActions";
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
    title: `${card.headline || card.stable_ref} · World Wisdom`,
    description: card.simple_meaning?.body || card.original_text,
    openGraph: {
      title: card.headline || card.stable_ref,
      description: card.simple_meaning?.body || card.original_text,
      images: [assetUrl(card.visual_asset_url || card.background_image)],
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
    <main className="mx-auto flex min-h-screen w-full max-w-2xl flex-col px-5 py-10">
      <img
        src={assetUrl(card.visual_asset_url || card.background_image)}
        alt={card.visual_concept || card.stable_ref}
        className="h-72 w-full rounded-[28px] object-cover"
      />
      <p className="mt-6 text-sm tracking-[0.16em] text-[var(--ww-gold)] uppercase">
        {card.work.title} · {card.stable_ref}
      </p>
      <h1 className="editorial mt-3 text-4xl leading-tight">{card.headline || card.original_text}</h1>
      {card.simple_meaning?.body && <p className="mt-4 text-lg leading-relaxed">{card.simple_meaning.body}</p>}
      {card.practical_takeaway && <p className="mt-3 text-base text-[var(--ww-sage)]">{card.practical_takeaway}</p>}
      <ShareActions card={card} />
      <div className="mt-4 flex gap-3">
        <Link href={`/study/${card.id}`} className="rounded-full border border-[var(--ww-line)] px-5 py-3">
          Deep study
        </Link>
        <Link href="/feed" className="rounded-full border border-[var(--ww-line)] px-5 py-3">
          Open feed
        </Link>
      </div>
    </main>
  );
}
