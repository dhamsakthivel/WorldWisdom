import { NextResponse } from "next/server";
import { catalogChapterPassages } from "@/lib/catalog";

export async function GET(_: Request, { params }: { params: Promise<{ chapterId: string }> }) {
  const { chapterId } = await params;
  return NextResponse.json(catalogChapterPassages(chapterId));
}
