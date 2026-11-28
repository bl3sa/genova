
from app.analysis.vcf_parser import parse_vcf

variants = parse_vcf("test_data/example.vcf")

print("Number of variants:", len(variants))

for variant in variants:
    print(variant)
