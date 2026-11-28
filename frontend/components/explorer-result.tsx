import { AlertCircle, BookOpen, ChevronDown, Dna, LoaderCircle } from "lucide-react";
import type { SearchState } from "../lib/explorer";
import { GlossaryDetails } from "./glossary-details";
import { ResultSources } from "./result-sources";
import { SpellingSuggestion } from "./spelling-suggestion";

const explanationLabels = {
  editorial: "Source-based explanation",
  ai: "AI-generated explanation",
  source: "Source summary",
};

export function ExplorerResult({ state, onSearch }: { state: SearchState; onSearch: (query: string) => void }) {
  if (state.status === "idle") return null;

  if (state.status === "loading") {
    return (
      <div className="result-panel loading-panel" role="status">
        <span><LoaderCircle className="motion-safe:animate-spin" size={19} aria-hidden="true" /> Looking up sources for “{state.query}”</span>
        <div className="loading-lines" aria-hidden="true"><div /><div /><div /></div>
      </div>
    );
  }

  if (state.status === "error") {
    return (
      <div className="result-panel error-panel">
        <div className="flex items-start gap-3" role="status">
          <AlertCircle className="mt-0.5 shrink-0" size={22} aria-hidden="true" />
          <div><h2>{state.title}</h2><p>{state.message}</p></div>
        </div>
        {state.retry && <button className="secondary-button" type="button" onClick={() => onSearch(state.query)}>Try again</button>}
      </div>
    );
  }

  const { result } = state;
  return (
    <article className="result-panel result-layout" aria-labelledby="result-title">
      <div className="result-copy">
        <p className="eyebrow">
          {result.type === "gene" ? <Dna size={17} aria-hidden="true" /> : <BookOpen size={17} aria-hidden="true" />}
          {result.glossary?.category ?? (result.type === "gene" ? "Human gene" : "Genetics concept")}
        </p>
        {result.suggestion && <SpellingSuggestion term={result.suggestion} onSelect={onSearch} />}
        <h2 id="result-title">{result.title}</h2>
        <p className="explanation-label">{result.glossary ? "Glossary definition" : explanationLabels[result.explanation_kind]}</p>
        <p className="result-description">{result.description}</p>
        {result.glossary && <GlossaryDetails details={result.glossary} />}
        {result.advanced_description && (
          <details className="advanced-view">
            <summary><span>Advanced explanation</span><ChevronDown size={18} aria-hidden="true" /></summary>
            <p>{result.advanced_description}</p>
          </details>
        )}
        {result.notice && <p className="result-notice">{result.notice}</p>}
      </div>
      <ResultSources sources={result.sources} originalLabels={Boolean(result.glossary)} />
    </article>
  );
}
