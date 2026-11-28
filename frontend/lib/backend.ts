import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { parseEnv } from "node:util";
import { NextResponse } from "next/server";
import { serviceUnavailable } from "./explorer";

export function getBackendUrl() {
  if (process.env.BACKEND_URL) return process.env.BACKEND_URL;

  try {
    const rootEnv = readFileSync(resolve(process.cwd(), "..", ".env"), "utf-8");
    return parseEnv(rootEnv).BACKEND_URL || "http://127.0.0.1:8000";
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code !== "ENOENT") throw error;
    return "http://127.0.0.1:8000";
  }
}

export async function proxyExplorerRequest(path: "/api/explore" | "/api/explore/glossary", params: URLSearchParams) {
  try {
    const url = new URL(path, getBackendUrl());
    url.search = params.toString();
    const upstream = await fetch(url, { cache: "no-store", signal: AbortSignal.timeout(30_000) });
    return NextResponse.json(await upstream.json(), { status: upstream.status });
  } catch {
    return NextResponse.json({ detail: serviceUnavailable }, { status: 503 });
  }
}
