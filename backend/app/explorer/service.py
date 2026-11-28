import re

import httpx

from ..config import Settings
from .ai import generate_explanation
from .catalog import ALIASES, CONCEPTS, SAVED_GENES
from .glossary import find_variant
from .models import Evidence, ExplorerResult
from .ncbi import SourceUnavailable, fetch_gene

GENE_SYMBOL = re.compile(r"[A-Z0-9][A-Z0-9._-]{0,39}", re.ASCII)


async def find_evidence(
    client: httpx.AsyncClient,
    query: str,
    settings: Settings,
) -> Evidence | None:
    key = query.casefold()
    concept = CONCEPTS.get(ALIASES.get(key, key))
    if concept is not None:
        return concept

    symbol = query.upper()
    if not GENE_SYMBOL.fullmatch(symbol):
        return None

    saved = SAVED_GENES.get(symbol)
    try:
        live = await fetch_gene(client, symbol, settings.ncbi_api_key)
    except SourceUnavailable:
        if saved is None:
            raise
        return saved

    return live or saved


async def explore(
    client: httpx.AsyncClient,
    query: str,
    settings: Settings,
) -> ExplorerResult | None:
    variant = find_variant(query)
    if variant is not None:
        return variant

    evidence = await find_evidence(client, query, settings)
    if evidence is None:
        return None

    explanation = evidence.explanation
    kind = evidence.kind
    notice = evidence.notice
    if settings.ai_api_key:
        generated = await generate_explanation(client, settings, evidence)
        if generated is not None:
            explanation = generated
            kind = "ai"
            if notice:
                notice = "The AI explanation uses Genova’s saved summary of the NCBI Gene record."
        else:
            fallback = "The AI explanation is unavailable. Showing the source-based result."
            notice = f"{notice} {fallback}" if notice else fallback

    return ExplorerResult(
        query=query,
        title=evidence.title,
        type=evidence.type,
        description=explanation.description,
        advanced_description=explanation.advanced_description,
        explanation_kind=kind,
        sources=[evidence.source],
        notice=notice,
    )
