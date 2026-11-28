from .models import Evidence, Explanation, Source


def concept(
    title: str,
    slug: str,
    description: str,
    advanced: str,
    *,
    source_title: str | None = None,
) -> Evidence:
    return Evidence(
        title=title,
        type="concept",
        source=Source(
            name="NHGRI",
            title=source_title or title,
            url=f"https://www.genome.gov/genetics-glossary/{slug}",
        ),
        kind="editorial",
        explanation=Explanation(description=description, advanced_description=advanced),
    )


def ncbi_source(symbol: str, gene_id: str) -> Source:
    return Source(
        name="NCBI Gene",
        title=f"{symbol} (human) · Gene ID {gene_id}",
        url=f"https://www.ncbi.nlm.nih.gov/gene/{gene_id}",
    )


def gene(symbol: str, gene_id: str, description: str, advanced: str) -> Evidence:
    return Evidence(
        title=symbol,
        type="gene",
        source=ncbi_source(symbol, gene_id),
        kind="editorial",
        explanation=Explanation(description=description, advanced_description=advanced),
        notice="Showing Genova’s saved explanation from the NCBI Gene record.",
    )


CONCEPTS = {
    "dna": concept(
        "DNA",
        "Deoxyribonucleic-Acid-DNA",
        "DNA is the molecule that stores inherited information. Its sequence gives cells instructions they can use to make proteins and some kinds of RNA.",
        "DNA is short for deoxyribonucleic acid. Its two strands form a double helix. Four chemical bases make up the sequence, with A pairing with T and C pairing with G across the strands.",
        source_title="Deoxyribonucleic Acid (DNA)",
    ),
    "rna": concept(
        "RNA",
        "Ribonucleic-Acid-RNA",
        "RNA helps cells use the information stored in DNA. One kind, messenger RNA, carries a copy of the instructions for making a protein.",
        "RNA is generally single-stranded. It contains ribose and uses uracil where DNA uses thymine. Different kinds of RNA help make proteins or regulate gene activity.",
        source_title="Ribonucleic Acid (RNA)",
    ),
    "gene": concept(
        "Gene",
        "Gene",
        "A gene is a stretch of DNA with instructions for making a product a cell can use, such as a protein or a functional RNA.",
        "In a protein-coding gene, cells first copy the DNA into RNA. They then use information in the mature messenger RNA to build a protein.",
    ),
    "allele": concept(
        "Allele",
        "Allele",
        "An allele is one version of the DNA at a particular place in the genome. Two people can have different versions at the same place.",
        "At many locations on the paired non-sex chromosomes, you inherit one allele from each biological parent. The two copies can have identical or different sequences.",
    ),
    "chromosome": concept(
        "Chromosome",
        "Chromosome",
        "A chromosome is a long DNA molecule packaged with proteins. It helps fit and organize DNA inside a cell.",
        "Most human body cells have 46 chromosomes in their nucleus, arranged in 23 pairs. The DNA in each chromosome includes many genes and other sequences.",
    ),
    "genome": concept(
        "Genome",
        "Genome",
        "A genome is the full set of an organism’s genetic information. It includes genes and the DNA between and around them.",
        "In humans, most DNA is packaged into chromosomes in the nucleus. Mitochondria, the structures that help supply energy to cells, also have a small genome of their own.",
    ),
    "genotype": concept(
        "Genotype",
        "Genotype",
        "A genotype describes which versions of DNA someone has at a particular location in the genome.",
        "For a site where either C or T can appear, a person with one copy of each would have the genotype CT at that site. Genotype can help explain some observable traits.",
    ),
    "heterozygous": concept(
        "Heterozygous",
        "heterozygous",
        "Being heterozygous means having two different versions of the DNA at a particular location.",
        "Those versions are called alleles. For example, a person with one A allele and one G allele at the same site is heterozygous at that site.",
    ),
    "phenotype": concept(
        "Phenotype",
        "Phenotype",
        "A phenotype is an observable or measurable trait, such as height or blood type. Genes can influence traits, and the environment can play a role too.",
        "A phenotype can describe a visible characteristic or something measured in a lab. Genetic makeup and environmental factors can both contribute to what is observed.",
    ),
    "genetic variant": concept(
        "Genetic variant",
        "Genomic-Variation",
        "A genetic variant is a difference in DNA sequence. Many such differences have little or no effect on how the body works.",
        "Variants can be compared across people, populations, or against a reference genome. Some differences affect biological function, while others have no known effect.",
        source_title="Genomic Variation",
    ),
    "mutation": concept(
        "Mutation",
        "Mutation",
        "A mutation is a change in a DNA sequence. For example, a cell might copy a DNA letter incorrectly when it divides.",
        "A change in an egg or sperm cell can pass to the next generation. A change limited to other cells generally affects only the person in whom it arose.",
    ),
    "snp": concept(
        "Single nucleotide polymorphism (SNP)",
        "Single-Nucleotide-Polymorphisms-SNPs",
        "A SNP is a difference at one letter of DNA. For example, some people may have an A where other people have a G.",
        "Researchers can study whether SNPs are more common in people with a particular trait. This can point to parts of the genome worth investigating.",
        source_title="Single Nucleotide Polymorphisms (SNPs)",
    ),
    "gene expression": concept(
        "Gene expression",
        "Gene-Expression",
        "Gene expression is how a cell uses the information in a gene to make RNA or a protein. Different cells can use different genes.",
        "Expression starts with transcription of a DNA sequence into RNA. For protein-coding genes, a messenger RNA is then translated into protein.",
    ),
    "epigenetics": concept(
        "Epigenetics",
        "Epigenetics",
        "Epigenetics studies how cells change the way they use genes while keeping the DNA letters the same. Chemical tags on DNA or the proteins around it can help control how active a gene is.",
        "The pattern of these chemical changes across the genome is called the epigenome. Some of those changes can carry over to new cells when a cell divides.",
    ),
}

