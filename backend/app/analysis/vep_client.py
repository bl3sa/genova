import json
import ssl
from urllib.request import Request, urlopen

import certifi


VEP_URL = "https://rest.ensembl.org/vep/homo_sapiens/region"


class UnexpectedVepResponse(ValueError):
    pass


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

    with urlopen(request, timeout=30, context=ssl_context) as response:
        try:
            result = json.loads(response.read())
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise UnexpectedVepResponse from error

    if not isinstance(result, list) or not all(isinstance(annotation, dict) for annotation in result):
        raise UnexpectedVepResponse
    return result
