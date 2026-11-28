import re

from .models import ExplorerResult, GlossaryDetails, GlossaryResult, Source
from .variant_terms import VARIANT_TERMS


def normalize_glossary_text(text: str) -> str:
    return re.sub(r"[\W_]+", " ", text.casefold()).strip()


TITLES = {normalize_glossary_text(title): title for title in VARIANT_TERMS}
CATEGORIES = sorted({entry["category"] for entry in VARIANT_TERMS.values()})
CATEGORY_BY_KEY = {normalize_glossary_text(category): category for category in CATEGORIES}
ALIASES = {
    "germline": "Germline mutation",
    "somatic": "Somatic mutation",
    "point mutation": "Single-nucleotide substitution",
    "substitution": "Single-nucleotide substitution",
    "single nucleotide substitution": "Single-nucleotide substitution",
    "point mutation (substitution)": "Single-nucleotide substitution",
    "silent": "Silent / synonymous",
    "silent mutation": "Silent / synonymous",
    "synonymous": "Silent / synonymous",
    "synonymous mutation": "Silent / synonymous",
    "synonymous variant": "Silent / synonymous",
    "missense mutation": "Missense",
    "missense variant": "Missense",
    "nonsense mutation": "Nonsense",
    "nonsense variant": "Nonsense",
    "frameshift mutation": "Frameshift",
    "frameshift variant": "Frameshift",
    "in frame insertion": "In-frame insertion/deletion",
    "in frame deletion": "In-frame insertion/deletion",
    "chromosomal mutation": "Chromosomal mutations",
}

CHROMOSOME_REFERENCE_NOTE = (
    "This entry describes structural chromosome changes, not numerical "
    "chromosome abnormalities such as trisomy or monosomy."
)
VERIFICATION_NOTES = {
    "Germline mutation": [
        "The supplied NCI links lead to a genetic testing fact sheet and the general dictionary. "
        "Check the definition against NCI’s specific germline mutation entry."
    ],
    "Somatic mutation": [
        "NCI’s somatic mutation definition excludes changes in egg or sperm cells. "
        "The inheritance exception in the impact section concerns gonadal mosaicism, when some egg or sperm cells carry the change."
    ],
    "Point mutation (substitution)": [
          "This entry describes a substitution of one nucleotide for another. "
          "The term point mutation is sometimes used more broadly for single-base changes."
    ],
    "Nonsense": [
        "The example uses RNA codons. The definition describes the underlying DNA substitution."
    ],
    "In-frame insertion/deletion": [
        "The cited NCBI chapter discusses in-frame whole-exon deletions. The example here does not specify "
        "the codon boundaries. A three-base deletion that crosses a boundary can also alter the amino acid at the junction."
    ],
    "Chromosomal mutations": [CHROMOSOME_REFERENCE_NOTE],
    "Inversion": [CHROMOSOME_REFERENCE_NOTE],
    "Translocation": [CHROMOSOME_REFERENCE_NOTE],
}
CHROMOSOME_VERIFICATION_SOURCE = Source(
    name="MedlinePlus",
    title="Changes in chromosome structure",
    url="https://medlineplus.gov/genetics/understanding/mutationsanddisorders/structuralchanges/",
)
VERIFICATION_SOURCES = {
    "Germline mutation": [
        Source(
            name="NCI",
            title="Germline mutation",
            url="https://www.cancer.gov/publications/dictionaries/genetics-dictionary/def/germline-mutation",
        )
    ],
    "Somatic mutation": [
        Source(
            name="NCI",
            title="Gonadal mosaicism",
            url="https://www.cancer.gov/publications/dictionaries/genetics-dictionary/def/gonadal-mosaicism",
        )
    ],
    "Nonsense": [
        Source(
            name="NCBI Datasets",
            title="The Genetic Codes",
            url="https://www.ncbi.nlm.nih.gov/datasets/docs/v2/data-processing/taxonomy-processing/genetic-codes/",
        )
    ],
    "In-frame insertion/deletion": [
        Source(
            name="NCBI Bookshelf",
            title="Mutation, Repair and Recombination",
            url="https://www.ncbi.nlm.nih.gov/books/NBK21114/",
        )
    ],
    "Chromosomal mutations": [CHROMOSOME_VERIFICATION_SOURCE],
    "Inversion": [CHROMOSOME_VERIFICATION_SOURCE],
    "Translocation": [CHROMOSOME_VERIFICATION_SOURCE],
}


def variant_result(title: str, query: str) -> ExplorerResult:
    entry = VARIANT_TERMS[title]
    return ExplorerResult(
        query=query,
        title=title,
        type="concept",
        description=entry["simple"],
        advanced_description=None,
        explanation_kind="editorial",
        sources=[
            Source(name=label.split(" – ", maxsplit=1)[0], title=label, url=url)
            for label, url in entry["sources"]
        ],
        notice=None,
        glossary=GlossaryDetails(
            category=entry["category"],
            mechanism=entry["mechanism"],
            example=entry["example"],
            impact=entry["impact"],
            verification_notes=VERIFICATION_NOTES.get(title, []),
            verification_sources=VERIFICATION_SOURCES.get(title, []),
        ),
    )


def find_variant(query: str) -> ExplorerResult | None:
    key = normalize_glossary_text(query)
    title = TITLES.get(key) or ALIASES.get(key)
    return variant_result(title, query) if title else None


def search_variants(query: str, category: str | None) -> GlossaryResult:
    key = normalize_glossary_text(query)
    alias_match = ALIASES.get(key)
    entries = []
    for title, entry in VARIANT_TERMS.items():
        if category is not None and entry["category"] != category:
            continue
        if query and title != alias_match:
            fields = (title, entry["simple"])
            if not key or all(key not in normalize_glossary_text(field) for field in fields):
                continue
        entries.append(variant_result(title, query))
    return GlossaryResult(categories=CATEGORIES, entries=entries)
