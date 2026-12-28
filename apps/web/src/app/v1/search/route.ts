import { NextRequest, NextResponse } from "next/server";
import { catalogSearch } from "@/lib/catalog";

export function GET(request: NextRequest) {
  const q = request.nextUrl.searchParams.get("q") || "";
  return NextResponse.json(catalogSearch(q, request.nextUrl.searchParams.get("lang") || "en"));
}
