import { type NextRequest } from "next/server";
import { proxyExplorerRequest } from "../../../../lib/backend";

export function GET(request: NextRequest) {
  const params = new URLSearchParams();
  for (const name of ["q", "category"]) {
    const value = request.nextUrl.searchParams.get(name);
    if (value !== null) params.set(name, value);
  }
  return proxyExplorerRequest("/api/explore/glossary", params);
}
