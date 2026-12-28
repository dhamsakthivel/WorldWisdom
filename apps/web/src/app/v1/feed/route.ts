import { NextRequest, NextResponse } from "next/server";
import { catalogFeed } from "@/lib/catalog";

export function GET(request: NextRequest) {
  const params = request.nextUrl.searchParams;
  const limit = Math.min(Number(params.get("limit") || 8), 20);
  return NextResponse.json(
    catalogFeed(params.get("mode") || "sequential", params.get("cursor"), limit, params.get("lang") || "en", params.get("interests") || ""),
  );
}
