type JsonObject = Record<string, unknown>;

export type AnalysisAnnotation = {
  id: string | null;
  input: string | null;
  chromosome: string | null;
  start: number | null;
  end: number | null;
  alleles: string | null;
  mainConsequence: string | null;
  terms: string[];
  genes: { id: string | null; symbol: string | null }[];
};

export type AnalysisVariant = {
  id: string | null;
  chromosome: string;
  position: number;
  reference: string;
  alternate: string;
  annotations: AnalysisAnnotation[];
};

export type AnalysisResult = {
  filename: string;
  variantCount: number;
  variants: AnalysisVariant[];
  unmatchedAnnotations: AnalysisAnnotation[];
};

function isObject(value: unknown): value is JsonObject {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}

function readString(value: unknown) {
  return typeof value === "string" && value.trim() ? value.trim() : null;
}

function readIdentifier(value: unknown) {
  const id = readString(value);
  return id === "." ? null : id;
}

function readPosition(value: unknown) {
  return typeof value === "number" && Number.isSafeInteger(value) && value >= 0 ? value : null;
}

function readRecords(value: unknown) {
  return Array.isArray(value) ? (value as unknown[]).filter(isObject) : [];
}

function readVariant(value: unknown): AnalysisVariant | null {
  if (!isObject(value)) return null;

  const chromosome = readIdentifier(value.chromosome);
  const position = readPosition(value.position);
  const reference = readString(value.reference);
  const alternate = readString(value.alternate);

  if (!chromosome || position === null || !reference || !alternate) return null;

  return { id: readIdentifier(value.id), chromosome, position, reference, alternate, annotations: [] };
}

const consequenceGroups = [
  "regulatory_feature_consequences",
  "motif_feature_consequences",
  "intergenic_consequences",
] as const;

function readAnnotation(value: unknown): AnalysisAnnotation | null {
  if (!isObject(value)) return null;

  const transcripts = readRecords(value.transcript_consequences);
  const consequences = [...transcripts, ...consequenceGroups.flatMap((name) => readRecords(value[name]))];
  const terms = new Set<string>();
  const primary = readIdentifier(value.most_severe_consequence);
  if (primary) terms.add(primary);
  for (const consequence of consequences) {
    if (!Array.isArray(consequence.consequence_terms)) continue;
    for (const raw of consequence.consequence_terms as unknown[]) {
      const term = readIdentifier(raw);
      if (term) terms.add(term);
    }
  }

  const genes = new Map<string, AnalysisAnnotation["genes"][number]>();
  for (const transcript of transcripts) {
    const id = readIdentifier(transcript.gene_id);
    const symbol = readIdentifier(transcript.gene_symbol);
    const key = id ?? symbol;
    if (key && (!genes.has(key) || symbol)) genes.set(key, { id, symbol });
  }

  const id = readIdentifier(value.id);
  const input = readString(value.input);
  const chromosome = readIdentifier(value.seq_region_name);
  const start = readPosition(value.start);
  const end = readPosition(value.end);

  if (!id && !input && !(chromosome && start !== null) && !terms.size && !genes.size) return null;

  return {
    id, input, chromosome, start, end, alleles: readIdentifier(value.allele_string),
    mainConsequence: primary,
    terms: [...terms], genes: [...genes.values()],
  };
}

