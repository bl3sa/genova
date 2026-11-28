import { type NextRequest, NextResponse } from "next/server";
import { proxyExplorerRequest } from "../../../lib/backend";
import { maxQueryLength } from "../../../lib/explorer";

export async function GET(request: NextRequest) {
  const query = request.nextUrl.searchParams.get("q")?.trim() ?? "";
  if (query.length < 1 || query.length > maxQueryLength) {
    return NextResponse.json({ detail: `Enter a genetics term or gene symbol up to ${maxQueryLength} characters.` }, { status: 422 });
  }

  return proxyExplorerRequest("/api/explore", new URLSearchParams({ q: query }));
}
