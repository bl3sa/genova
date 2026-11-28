import json
from asyncio import sleep

import httpx
import pytest
from fastapi.testclient import TestClient

from backend.app.config import Settings
from backend.app.explorer import service
from backend.app.explorer.variant_terms import VARIANT_TERMS
from backend.app.main import create_app


def make_client(handler, settings=None):
    return TestClient(
        create_app(settings or Settings(), transport=httpx.MockTransport(handler))
    )


def unexpected_request(request):
    pytest.fail(f"Unexpected outbound request to {request.url.host}")


def gene_page(symbol, gene_id, tax_id="9606"):
    return {
        "reports": [
            {
                "gene": {
                    "geneId": gene_id,
                    "symbol": symbol,
                    "taxId": tax_id,
                    "description": "lactase",
                    "type": "PROTEIN_CODING",
                    "chromosomes": ["2"],
                    "summary": [
                        {
                            "source": "RefSeq",
                            "description": "Lactase helps break down lactose.",
                        }
                    ],
                }
            }
        ]
    }


def test_health_and_glossary_work_without_network_or_key():
    with make_client(unexpected_request) as client:
        assert client.get("/health").json() == {"status": "ok"}
        response = client.get("/api/explore", params={"q": " GEne   Expression "})

    assert response.status_code == 200
    result = response.json()
    assert result["title"] == "Gene expression"
    assert result["type"] == "concept"
    assert result["explanation_kind"] == "editorial"
    assert result["advanced_description"]
    assert "glossary" not in result
    assert result["sources"] == [
        {
            "name": "NHGRI",
            "title": "Gene expression",
            "url": "https://www.genome.gov/genetics-glossary/Gene-Expression",
        }
    ]


@pytest.mark.parametrize(
    ("query", "entry"),
    [("DNA", "Deoxyribonucleic-Acid-DNA"), ("Allele", "Allele"), ("Epigenetics", "Epigenetics")],
)
def test_demo_glossary_entries_work_without_network(query, entry):
    with make_client(unexpected_request) as client:
        response = client.get("/api/explore", params={"q": query})

    assert response.status_code == 200
    result = response.json()
    assert result["type"] == "concept"
    assert result["advanced_description"]
    assert result["sources"][0]["url"].endswith(f"/genetics-glossary/{entry}")


def test_variant_catalog_preserves_all_original_entries_without_network():
    with make_client(unexpected_request, Settings(ai_api_key="test")) as client:
        response = client.get("/api/explore/glossary")

    assert response.status_code == 200
    result = response.json()
    assert result["categories"] == sorted({entry["category"] for entry in VARIANT_TERMS.values()})
    assert [entry["title"] for entry in result["entries"]] == list(VARIANT_TERMS)
    for entry in result["entries"]:
        original = VARIANT_TERMS[entry["title"]]
        assert entry["description"] == original["simple"]
        assert entry["explanation_kind"] == "editorial"
        assert [(source["title"], source["url"]) for source in entry["sources"]] == original["sources"]
        for field in ("category", "mechanism", "example", "impact"):
            assert entry["glossary"][field] == original[field]


@pytest.mark.parametrize(
    ("query", "title"),
    [
        ("  MiSsEnSe    mutation ", "Missense"),
        ("frameshift mutation", "Frameshift"),
        ("point mutation", "Point mutation (substitution)"),
        ("in frame deletion", "In-frame insertion/deletion"),
    ],
)
def test_explorer_resolves_variant_terms_before_ai_or_gene_lookup(query, title):
    with make_client(unexpected_request, Settings(ai_api_key="test")) as client:
        response = client.get("/api/explore", params={"q": query})

    assert response.status_code == 200
    result = response.json()
    assert result["title"] == title
    assert result["description"] == VARIANT_TERMS[title]["simple"]
    assert result["glossary"]["example"] == VARIANT_TERMS[title]["example"]


@pytest.mark.parametrize(
    "query",
    ["  POINT   MUTATION (SUBSTITUTION) ", "single-nucleotide substitution", "substitution"],
)
def test_point_mutation_spellings_share_the_same_qualified_entry_and_scope_note(query):
    title = "Point mutation (substitution)"
    with make_client(unexpected_request, Settings(ai_api_key="test")) as client:
        result = client.get("/api/explore", params={"q": query})
        glossary = client.get(
            "/api/explore/glossary",
            params={"q": query, "category": "Classification by molecular change"},
        )

    assert result.status_code == glossary.status_code == 200
    canonical = result.json()
    assert canonical["title"] == title
    assert glossary.json()["entries"] == [canonical]
    assert "suggestion" not in canonical
    assert any(source["url"].endswith("/Point-Mutation") for source in canonical["sources"])
    note = canonical["glossary"]["verification_notes"][0]
    assert "single-nucleotide substitutions" in note
    assert "insertion" in note and "deletion" in note


