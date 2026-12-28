import { NextResponse } from "next/server";
import { catalogTopics } from "@/lib/catalog";

export function GET() {
  return NextResponse.json(catalogTopics());
}