ALIASES = {
    "alleles": "allele",
    "chromosomes": "chromosome",
    "deoxyribonucleic acid": "dna",
    "epigenomics": "epigenetics",
    "genes": "gene",
    "genetic variants": "genetic variant",
    "genetic variation": "genetic variant",
    "genomic variant": "genetic variant",
    "genomic variation": "genetic variant",
    "mutations": "mutation",
    "ribonucleic acid": "rna",
    "single nucleotide polymorphism": "snp",
    "single nucleotide polymorphisms": "snp",
    "snps": "snp",
    "variant": "genetic variant",
    "variants": "genetic variant",
}


# These editorial summaries provide an offline fallback for common example searches.
SAVED_GENES = {
    "BRCA1": gene(
        "BRCA1",
        "672",
        "BRCA1 is a human gene that helps cells repair damaged DNA. It gives cells instructions to make a protein that works with other proteins to keep DNA stable.",
        "The BRCA1 protein participates in repairing breaks in both strands of DNA and in recombination. NCBI describes it as a tumor suppressor because its normal activity helps protect against changes that can lead to uncontrolled cell growth.",
    ),
    "TP53": gene(
        "TP53",
        "7157",
        "TP53 is the gene for p53, a protein that helps cells respond to stress or damaged DNA. One of its jobs is to tell a cell when to pause dividing.",
        "p53 is a transcription factor, which means it can bind DNA and change the activity of other genes. Those changes can stop cell division or trigger programmed cell death.",
    ),
    "HBB": gene(
        "HBB",
        "3043",
        "HBB provides instructions for making one of the parts of hemoglobin, the protein in red blood cells that carries oxygen.",
        "HBB encodes beta-globin. In the main form of adult hemoglobin, two beta-globin chains join two alpha-globin chains to form the complete protein.",
    ),
    "APOE": gene(
        "APOE",
        "348",
        "APOE makes a protein called apolipoprotein E. It helps cells take up particles that carry fats in the blood.",
        "Apolipoprotein E sits on the surface of certain lipoprotein particles, including chylomicron remnants. It binds receptors on liver and other cells, helping those cells take up the particles.",
    ),
    "CFTR": gene(
        "CFTR",
        "1080",
        "CFTR makes a protein that helps control the movement of salt and water across the surfaces of tissues. The protein forms a channel that lets chloride pass through a cell membrane.",
        "CFTR belongs to the ATP-binding cassette protein family. ATP binding and hydrolysis are part of the cycle that controls opening and closing of its chloride channel.",
    ),
}
