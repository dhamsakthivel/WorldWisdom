import { NextResponse } from "next/server";
import { catalogChapters } from "@/lib/catalog";

export async function GET(_: Request, { params }: { params: Promise<{ workId: string }> }) {
  const { workId } = await params;
  return NextResponse.json(catalogChapters(workId));
}
