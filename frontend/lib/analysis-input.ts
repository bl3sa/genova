export const analysisFileExtension = ".vcf";

export type AnalysisInputCheck =
  | { status: "ready"; file: File }
  | { status: "error"; message: string };

export async function checkAnalysisInput(file: File): Promise<AnalysisInputCheck> {
  if (!file.name.toLowerCase().endsWith(analysisFileExtension)) {
    return { status: "error", message: "Choose an uncompressed .vcf file." };
  }
  if (file.size === 0) {
    return { status: "error", message: "This file is empty. Choose a file with a variant data header." };
  }

  const header = await file.slice(0, 128).text();
  if (!/^##fileformat=VCFv\d+\.\d+(?:\r?\n|$)/.test(header)) {
    return { status: "error", message: "The first line is missing a VCF version header, such as ##fileformat=VCFv4.5." };
  }

  return { status: "ready", file };
}
