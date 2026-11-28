from asyncio import timeout
from dataclasses import replace
from textwrap import shorten

import httpx
from pydantic import AliasChoices, BaseModel, Field

from .catalog import SAVED_GENES, ncbi_source
from .models import Evidence, Explanation

NCBI_DATASETS = "https://api.ncbi.nlm.nih.gov/datasets/v2"
HUMAN_TAXON = 9606


class SourceUnavailable(Exception):
    """The source could not return a usable response."""


class GeneSummary(BaseModel):
    source: str = ""
    description: str = ""


class GeneRecord(BaseModel):
    gene_id: str = Field(
        validation_alias=AliasChoices("gene_id", "geneId"), pattern=r"^[0-9]+$"
    )
    symbol: str = Field(max_length=40)
    tax_id: int = Field(validation_alias=AliasChoices("tax_id", "taxId"))
    description: str = ""
    type: str = ""
    chromosomes: list[str] = Field(default_factory=list)
    summary: list[GeneSummary] = Field(default_factory=list)


class GeneMatch(BaseModel):
    gene: GeneRecord | None = None


class GenePage(BaseModel):
    reports: list[GeneMatch] = Field(default_factory=list)


async def fetch_gene(
    client: httpx.AsyncClient,
    symbol: str,
    api_key: str,
) -> Evidence | None:
    url = f"{NCBI_DATASETS}/gene/symbol/{symbol}/taxon/{HUMAN_TAXON}/dataset_report"
    headers = {"Accept": "application/json"}
    if api_key:
        headers["api-key"] = api_key

    try:
        async with timeout(5):
            response = await client.get(url, headers=headers)
        if response.status_code == 404:
            return None

        response.raise_for_status()
        page = GenePage.model_validate(response.json())
    except (TimeoutError, httpx.HTTPError, ValueError) as exc:
        raise SourceUnavailable from exc

    records = []
    for match in page.reports:
        gene = match.gene
        if gene is not None and gene.symbol.upper() == symbol and gene.tax_id == HUMAN_TAXON:
            records.append(gene)
    if len(records) != 1:
        return None

    record = records[0]
    source = ncbi_source(record.symbol, record.gene_id)
    summaries = [item for item in record.summary if item.description.strip()]
    refseq = next((item for item in summaries if item.source.casefold() == "refseq"), None)
    selected_summary = refseq or next(iter(summaries), None)
    summary = selected_summary.description.strip() if selected_summary else ""
    summary_source = "NCBI RefSeq" if refseq else "NCBI Gene"
    name = shorten(record.description, width=300, placeholder="…")
    description = f"{record.symbol} is a human gene."
    if name:
        description += f" NCBI lists its name as {name}."
    if record.type == "PROTEIN_CODING":
        description += " It contains instructions for making a protein."
    if record.chromosomes:
        chromosome_list = shorten(", ".join(record.chromosomes), width=100, placeholder="…")
        description += f" NCBI lists its chromosome location as {chromosome_list}."

    facts = f"{description}\n{summary[:3000]}".strip()
    saved = SAVED_GENES.get(record.symbol.upper())
    if saved is not None and saved.source.url == source.url:
        return replace(saved, source=source, facts=facts, notice=None)

    return Evidence(
        title=record.symbol,
        type="gene",
        source=source,
        kind="source",
        explanation=Explanation(
            description=description,
            advanced_description=(
                f"From {summary_source}: {shorten(summary, width=1400, placeholder='…')}"
                if summary
                else None
            ),
        ),
        facts=facts,
    )