def test_variant_browse_filters_by_category_and_partial_definition():
    with make_client(unexpected_request) as client:
        response = client.get(
            "/api/explore/glossary",
            params={"q": "  READING FRAME ", "category": " insertions   and deletions "},
        )
        empty = client.get(
            "/api/explore/glossary", params={"q": "missense", "category": "Insertions and deletions"}
        )

    assert response.status_code == 200
    assert [entry["title"] for entry in response.json()["entries"]] == ["Frameshift"]
    assert empty.status_code == 200
    assert empty.json()["entries"] == []
    assert empty.json()["categories"] == response.json()["categories"]


def test_variant_browse_ranks_exact_and_prefix_matches_above_partial_definitions():
    with make_client(unexpected_request) as client:
        exact = client.get("/api/explore/glossary", params={"q": "insertion"}).json()
        prefix = client.get("/api/explore/glossary", params={"q": "IN"}).json()

    assert [entry["title"] for entry in exact["entries"]][:2] == ["Insertion", "In-frame insertion/deletion"]
    assert [entry["title"] for entry in prefix["entries"]][:3] == ["Insertion", "In-frame insertion/deletion", "Inversion"]
    assert "suggestion" not in exact
    assert "suggestion" not in prefix


def test_variant_browse_filters_typo_corrections_by_category():
    with make_client(unexpected_request) as client:
        params = {"q": "Framsehift", "category": "Insertions and deletions"}
        corrected = client.get("/api/explore/glossary", params=params).json()
        params["category"] = "Chromosomal structural changes"
        empty = client.get("/api/explore/glossary", params=params).json()

    assert [entry["title"] for entry in corrected["entries"]] == ["Frameshift"]
    assert corrected["suggestion"] == "Frameshift"
    assert empty["entries"] == []
    assert "suggestion" not in empty


@pytest.mark.parametrize("query", ["frme", "xylophone", "rs12345"])
def test_variant_browse_avoids_unrelated_spelling_matches(query):
    with make_client(unexpected_request) as client:
        response = client.get("/api/explore/glossary", params={"q": query}).json()

    assert response["entries"] == []
    assert "suggestion" not in response


@pytest.mark.parametrize(
    ("query", "title", "suggestion"),
    [
        ("MuTaToN", "Mutation", "mutation"),
        ("mutattion", "Mutation", "mutation"),
        ("mutetion", "Mutation", "mutation"),
        ("mutatoin", "Mutation", "mutation"),
        ("varient", "Genetic variant", "variant"),
        ("heterozigous", "Heterozygous", "heterozygous"),
        ("genom", "Genome", "genome"),
        ("framsehift", "Frameshift", "Frameshift"),
    ],
)
def test_explorer_suggests_existing_terms_after_exact_gene_lookup(query, title, suggestion):
    def no_gene_match(request):
        assert request.url.host == "api.ncbi.nlm.nih.gov"
        return httpx.Response(200, json={"totalCount": 0})

    with make_client(no_gene_match, Settings(ai_api_key="test")) as client:
        response = client.get("/api/explore", params={"q": query})

    assert response.status_code == 200
    result = response.json()
    assert result["query"] == query
    assert result["title"] == title
    assert result["suggestion"] == suggestion
    assert result["explanation_kind"] == "editorial"
    assert result["sources"]


@pytest.mark.parametrize(
    ("query", "title", "suggestion"),
    [
        ("mutaton", "Mutation", "mutation"),
        ("varient", "Genetic variant", "variant"),
        ("heterozigous", "Heterozygous", "heterozygous"),
        ("genom", "Genome", "genome"),
    ],
)
def test_glossary_search_returns_indexed_concepts_and_accepts_the_suggestion(query, title, suggestion):
    with make_client(unexpected_request, Settings(ai_api_key="test")) as client:
        response = client.get("/api/explore/glossary", params={"q": query})
        chosen = client.get("/api/explore/glossary", params={"q": suggestion})
        filtered = client.get(
            "/api/explore/glossary", params={"q": query, "category": "Insertions and deletions"}
        )

    assert response.status_code == chosen.status_code == filtered.status_code == 200
    result = response.json()
    correction = result["entries"][0]
    assert (correction["query"], correction["title"]) == (query, title)
    assert "glossary" not in correction
    assert correction["sources"][0]["name"] == "NHGRI"
    assert result["suggestion"] == suggestion
    chosen_result = chosen.json()
    assert chosen_result["entries"][0]["title"] == title
    assert chosen_result["entries"][0]["description"] == correction["description"]
    assert "suggestion" not in chosen_result
    assert filtered.json()["entries"] == []
    assert "suggestion" not in filtered.json()


