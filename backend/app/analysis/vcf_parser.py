
from pathlib import Path


def parse_vcf(file_path: str) -> list[dict]:
    variants = []

    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            # Skip metadata and header lines
            if line.startswith("#"):
                continue

            columns = line.strip().split("\t")

            if len(columns) < 8:
                continue

            variant = {
                "chromosome": columns[0],
                "position": int(columns[1]),
                "id": columns[2],
                "reference": columns[3],
                "alternate": columns[4],
                "quality": columns[5],
                "filter": columns[6],
            }

            # Read genotype if available
            if len(columns) >= 10:
                format_fields = columns[8].split(":")
                sample_fields = columns[9].split(":")

                if "GT" in format_fields:
                    genotype_index = format_fields.index("GT")
                    if genotype_index < len(sample_fields):
                        variant["genotype"] = sample_fields[genotype_index]

            variants.append(variant)

    return variants
