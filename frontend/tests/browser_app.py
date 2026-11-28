"""FastAPI app for browser tests, with a deterministic Ensembl transport."""

import json
from io import BytesIO
from urllib.error import URLError

from backend.app.analysis import vep_client
from backend.app.config import Settings
from backend.app.main import create_app


def open_test_vep(request, **kwargs):
    assert request.full_url == vep_client.VEP_URL
    assert request.get_method() == "POST"
    rows = json.loads(request.data)["variants"]
    assert len(rows) == 1
    row = rows[0]
    chromosome, position, identifier, reference, alternate, *_ = row.split()
    assert (chromosome, position, reference, alternate) == ("21", "26960070", "G", "A")

    if identifier == "synthetic-vep-outage":
        raise URLError("Simulated Ensembl connection failure")
    if identifier == "synthetic-unexpected-vep-response":
        return BytesIO(b'{"unexpected": true}')
    if identifier == "synthetic-vep-no-annotations":
        return BytesIO(b"[]")

    assert identifier == "rs116645811"
    annotations = [
        {
            "input": row,
            "id": identifier,
            "assembly_name": "GRCh38",
            "seq_region_name": chromosome,
            "start": int(position),
            "end": int(position),
            "allele_string": "G/A",
            "most_severe_consequence": "missense_variant",
            "transcript_consequences": [
                {
                    "gene_id": "ENSG00000000001",
                    "gene_symbol": "TESTGENE",
                    "transcript_id": "ENST00000000001",
                    "consequence_terms": ["missense_variant", "NMD_transcript_variant"],
                }
            ],
        }
    ]
    return BytesIO(json.dumps(annotations).encode("utf-8"))


vep_client.urlopen = open_test_vep
app = create_app(Settings())
