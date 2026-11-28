"""Variant glossary entries authored for Genova."""

from typing import TypedDict


class VariantTerm(TypedDict):
    category: str
    simple: str
    mechanism: str
    example: str
    impact: str
    sources: list[tuple[str, str]]


POINT_MUTATION_SUBSTITUTION = "Point mutation (substitution)"


VARIANT_TERMS: dict[str, VariantTerm] = {
    "Germline mutation": {
        "category": "Classification by origin",
        "simple": (
            "A genetic change that occurs in a reproductive cell "
            "(egg or sperm) or its precursor cells."
        ),
        "mechanism": (
            "If present in a gamete that contributes to fertilisation, "
            "the variant can become part of the offspring's genome. "
            "It is generally present in all cells of the offspring."
        ),
        "example": (
            "A parent carries a germline variant in a gene and passes "
            "it to their child."
        ),
        "impact": (
            "Can be inherited by future generations. Whether it causes "
            "a disease depends on the gene, variant and inheritance pattern."
        ),
        "sources": [
            ("NCI – Germline mutation",
             "https://www.cancer.gov/publications/dictionaries/genetics-dictionary/def/germline-mutation")
        ]
    },

    "Somatic mutation": {
        "category": "Classification by origin",
        "simple": (
            "A genetic change that develops in a body cell after "
            "fertilisation."
        ),
        "mechanism": (
            "The change occurs during an individual's lifetime. "
            "It can be passed to daughter cells when the affected cell divides."
        ),
        "example": (
            "A skin cell acquires a DNA mutation after exposure to UV radiation."
        ),
        "impact": (
            "Can contribute to cancer or other conditions. "
            "Usually not inherited by children, although mosaicism "
            "and gonadal involvement require special consideration."
        ),
        "sources": [
            ("NCI – Somatic mutation",
             "https://www.cancer.gov/publications/dictionaries/genetics-dictionary/def/somatic-mutation")
        ]
    },

    POINT_MUTATION_SUBSTITUTION: {
        "category": "Classification by molecular change",
        "simple": (
            "A change in which one DNA nucleotide is replaced by another."
        ),
        "mechanism": (
            "One DNA base is substituted for a different base. "
            "Depending on the codon and gene context, this can produce "
            "a synonymous, missense or nonsense consequence."
        ),
        "example": "Original: GAG → Changed: GTG",
        "impact": (
            "The effect depends on whether the substitution changes "
            "the amino acid, protein production or gene regulation."
        ),
        "sources": [
            ("MedlinePlus – Possible gene variants",
             "https://medlineplus.gov/genetics/understanding/mutationsanddisorders/possiblemutations/"),
            ("NHGRI – Point mutation",
             "https://www.genome.gov/genetics-glossary/Point-Mutation")
        ]
    },

    "Silent / synonymous": {
        "category": "Point mutation consequence",
        "simple": (
            "A DNA substitution that does not change the amino acid "
            "encoded by the codon."
        ),
        "mechanism": (
            "The genetic code is redundant: multiple codons can specify "
            "the same amino acid."
        ),
        "example": "GAA → GAG (both encode glutamic acid).",
        "impact": (
            "Often has little effect on protein sequence, but can "
            "sometimes influence splicing, mRNA stability or translation."
        ),
        "sources": [
            ("MedlinePlus – Possible gene variants",
             "https://medlineplus.gov/genetics/understanding/mutationsanddisorders/possiblemutations/")
        ]
    },

    "Missense": {
        "category": "Point mutation consequence",
        "simple": (
            "A DNA substitution that changes a codon so that a different "
            "amino acid is incorporated into the protein."
        ),
        "mechanism": (
            "A nucleotide substitution changes the codon read during "
            "translation. The ribosome incorporates a different amino acid."
        ),
        "example": "GAG → GTG changes glutamic acid to valine.",
        "impact": (
            "May alter protein folding, stability, interactions or activity. "
            "A missense variant can be benign or pathogenic."
        ),
        "sources": [
            ("MedlinePlus – Possible gene variants",
             "https://medlineplus.gov/genetics/understanding/mutationsanddisorders/possiblemutations/"),
            ("NCBI GeneReviews – Glossary",
             "https://www.ncbi.nlm.nih.gov/books/NBK5191/")
        ]
    },

    "Nonsense": {
        "category": "Point mutation consequence",
        "simple": (
           "A coding-strand DNA codon changes from CAG to TAG. "
           "The corresponding mRNA codon changes from CAG to UAG, "
           "creating a premature stop codon."
        ),
        "mechanism": (
            "Translation stops earlier than expected, potentially "
            "producing a shortened protein or triggering mRNA degradation."
        ),
        "example": "A coding-strand DNA codon changes from CAG to TAG;"
                   "the corresponding mRNA codon changes from CAG to UAG.",
        "impact": (
            "May result in loss of protein function, but the effect "
            "depends on the position, transcript and biological context."
        ),
        "sources": [
            ("MedlinePlus – Possible gene variants",
             "https://medlineplus.gov/genetics/understanding/mutationsanddisorders/possiblemutations/")
        ]
    },

    "Insertion": {
        "category": "Insertions and deletions",
        "simple": "One or more nucleotides are added to a DNA sequence.",
        "mechanism": (
            "Additional DNA bases are incorporated into the sequence."
        ),
        "example":    "Original: ATGCGA\n"
    "Changed: ATGACGA (an A is inserted after the third nucleotide).",
        "impact": (
            "Depending on the number of inserted bases and their location, "
            "the change may cause a frameshift or an in-frame insertion."
        ),
        "sources": [
            ("MedlinePlus – Possible gene variants",
             "https://medlineplus.gov/genetics/understanding/mutationsanddisorders/possiblemutations/")
        ]
    },

    "Deletion": {
        "category": "Insertions and deletions",
        "simple": "One or more nucleotides are removed from a DNA sequence.",
        "mechanism": (
            "Genetic material is lost from the sequence."
        ),
        "example": "Original: ATGCGA\n"
                   "Changed: ATGGA (the C at position 4 is deleted).",
        "impact": (
            "Can cause a frameshift, an in-frame deletion or, "
            "if large enough, the loss of an entire gene or chromosome region."
        ),
        "sources": [
            ("MedlinePlus – Possible gene variants",
             "https://medlineplus.gov/genetics/understanding/mutationsanddisorders/possiblemutations/")
        ]
    },

    "Frameshift": {
        "category": "Insertions and deletions",
        "simple": (
            "An insertion or deletion in a protein-coding sequence "
            "that changes the reading frame."
        ),
        "mechanism": (
            "Codons are read in groups of three nucleotides. "
            "An insertion or deletion whose length is not divisible "
            "by three changes how downstream bases are grouped."
        ),
        "example": (
                "Original: ATG | AAA | GGC | TTT\n"
                "After deletion of one A: ATG | AAG | GCT | TT..."
        ),
        "impact": (
            "Can change many downstream amino acids and introduce "
            "a premature stop codon."
        ),
        "sources": [
            ("NCBI – Types of genetic mutations",
             "https://www.ncbi.nlm.nih.gov/books/NBK453196/")
        ]
    },

    "In-frame insertion/deletion": {
        "category": "Insertions and deletions",
        "simple": (
            "An insertion or deletion in a coding sequence involving "
            "a number of nucleotides divisible by three."
        ),
        "mechanism": (
            "The reading frame is maintained, but one or more amino acids "
            "are added or removed from the protein."
        ),
        "example":  "Original: ATG | AAA | GGC\n"
                    "After deletion of the complete AAA codon: ATG | GGC.",
        "impact": (
            "Can still substantially affect protein structure or function."
        ),
        "sources": [
            ("NCBI – Types of genetic mutations",
             "https://www.ncbi.nlm.nih.gov/books/NBK453196/")
        ]
    },

    "Chromosomal mutations": {
        "category": "Chromosomal structural changes",
        "simple": (
                "Large-scale changes affecting the structure of chromosomes "
                "or chromosome segments, such as deletions, duplications, "
                "inversions and translocations."
        ),
        "mechanism": (
            "Chromosome segments can be lost, duplicated, reversed "
            "or moved to another chromosome."
        ),
        "example": (
            "A segment of chromosome 1 is transferred to chromosome 2."
        ),
        "impact": (
           "Can alter gene dosage and may affect the amount of gene product. "
           "However, increased copy number does not always lead to a proportional "
           "increase in gene expression."
        ),
        "sources": [
            ("MedlinePlus – Chromosomal conditions",
             "https://medlineplus.gov/genetics/understanding/mutationsanddisorders/chromosomalconditions/")
        ]
    },

    "Duplication": {
        "category": "Chromosomal structural changes",
        "simple": "A chromosome segment is copied one or more times.",
        "mechanism": (
            "An additional copy of a DNA segment creates extra genetic material."
        ),
        "example": "A chromosome region changes from one copy to two.",
        "impact": (
            "Can alter gene dosage and increase the amount of a gene product."
        ),
        "sources": [
            ("MedlinePlus – Possible gene variants",
             "https://medlineplus.gov/genetics/understanding/mutationsanddisorders/possiblemutations/")
        ]
    },

    "Inversion": {
        "category": "Chromosomal structural changes",
        "simple": (
            "A chromosome segment breaks off, reverses its orientation "
            "and is reinserted."
        ),
        "mechanism": (
            "The order of genetic material within a chromosome segment is reversed."
        ),
        "example": "A segment ABCD becomes ADCB.",
        "impact": (
            "May disrupt genes or affect chromosome pairing during meiosis."
        ),
        "sources": [
            ("MedlinePlus – Chromosomal conditions",
             "https://medlineplus.gov/genetics/understanding/mutationsanddisorders/chromosomalconditions/")
        ]
    },

    "Translocation": {
        "category": "Chromosomal structural changes",
        "simple": (
            "A chromosome segment moves to a different location, "
            "often involving another chromosome."
        ),
        "mechanism": (
            "Chromosome breaks and rearrangements can exchange or move segments."
        ),
        "example": (
            "A segment of chromosome 9 becomes attached to chromosome 22."
        ),


        "impact": (
            "Can disrupt genes, create fusion genes or change gene regulation."
        ),
        "sources": [
            ("MedlinePlus – Chromosomal conditions",
             "https://medlineplus.gov/genetics/understanding/mutationsanddisorders/chromosomalconditions/")
        ]
    }

}
