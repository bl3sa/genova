from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

import httpx
from fastapi import FastAPI, HTTPException, Query, Request

from .analysis.vcf_routes import router as vcf_router
from .config import Settings
from .explorer.glossary import CATEGORY_BY_KEY, search_glossary
from .explorer.matching import normalize_glossary_text
from .explorer.models import ExplorerResult, GlossaryResult
from .explorer.ncbi import SourceUnavailable
from .explorer.service import explore


def normalize_query(query: str) -> str:
    if len(query) > 100:
        raise HTTPException(status_code=422, detail="Use 100 characters or fewer.")
    return " ".join(query.split())


def create_app(
    settings: Settings | None = None,
    *,
    transport: httpx.AsyncBaseTransport | None = None,
) -> FastAPI:
    config = settings if settings is not None else Settings.from_environment()

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        async with httpx.AsyncClient(timeout=10, transport=transport) as http:
            application.state.http = http
            yield

    application = FastAPI(title="Genova API", lifespan=lifespan)
    application.include_router(vcf_router)

    @application.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @application.get("/api/explore", response_model_exclude_unset=True)
    async def search(
        request: Request,
        q: Annotated[str, Query(description="Genetics term or human gene symbol")] = "",
    ) -> ExplorerResult:
        query = normalize_query(q)
        if not query:
            raise HTTPException(status_code=422, detail="Enter a genetics term or gene symbol.")

        try:
            result = await explore(request.app.state.http, query, config)
        except SourceUnavailable as exc:
            raise HTTPException(
                status_code=503,
                detail="NCBI Gene is temporarily unavailable. Try again or search for a term like allele.",
            ) from exc

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="No reliable match found. Try a common term like allele or a gene symbol like BRCA1.",
            )

        return result

    @application.get("/api/explore/glossary", response_model_exclude_unset=True)
    async def glossary(
        q: Annotated[str, Query(description="Search genetics terms or variant names and definitions")] = "",
        category: Annotated[str, Query(description="Filter by the glossary category name")] = "",
    ) -> GlossaryResult:
        query = normalize_query(q)
        requested_category = normalize_query(category)
        matched_category = CATEGORY_BY_KEY.get(normalize_glossary_text(requested_category))
        if requested_category and matched_category is None:
            raise HTTPException(status_code=422, detail="Choose one of the listed glossary categories.")

        return search_glossary(query, matched_category)

    return application


app = create_app()
