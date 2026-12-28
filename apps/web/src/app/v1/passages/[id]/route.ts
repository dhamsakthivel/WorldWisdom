import { NextResponse } from "next/server";
import { catalogPassage } from "@/lib/catalog";

export async function GET(request: Request, { params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const lang = new URL(request.url).searchParams.get("lang") || "en";
  const card = catalogPassage(id, lang);
  if (!card) return NextResponse.json({ detail: "Passage not found" }, { status: 404 });
  return NextResponse.json(card);
}
