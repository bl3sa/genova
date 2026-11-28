import { NextResponse } from "next/server";
import { getBackendUrl } from "../../../lib/backend";

export const runtime = "nodejs";

const responseHeaders = { "Cache-Control": "no-store" };

function errorResponse(status: number, detail: string) {
  return NextResponse.json({ detail }, { status, headers: responseHeaders });
}

function isAnalysisResponse(value: unknown) {
  return typeof value === "object" && value !== null &&
    "filename" in value && typeof value.filename === "string" &&
    "variants" in value && Array.isArray(value.variants) &&
    "number_of_variants" in value && value.number_of_variants === value.variants.length &&
    "annotations" in value && Array.isArray(value.annotations);
}

const unexpectedEnsemblResponse = "Ensembl VEP returned an unexpected annotation response. Try again.";

function analysisErrorDetail(value: unknown) {
  return value && typeof value === "object" && "detail" in value && typeof value.detail === "string"
    ? value.detail
    : null;
}

export async function POST(request: Request) {
  const contentType = request.headers.get("content-type");
  if (!contentType || !/^multipart\/form-data\s*(?:;|$)/i.test(contentType) || !request.body) {
    return errorResponse(400, "Please select a .vcf file to upload.");
  }

  // Give FastAPI time to read the upload and wait for Ensembl's 30-second request.
  const timeout = AbortSignal.timeout(60_000);
  const options: RequestInit & { duplex: "half" } = {
    method: "POST",
    body: request.body,
    duplex: "half",
    headers: { "Content-Type": contentType, Accept: "application/json" },
    cache: "no-store",
    redirect: "error",
    signal: AbortSignal.any([request.signal, timeout]),
  };

  try {
    const upstream = await fetch(new URL("/api/upload-vcf", getBackendUrl()), options);
    if (!upstream.ok) {
      let detail: string | null = null;
      if (upstream.status === 400 || upstream.status === 502) {
        detail = analysisErrorDetail(await upstream.json().catch(() => null));
      } else {
        await upstream.body?.cancel().catch(() => undefined);
      }
      if (timeout.aborted) {
        return errorResponse(504, "The analysis timed out. Please try again.");
      }
      switch (upstream.status) {
        case 400:
          if (detail && /^(VCF line \d+\b|The VCF\b|The file must start\b|No variant records\b)/.test(detail)) {
            return errorResponse(400, detail);
          }
          return errorResponse(400, "The server couldn’t read this VCF. Check the file and try again.");
        case 415:
        case 422:
          return errorResponse(upstream.status, "The server couldn’t read this VCF. Check the file and try again.");
        case 502:
          return errorResponse(502, detail === unexpectedEnsemblResponse
            ? detail
            : "Ensembl VEP couldn’t complete the annotation. Try again in a moment.");
        case 503:
          return errorResponse(503, "The analysis backend is unavailable. Check that FastAPI is running and try again.");
        default:
          return errorResponse(upstream.status, "The analysis server couldn’t finish processing this file.");
      }
    }

    const data: unknown = await upstream.json().catch(() => null);
    if (timeout.aborted) {
      return errorResponse(504, "The analysis timed out. Please try again.");
    }
    if (!isAnalysisResponse(data)) {
      return errorResponse(502, "The analysis backend returned an unexpected response. Please try again.");
    }
    return NextResponse.json(data, { status: upstream.status, headers: responseHeaders });
  } catch {
    if (timeout.aborted) {
      return errorResponse(504, "The analysis timed out. Please try again.");
    }
    return errorResponse(503, "Couldn’t reach the analysis backend. Check that FastAPI is running and try again.");
  }
}
