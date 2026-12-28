import { NextResponse } from "next/server";

export function GET() {
  return NextResponse.json({ user_id: "local-guest", guest: true, preferences: {}, progress: null, bookmark_count: 0 });
}
