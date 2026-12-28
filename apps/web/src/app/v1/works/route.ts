import { NextResponse } from "next/server";
import { catalogWorks } from "@/lib/catalog";

export function GET() {
  return NextResponse.json(catalogWorks());
}
