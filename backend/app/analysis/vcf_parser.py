import re


VCF_VERSION = re.compile(r"##fileformat=VCFv\d+\.\d+")
VCF_COLUMNS = ["#CHROM", "POS", "ID", "REF", "ALT", "QUAL", "FILTER", "INFO"]


class VcfFormatError(ValueError):
    pass


def parse_vcf(file_path: str) -> list[dict]:
    variants = []

    with open(file_path, "r", encoding="utf-8-sig") as file:
        first_line = file.readline()
        if not first_line:
            raise VcfFormatError("The VCF file is empty. Choose a VCF with variant records.")
        if not VCF_VERSION.fullmatch(first_line.rstrip("\n")):
            raise VcfFormatError("The file must start with a VCF version header such as ##fileformat=VCFv4.5.")

        numbered_lines = enumerate(file, start=2)
        header = next((line for _, line in numbered_lines if line.strip() and not line.startswith("##")), "")
        columns = header.rstrip("\n").split("\t")
        if columns[:8] != VCF_COLUMNS:
            raise VcfFormatError("The VCF is missing its tab-separated #CHROM column header.")
        if len(columns) > 8 and (len(columns) < 10 or columns[8] != "FORMAT" or not all(columns[9:])):
            raise VcfFormatError("The VCF header must list FORMAT followed by sample names when sample data is present.")

        expected_columns = len(columns)
        for line_number, line in numbered_lines:
            if not line.strip():
                continue

            columns = line.rstrip("\n").split("\t")
            if len(columns) != expected_columns:
                raise VcfFormatError(
                    f"VCF line {line_number} has {len(columns)} columns. Expected {expected_columns} tab-separated columns."
                )
            if any(not value.strip() for value in columns):
                raise VcfFormatError(f"VCF line {line_number} has an empty field. Use a period for allowed missing values.")

            try:
                position = int(columns[1])
            except ValueError as error:
                raise VcfFormatError(f"VCF line {line_number} has an invalid position. Use a whole number.") from error
            if position < 0:
                raise VcfFormatError(f"VCF line {line_number} has a negative position. Use a whole number of zero or more.")

            variant = {
                "chromosome": columns[0],
                "position": position,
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
