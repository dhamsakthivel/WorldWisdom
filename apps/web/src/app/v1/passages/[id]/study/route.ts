import { NextResponse } from "next/server";
import { catalogStudy } from "@/lib/catalog";

export async function GET(_: Request, { params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const study = catalogStudy(id);
  if (!study) return NextResponse.json({ detail: "Passage not found" }, { status: 404 });
  return NextResponse.json(study);
}