def test_known_term_correction_does_not_wait_for_a_slow_gene_provider(monkeypatch):
    monkeypatch.setattr(service, "LOCAL_TERM_GENE_PROBE_SECONDS", 0.01)
    request_finished = False

    async def slow_provider(request):
        nonlocal request_finished
        assert request.url.path.endswith("/gene/symbol/MUTATON/taxon/9606/dataset_report")
        try:
            await sleep(5)
        finally:
            request_finished = True
        pytest.fail("Slow network lookup should be cancelled for this indexed typo")

    with make_client(slow_provider) as client:
        response = client.get("/api/explore", params={"q": "mutaton"})

    assert request_finished
    assert response.status_code == 200
    assert response.json()["suggestion"] == "mutation"


def test_explicit_gene_symbol_keeps_the_normal_lookup_budget(monkeypatch):
    monkeypatch.setattr(service, "LOCAL_TERM_GENE_PROBE_SECONDS", 0)

    async def exact_gene(request):
        assert request.url.path.endswith("/gene/symbol/GENOM/taxon/9606/dataset_report")
        await sleep(0)
        return httpx.Response(200, json=gene_page("GENOM", "123"))

    with make_client(exact_gene) as client:
        response = client.get("/api/explore", params={"q": "GENOM"})

    assert response.status_code == 200
    result = response.json()
    assert (result["title"], result["type"]) == ("GENOM", "gene")
    assert "suggestion" not in result


def test_explorer_can_find_a_unique_prefix_and_correct_a_typo_offline():
    def source_unavailable(request):
        assert request.url.host == "api.ncbi.nlm.nih.gov"
        return httpx.Response(503)

    with make_client(source_unavailable) as client:
        prefix = client.get("/api/explore", params={"q": "muta"})
        typo = client.get("/api/explore", params={"q": "mutaton"})
        exact = client.get("/api/explore", params={"q": "mutation"})

    assert prefix.status_code == typo.status_code == exact.status_code == 200
    assert prefix.json()["title"] == typo.json()["title"] == exact.json()["title"] == "Mutation"
    assert "suggestion" not in prefix.json()
    assert "suggestion" not in exact.json()
    assert typo.json()["suggestion"] == "mutation"


def test_exact_gene_lookup_wins_over_a_term_correction():
    def matching_gene(request):
        assert request.url.path.endswith("/gene/symbol/GENOM/taxon/9606/dataset_report")
        return httpx.Response(200, json=gene_page("GENOM", "123"))

    with make_client(matching_gene) as client:
        response = client.get("/api/explore", params={"q": "genom"})

    assert response.status_code == 200
    result = response.json()
    assert result["type"] == "gene"
    assert result["title"] == "GENOM"
    assert "suggestion" not in result


@pytest.mark.parametrize("query", ["DAN", "BRCA3", "rs12345", "xylophone", "geno"])
def test_explorer_does_not_guess_for_short_unrelated_or_ambiguous_terms_or_identifiers(query):
    def no_gene_match(request):
        assert request.url.host == "api.ncbi.nlm.nih.gov"
        return httpx.Response(200, json={"totalCount": 0})

    with make_client(no_gene_match) as client:
        response = client.get("/api/explore", params={"q": query})

    assert response.status_code == 404
    assert "suggestion" not in response.json()


@pytest.mark.parametrize("title", ["Inversion", "Translocation", "Chromosomal mutations"])
def test_variant_reference_flags_preserve_the_original_citation(title):
    with make_client(unexpected_request) as client:
        response = client.get("/api/explore", params={"q": title.lower()})

    assert response.status_code == 200
    result = response.json()
    assert result["sources"][0]["url"] == VARIANT_TERMS[title]["sources"][0][1]
    assert result["sources"][0]["url"].endswith("/chromosomalconditions/")
    note = result["glossary"]["verification_notes"][0]
    assert "chromosome number" in note
    assert "structural chromosome changes" in note
    companion = result["glossary"]["verification_sources"][0]
    assert companion["url"].endswith("/structuralchanges/")
    assert companion["url"] not in [source["url"] for source in result["sources"]]


@pytest.mark.parametrize("params", [{"category": "unknown"}, {"q": "a" * 101}])
def test_variant_browse_validates_filters(params):
    with make_client(unexpected_request) as client:
        response = client.get("/api/explore/glossary", params=params)

    assert response.status_code == 422
    assert isinstance(response.json()["detail"], str)


