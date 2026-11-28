import re
from asyncio import timeout

import httpx

from ..config import Settings
from .ai import generate_explanation
from .catalog import ALIASES, CONCEPTS, SAVED_GENES
from .glossary import ALIASES as VARIANT_ALIASES
from .glossary import NAMES as VARIANT_NAMES
from .glossary import find_variant
from .matching import is_spelling_match, is_term_query, normalize_glossary_text
from .models import Evidence, ExplorerResult
from .ncbi import SourceUnavailable, fetch_gene

GENE_SYMBOL = re.compile(r"[A-Z0-9][A-Z0-9._-]{0,39}", re.ASCII)
LOCAL_TERM_GENE_PROBE_SECONDS = 0.75
TERM_INDEX = (
    tuple((normalize_glossary_text(term), term, term, False) for term in (*CONCEPTS, *VARIANT_NAMES))
    + tuple((alias, alias, target, True) for alias, target in (*ALIASES.items(), *VARIANT_ALIASES.items()))
)


def find_similar_result(query: str) -> ExplorerResult | None:
    """Return only an unambiguous match from the local, source-backed term index."""
    if not is_term_query(query):
        return None
    key = normalize_glossary_text(query)
    if len(key) < 3:
        return None

    matches = []
    for normalized, spelling, target, is_alias in TERM_INDEX:
        typo = is_spelling_match(key, normalized)
        if normalized.startswith(key):
            rank = int(is_alias)
        elif typo:
            rank = 2
        else:
            continue
        matches.append((rank, target, spelling, typo))

    if not matches:
        return None
    rank, target, spelling, typo = min(matches, key=lambda match: match[0])
    if any(match_rank == rank and match_target != target for match_rank, match_target, _, _ in matches):
        return None

    result = find_variant(target)
    if result is None:
        result = CONCEPTS[target].to_result(query)
    changes = {"query": query}
    if typo:
        changes["suggestion"] = spelling
    return result.model_copy(update=changes)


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

    key = query.casefold()
    local = None if key in CONCEPTS or key in ALIASES else find_similar_result(query)
    # Give a fast exact gene match priority, without holding a known local term for a slow lookup.
    grace = LOCAL_TERM_GENE_PROBE_SECONDS if (
        local is not None and query.isalpha() and not query.isupper() and query.upper() not in SAVED_GENES
    ) else None
    try:
        async with timeout(grace):
            evidence = await find_evidence(client, query, settings)
    except (SourceUnavailable, TimeoutError):
        if local is None:
            raise
        return local
    if evidence is None:
        return local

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
