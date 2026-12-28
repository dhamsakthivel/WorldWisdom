import { NextResponse } from "next/server";
import { catalogPassage } from "@/lib/catalog";

export async function GET(_: Request, { params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const card = catalogPassage(id);
  if (!card) return NextResponse.json({ detail: "Passage not found" }, { status: 404 });
  return NextResponse.json(card);
}
