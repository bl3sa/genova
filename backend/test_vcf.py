import json
from io import BytesIO
from urllib.error import URLError

import pytest
from fastapi.testclient import TestClient

from backend.app.analysis import vep_client
from backend.app.analysis.vcf_parser import parse_vcf
from backend.app.config import Settings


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
