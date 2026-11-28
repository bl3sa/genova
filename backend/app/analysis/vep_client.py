import ssl
import certifi
import json
from urllib.request import Request, urlopen


VEP_URL = "https://rest.ensembl.org/vep/homo_sapiens/region"


def annotate_variants(variants: list[dict]) -> list[dict]:
    vep_variants = []

    for variant in variants:
        chromosome = variant["chromosome"]
        position = variant["position"]
        variant_id = variant["id"]
        reference = variant["reference"]
        alternate = variant["alternate"]

        vep_variants.append(
            f"{chromosome} {position} {variant_id} "
            f"{reference} {alternate} . . ."
        )

    payload = json.dumps({"variants": vep_variants}).encode("utf-8")

    request = Request(
        VEP_URL,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )

    ssl_context = ssl.create_default_context(cafile=certifi.where())

    with urlopen(
        request,
        timeout=30,
        context=ssl_context
        ) as response:

        result = json.loads(response.read().decode("utf-8"))

    return result