export function parseAnalysisResult(value: unknown): AnalysisResult | null {
  if (!isObject(value)) return null;
  const filename = readString(value.filename);
  if (!filename || !Array.isArray(value.variants) || !Array.isArray(value.annotations) ||
      value.number_of_variants !== value.variants.length) return null;

  const variants: AnalysisVariant[] = [];
  const byInput = new Map<string, AnalysisVariant[]>();
  const byId = new Map<string, AnalysisVariant | null>();
  for (const raw of value.variants as unknown[]) {
    const variant = readVariant(raw);
    if (!variant) return null;
    variants.push(variant);
    const input = [variant.chromosome, variant.position, variant.id ?? ".", variant.reference, variant.alternate].join(" ");
    const matching = byInput.get(input);
    if (matching) matching.push(variant);
    else byInput.set(input, [variant]);
    if (variant.id) byId.set(variant.id, byId.has(variant.id) ? null : variant);
  }

  const unmatchedAnnotations: AnalysisAnnotation[] = [];
  for (const raw of value.annotations as unknown[]) {
    const annotation = readAnnotation(raw);
    if (!annotation) return null;

    // VEP can shift indel coordinates. Its echoed VCF line identifies the submitted record.
    const echoedInput = annotation.input?.split(/\s+/, 5).join(" ");
    const matchingById = !echoedInput && annotation.id ? byId.get(annotation.id) : null;
    const matches = echoedInput ? byInput.get(echoedInput) : matchingById ? [matchingById] : null;
    if (matches) matches.forEach((variant) => variant.annotations.push(annotation));
    else unmatchedAnnotations.push(annotation);
  }

  return { filename, variantCount: variants.length, variants, unmatchedAnnotations };
}

const consequenceExplanations: Readonly<Record<string, string>> = {
  missense_variant: "VEP predicts a change to an amino acid in the protein. Amino acids are the building blocks of proteins.",
  synonymous_variant: "The coding sequence changes, and the encoded amino acid stays the same.",
  frameshift_variant: "The change shifts how the transcript’s coding bases are read in groups of three.",
  stop_gained: "VEP predicts a stop signal earlier in the coding sequence.",
  stop_lost: "The usual stop signal in the coding sequence changes and the protein may continue past it.",
  start_lost: "The usual start signal for making the protein changes.",
  inframe_insertion: "Bases are added in the coding sequence while the groups of three stay aligned.",
  inframe_deletion: "Bases are removed from the coding sequence while the groups of three stay aligned.",
  splice_acceptor_variant: "The change overlaps the splice signal at the end of an intron.",
  splice_donor_variant: "The change overlaps the splice signal at the start of an intron.",
  splice_region_variant: "The change lies near a boundary where parts of the RNA are joined during processing.",
  intron_variant: "The change lies in an intron, a segment usually removed when a cell processes its RNA copy of a gene.",
  NMD_transcript_variant: "VEP places the change in a transcript targeted by nonsense-mediated decay, a process that breaks down certain RNA molecules.",
  intergenic_variant: "The change is located between annotated genes.",
  upstream_gene_variant: "The change lies near the start side of an annotated gene.",
  downstream_gene_variant: "The change lies near the end side of an annotated gene.",
  "3_prime_UTR_variant": "The change lies in the untranslated part of the transcript after the protein-coding sequence.",
  "5_prime_UTR_variant": "The change lies in the untranslated part of the transcript before the protein-coding sequence.",
  non_coding_transcript_exon_variant: "The change lies in an exon of a transcript that does not encode a protein.",
  coding_sequence_variant: "The change overlaps the protein-coding part of a transcript.",
  protein_altering_variant: "VEP predicts a change to the protein encoded by this transcript.",
  regulatory_region_variant: "The change overlaps a region annotated as involved in regulating gene activity.",
  transcript_ablation: "The deleted region includes an annotated transcript.",
};

export function describeConsequence(term: string) {
  const label = term.replace(/^inframe_/, "in-frame_").replaceAll("_", " ");
  return {
    label: label.charAt(0).toUpperCase() + label.slice(1),
    explanation: Object.hasOwn(consequenceExplanations, term) ? consequenceExplanations[term] : null,
  };
}

export function dbSnpIds(identifier: string | null) {
  return identifier?.split(";").filter((id) => /^rs[1-9]\d*$/i.test(id)).map((id) => id.toLowerCase()) ?? [];
}

export function ensemblGeneLink(identifier: string | null) {
  const match = identifier?.match(/^(ENSG\d{11})(?:\.\d+)?$/);
  return match ? `https://www.ensembl.org/id/${match[1]}` : null;
}
