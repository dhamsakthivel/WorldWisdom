import { NextResponse } from "next/server";

export function GET() {
  return NextResponse.json({ items: [] });
}

export function POST() {
  return NextResponse.json({ ok: true });
}
