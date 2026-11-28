import re


def normalize_glossary_text(text: str) -> str:
    return re.sub(r"[\W_]+", " ", text.casefold()).strip()


def is_term_query(query: str) -> bool:
    """Limit approximate matching to term-like queries, excluding identifier syntax."""
    return re.fullmatch(r"[a-z /()\-]+", query, flags=re.ASCII | re.IGNORECASE) is not None


def is_spelling_match(query: str, term: str) -> bool:
    """Check for exactly one Damerau–Levenshtein edit in two normalized terms."""
    if min(len(query), len(term)) < 5 or abs(len(query) - len(term)) > 1 or query == term:
        return False

    shorter, longer = (query, term) if len(query) <= len(term) else (term, query)
    index = 0
    while index < len(shorter) and shorter[index] == longer[index]:
        index += 1

    if len(shorter) != len(longer):
        return shorter[index:] == longer[index + 1 :]

    if shorter[index + 1 :] == longer[index + 1 :]:
        return True

    return (
        index + 1 < len(shorter)
        and shorter[index : index + 2] == longer[index : index + 2][::-1]
        and shorter[index + 2 :] == longer[index + 2 :]
    )
