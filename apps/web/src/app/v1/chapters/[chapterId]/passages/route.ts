import { NextResponse } from "next/server";
import { catalogChapterPassages } from "@/lib/catalog";

export async function GET(request: Request, { params }: { params: Promise<{ chapterId: string }> }) {
  const { chapterId } = await params;
  const lang = new URL(request.url).searchParams.get("lang") || "en";
  return NextResponse.json(catalogChapterPassages(chapterId, lang));
}