@pytest.mark.parametrize("query", [None, " ", "A" * 101])
def test_search_requires_a_short_nonempty_query(query):
    with make_client(unexpected_request) as client:
        params = {} if query is None else {"q": query}
        response = client.get("/api/explore", params=params)

    assert response.status_code == 422
    assert isinstance(response.json()["detail"], str)


def test_human_gene_lookup_precedes_ai_and_sources_come_from_ncbi():
    hosts = []

    def mock_provider(request):
        hosts.append(request.url.host)
        if request.url.host == "api.ncbi.nlm.nih.gov":
            assert request.url.path.endswith("/gene/symbol/LCT/taxon/9606/dataset_report")
            assert request.headers["api-key"] == "ncbi-test"
            assert "authorization" not in request.headers
            return httpx.Response(200, json=gene_page("LCT", "3938"))

        assert request.url.path == "/v1/chat/completions"
        assert request.headers["authorization"] == "Bearer ai-test"
        assert "api-key" not in request.headers
        payload = json.loads(request.content)
        assert "Lactase helps break down lactose." in payload["messages"][1]["content"]
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {
                                    "description": "LCT gives cells instructions for making lactase.",
                                    "advanced_description": "Lactase helps break down lactose.",
                                }
                            )
                        }
                    }
                ]
            },
        )

    settings = Settings(ai_api_key="ai-test", ncbi_api_key="ncbi-test")
    with make_client(mock_provider, settings) as client:
        response = client.get("/api/explore", params={"q": "lct"})

    assert hosts == ["api.ncbi.nlm.nih.gov", "api.openai.com"]
    assert response.status_code == 200
    result = response.json()
    assert result["type"] == "gene"
    assert result["explanation_kind"] == "ai"
    assert result["sources"][0]["url"] == "https://www.ncbi.nlm.nih.gov/gene/3938"


@pytest.mark.parametrize(
    "gene_result",
    [
        {"totalCount": 0},
        gene_page("LCT", "3938", tax_id="10090"),
        gene_page("DIFFERENT", "3938"),
    ],
)
def test_missing_or_inexact_gene_match_skips_ai(gene_result):
    def mock_provider(request):
        assert request.url.host == "api.ncbi.nlm.nih.gov"
        return httpx.Response(200, json=gene_result)

    with make_client(mock_provider, Settings(ai_api_key="test")) as client:
        response = client.get("/api/explore", params={"q": "LCT"})

    assert response.status_code == 404


def test_source_error_uses_saved_gene_or_reports_unavailable():
    def mock_provider(request):
        return httpx.Response(503)

    with make_client(mock_provider) as client:
        saved = client.get("/api/explore", params={"q": "BRCA1"})
        unavailable = client.get("/api/explore", params={"q": "LCT"})

    assert saved.status_code == 200
    assert saved.json()["explanation_kind"] == "editorial"
    assert "saved" in saved.json()["notice"]
    assert unavailable.status_code == 503


@pytest.mark.parametrize(
    ("summaries", "expected"),
    [
        ([], None),
        (
            [{"description": "Lactase helps break down lactose."}],
            "From NCBI Gene: Lactase helps break down lactose.",
        ),
    ],
)
def test_live_source_result_accepts_openapi_field_names(summaries, expected):
    def mock_provider(request):
        return httpx.Response(
            200,
            json={
                "reports": [
                    {"query": ["LCT"], "warnings": []},
                    {
                        "gene": {
                            "gene_id": "3938",
                            "symbol": "LCT",
                            "tax_id": "9606",
                            "description": "lactase",
                            "summary": summaries,
                        },
                    },
                ],
            },
        )

    with make_client(mock_provider) as client:
        response = client.get("/api/explore", params={"q": "LCT"})

    assert response.status_code == 200
    assert response.json()["explanation_kind"] == "source"
    assert response.json()["advanced_description"] == expected


@pytest.mark.parametrize(
    "payload",
    [
        {"description": "Invented reference", "sources": ["https://example.com"]},
        {"description": "Read https://example.com for evidence."},
        {"description": "   "},
    ],
)
def test_invalid_ai_output_keeps_source_based_explanation(payload):
    def mock_provider(request):
        assert request.url.host == "api.openai.com"
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": json.dumps(payload)}}]},
        )

    with make_client(mock_provider, Settings(ai_api_key="test")) as client:
        response = client.get("/api/explore", params={"q": "allele"})

    assert response.status_code == 200
    result = response.json()
    assert result["explanation_kind"] == "editorial"
    assert "unavailable" in result["notice"]
    assert result["sources"][0]["url"] == "https://www.genome.gov/genetics-glossary/Allele"
