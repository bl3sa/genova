from enum import IntEnum

from .catalog import ALIASES as CONCEPT_ALIASES
from .catalog import CONCEPTS
from .matching import is_spelling_match, is_term_query, normalize_glossary_text
from .models import ExplorerResult, GlossaryDetails, GlossaryResult, Source
from .variant_terms import POINT_MUTATION_SUBSTITUTION, VARIANT_TERMS


TITLES = {normalize_glossary_text(title): title for title in VARIANT_TERMS}
CATEGORIES = sorted({entry["category"] for entry in VARIANT_TERMS.values()})
CATEGORY_BY_KEY = {normalize_glossary_text(category): category for category in CATEGORIES}
ALIASES = {
    "germline": "Germline mutation",
    "somatic": "Somatic mutation",
    "point mutation": POINT_MUTATION_SUBSTITUTION,
    "substitution": POINT_MUTATION_SUBSTITUTION,
    "single nucleotide substitution": POINT_MUTATION_SUBSTITUTION,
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
NAMES = {
    title: (normalize_glossary_text(title), *(alias for alias, match in ALIASES.items() if match == title))
    for title in VARIANT_TERMS
}
CONCEPT_NAMES = {
    term: (term, *(alias for alias, match in CONCEPT_ALIASES.items() if match == term))
    for term in CONCEPTS
}

CHROMOSOME_REFERENCE_NOTE = (
    "The original MedlinePlus citation covers changes in chromosome number, such as trisomy and monosomy. "
    "The companion article covers the structural chromosome changes described in this entry."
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
    POINT_MUTATION_SUBSTITUTION: [
        "This entry covers single-nucleotide substitutions. NHGRI uses point mutation more broadly "
        "for the substitution, insertion, or deletion of one base pair."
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


class MatchRank(IntEnum):
    EXACT = 0
    TITLE_PREFIX = 1
    ALIAS_PREFIX = 2
    TITLE_FRAGMENT = 3
    DEFINITION_FRAGMENT = 4
    SPELLING = 5


def rank_entry(
    key: str, names: tuple[str, ...], definition: str, allow_spelling: bool,
) -> tuple[MatchRank, str | None] | None:
    if key in names:
        return MatchRank.EXACT, None
    for index, name in enumerate(names):
        if name.startswith(key):
            rank = MatchRank.TITLE_PREFIX if index == 0 else MatchRank.ALIAS_PREFIX
            return rank, name if allow_spelling and is_spelling_match(key, name) else None
    if key in names[0]:
        return MatchRank.TITLE_FRAGMENT, None
    if key in normalize_glossary_text(definition):
        return MatchRank.DEFINITION_FRAGMENT, None
    if allow_spelling:
        for name in names:
            if is_spelling_match(key, name):
                return MatchRank.SPELLING, name
    return None


def search_glossary(query: str, category: str | None) -> GlossaryResult:
    variants = {
        title: entry for title, entry in VARIANT_TERMS.items()
        if category is None or entry["category"] == category
    }
    if not query:
        return GlossaryResult(categories=CATEGORIES, entries=[variant_result(title, query) for title in variants])

    key = normalize_glossary_text(query)
    if not key:
        return GlossaryResult(categories=CATEGORIES, entries=[])

    allow_spelling = is_term_query(query)
    matches: list[tuple[MatchRank, str | None, ExplorerResult]] = []
    for title, entry in variants.items():
        ranked = rank_entry(key, NAMES[title], entry["simple"], allow_spelling)
        if ranked is not None:
            rank, spelling = ranked
            matches.append((rank, title if spelling else None, variant_result(title, query)))

    if category is None:
        for term, evidence in CONCEPTS.items():
            ranked = rank_entry(key, CONCEPT_NAMES[term], evidence.explanation.description, allow_spelling)
            if ranked is not None:
                rank, spelling = ranked
                matches.append((rank, spelling, evidence.to_result(query)))

    matches.sort(key=lambda match: match[0])
    if matches and matches[0][0] <= MatchRank.ALIAS_PREFIX:
        matches = [match for match in matches if match[0] != MatchRank.SPELLING]
    result = GlossaryResult(categories=CATEGORIES, entries=[entry for _, _, entry in matches])
    if matches:
        rank, spelling, _ = matches[0]
        if spelling and (len(matches) == 1 or matches[1][0] > rank):
            return result.model_copy(update={"suggestion": spelling})
    return result
