export type Source = {
  name: string;
  title: string;
  url: string;
};

export type GlossaryDetails = {
  category: string;
  mechanism: string;
  example: string;
  impact: string;
  verification_notes: string[];
  verification_sources?: Source[];
};

export type ExplorerResult = {
  query: string;
  title: string;
  type: "concept" | "gene";
  description: string;
  advanced_description: string | null;
  explanation_kind: "editorial" | "ai" | "source";
  sources: Source[];
  notice: string | null;
  glossary?: GlossaryDetails | null;
};

export type GlossaryEntry = ExplorerResult & { glossary: GlossaryDetails };

export type GlossaryResults = {
  categories: string[];
  entries: GlossaryEntry[];
};

export type SearchState =
  | { status: "idle" }
  | { status: "loading"; query: string }
  | { status: "success"; result: ExplorerResult }
  | { status: "error"; query: string; title: string; message: string; retry: boolean };

export const serviceUnavailable = "The Explorer couldn’t connect right now. Check that the FastAPI server is running and try again.";
export const maxQueryLength = 100;
