import { NextResponse } from "next/server";
import { catalogStudy } from "@/lib/catalog";

export async function GET(request: Request, { params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const lang = new URL(request.url).searchParams.get("lang") || "en";
  const study = catalogStudy(id, lang);
  if (!study) return NextResponse.json({ detail: "Passage not found" }, { status: 404 });
  return NextResponse.json(study);
}
