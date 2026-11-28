import json
from io import BytesIO
from urllib.error import HTTPError, URLError

import pytest
from fastapi.testclient import TestClient

from backend.app.analysis import vep_client
from backend.app.analysis.vcf_parser import parse_vcf
from backend.app.config import Settings


VCF_HEADER = b"##fileformat=VCFv4.3\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\n"


@pytest.fixture
def synthetic_vcf(tmp_path):
    path = tmp_path / "synthetic.vcf"
    path.write_text(
        '##fileformat=VCFv4.3\n'
        '##FORMAT=<ID=GT,Number=1,Type=String,Description="Genotype">\n'
        '##FORMAT=<ID=DP,Number=1,Type=Integer,Description="Read depth">\n'
        '#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSYNTHETIC\n'
        '1\t101\tsynthetic1\tA\tG\t60\tPASS\t.\tGT:DP\t0/1:24\n'
        '2\t202\t.\tC\tT\t.\t.\t.\tDP\t12\n',
        encoding="utf-8",
    )
    return path


@pytest.fixture
def api_client():
    from backend.app.main import create_app

    with TestClient(create_app(Settings())) as client:
        yield client


def test_parse_synthetic_vcf(synthetic_vcf):
    assert parse_vcf(str(synthetic_vcf)) == [
        {
            "chromosome": "1",
            "position": 101,
            "id": "synthetic1",
            "reference": "A",
            "alternate": "G",
            "quality": "60",
            "filter": "PASS",
            "genotype": "0/1",
        },
        {
            "chromosome": "2",
            "position": 202,
            "id": ".",
            "reference": "C",
            "alternate": "T",
            "quality": ".",
            "filter": ".",
        },
    ]


def test_upload_vcf_returns_variants_and_vep_annotations(synthetic_vcf, api_client, monkeypatch):
    expected_annotations = [
        {"id": "synthetic1", "most_severe_consequence": "intergenic_variant"},
        {"id": "2_202_C/T", "most_severe_consequence": "intergenic_variant"},
    ]

    def open_vep(request, **kwargs):
        assert request.full_url == "https://rest.ensembl.org/vep/homo_sapiens/region"
        assert request.get_method() == "POST"
        assert request.get_header("Content-type") == "application/json"
        assert request.get_header("Accept") == "application/json"
        assert json.loads(request.data) == {"variants": ["1 101 synthetic1 A G . . .", "2 202 . C T . . ."]}
        return BytesIO(json.dumps(expected_annotations).encode("utf-8"))

    monkeypatch.setattr(vep_client, "urlopen", open_vep)

    with synthetic_vcf.open("rb") as upload:
        response = api_client.post("/api/upload-vcf", files={"file": (synthetic_vcf.name, upload, "text/plain")})

    assert response.status_code == 200
    result = response.json()
    assert result["filename"] == synthetic_vcf.name
    assert result["number_of_variants"] == len(result["variants"]) == 2
    assert result["variants"][0]["genotype"] == "0/1"
    assert "genotype" not in result["variants"][1]
    assert result["annotations"] == expected_annotations


def test_upload_vcf_reports_vep_connection_failure(synthetic_vcf, api_client, monkeypatch):
    def unavailable(*args, **kwargs):
        raise URLError("synthetic outage")

    monkeypatch.setattr(vep_client, "urlopen", unavailable)

    with synthetic_vcf.open("rb") as upload:
        response = api_client.post("/api/upload-vcf", files={"file": (synthetic_vcf.name, upload, "text/plain")})

    assert response.status_code == 502
    assert "Could not connect to Ensembl VEP" in response.json()["detail"]


def test_upload_vcf_with_no_records_skips_ensembl(api_client, monkeypatch):
    def unexpected_request(*args, **kwargs):
        pytest.fail("An empty VCF should not be sent to Ensembl")

    monkeypatch.setattr(vep_client, "urlopen", unexpected_request)
    response = api_client.post("/api/upload-vcf", files={"file": ("empty.vcf", VCF_HEADER, "text/plain")})

    assert response.status_code == 400
    assert response.json()["detail"] == "No variant records were found in this VCF file."


@pytest.mark.parametrize(
    ("content", "detail"),
    [
        (b"", "The VCF file is empty"),
        (b"21\t101\t.\tA\tG\t.\t.\t.\n", "must start with a VCF version header"),
        (b"##fileformat=VCFv4.3\n", "missing its tab-separated #CHROM column header"),
        (VCF_HEADER + b"21\tnot-a-position\t.\tA\tG\t.\t.\t.\n", "VCF line 3 has an invalid position"),
        (
            VCF_HEADER + b"21\t101\t.\tA\tG\t.\t.\t.\n21\t102\t.\tC\tT\n",
            "VCF line 4 has 5 columns. Expected 8 tab-separated columns.",
        ),
        (VCF_HEADER + b"21\t101\t.\t\tG\t.\t.\t.\n", "VCF line 3 has an empty field"),
        (b"\xff\xff", "could not be read as UTF-8 text"),
    ],
)
def test_upload_vcf_rejects_invalid_content_before_annotation(api_client, monkeypatch, content, detail):
    def unexpected_request(*args, **kwargs):
        pytest.fail("An invalid VCF should not be sent to Ensembl")

    monkeypatch.setattr(vep_client, "urlopen", unexpected_request)
    response = api_client.post("/api/upload-vcf", files={"file": ("invalid.vcf", content, "text/plain")})

    assert response.status_code == 400
    assert detail in response.json()["detail"]


def test_upload_vcf_preserves_processed_records_when_ensembl_has_no_annotations(synthetic_vcf, api_client, monkeypatch):
    monkeypatch.setattr(vep_client, "urlopen", lambda *args, **kwargs: BytesIO(b"[]"))

    response = api_client.post(
        "/api/upload-vcf", files={"file": (synthetic_vcf.name, synthetic_vcf.read_bytes(), "text/plain")}
    )

    assert response.status_code == 200
    assert response.json()["number_of_variants"] == 2
    assert response.json()["annotations"] == []


@pytest.mark.parametrize("body", [b"not JSON", b'{"unexpected": true}', b"[1]"])
def test_upload_vcf_reports_unexpected_ensembl_response(synthetic_vcf, api_client, monkeypatch, body):
    monkeypatch.setattr(vep_client, "urlopen", lambda *args, **kwargs: BytesIO(body))

    response = api_client.post(
        "/api/upload-vcf", files={"file": (synthetic_vcf.name, synthetic_vcf.read_bytes(), "text/plain")}
    )

    assert response.status_code == 502
    assert response.json()["detail"] == "Ensembl VEP returned an unexpected annotation response. Try again."


def test_upload_vcf_does_not_echo_ensembl_error_body(synthetic_vcf, api_client, monkeypatch):
    def upstream_error(request, **kwargs):
        raise HTTPError(request.full_url, 400, "Bad Request", None, BytesIO(b"synthetic echoed variant data"))

    monkeypatch.setattr(vep_client, "urlopen", upstream_error)

    response = api_client.post(
        "/api/upload-vcf", files={"file": (synthetic_vcf.name, synthetic_vcf.read_bytes(), "text/plain")}
    )

    assert response.status_code == 502
    assert "could not annotate" in response.json()["detail"]
    assert "synthetic echoed variant data" not in response.text
