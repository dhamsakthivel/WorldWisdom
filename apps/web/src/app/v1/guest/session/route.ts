import { NextResponse } from "next/server";

export function POST() {
  return NextResponse.json({ token: "local-guest", user_id: "local-guest", guest: true });
}
