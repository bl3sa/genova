export const analysisFormats = [
  { extension: ".vcf", description: "Variant calls in text format" },
  { extension: ".vcf.gz", description: "Gzip-compressed variant calls" },
] as const;

type AnalysisInput = {
  name: string;
  bytes: number;
  check: string;
};

export type AnalysisInputCheck =
  | { status: "ready"; input: AnalysisInput }
  | { status: "error"; message: string };

export async function checkAnalysisInput(file: File): Promise<AnalysisInputCheck> {
  const format = analysisFormats.find(({ extension }) => file.name.toLowerCase().endsWith(extension));
  if (!format) {
    return { status: "error", message: "Choose a .vcf or .vcf.gz file for this preview." };
  }
  if (file.size === 0) {
    return { status: "error", message: "This file is empty. Choose a file with a variant data header." };
  }

  let check: string;
  if (format.extension === ".vcf.gz") {
    const [first, second, method] = new Uint8Array(await file.slice(0, 3).arrayBuffer());
    if (first !== 0x1f || second !== 0x8b || method !== 0x08) {
      return { status: "error", message: "The file has a .vcf.gz extension, but its gzip signature is missing." };
    }
    check = "Gzip signature found. The VCF inside still needs validation.";
  } else {
    const header = await file.slice(0, 128).text();
    if (!/^##fileformat=VCFv\d+\.\d+(?:\r?\n|$)/.test(header)) {
      return { status: "error", message: "The first line is missing a VCF version header, such as ##fileformat=VCFv4.5." };
    }
    check = "VCF version header found. The records still need validation.";
  }

  return { status: "ready", input: { name: file.name, bytes: file.size, check } };
}
