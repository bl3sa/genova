"use client";

import { ChevronDown, LoaderCircle, Search } from "lucide-react";
import { useEffect, useState } from "react";
import { type GlossaryResults, maxQueryLength } from "../lib/explorer";
import { GlossaryDetails } from "./glossary-details";
import { ResultSources } from "./result-sources";

type GlossaryState =
  | { status: "loading" }
  | { status: "ready"; entries: GlossaryResults["entries"] }
  | { status: "error"; message: string };

const loadError = "The variant glossary couldn’t load. Check that FastAPI is running and try again.";

export function VariantGlossary() {
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("");
  const [categories, setCategories] = useState<string[]>([]);
  const [state, setState] = useState<GlossaryState>({ status: "loading" });
  const [attempt, setAttempt] = useState(0);
  const term = query.trim();

  useEffect(() => {
    const controller = new AbortController();
    const params = new URLSearchParams({ q: term, category });

    async function load() {
      setState({ status: "loading" });
      try {
        const response = await fetch(`/api/explore/glossary?${params}`, { signal: controller.signal });
        if (response.ok) {
          const data: GlossaryResults = await response.json();
          if (controller.signal.aborted) return;
          setCategories(data.categories);
          setState({ status: "ready", entries: data.entries });
        } else {
          const error = await response.json().catch(() => null);
          if (controller.signal.aborted) return;
          setState({ status: "error", message: typeof error?.detail === "string" ? error.detail : loadError });
        }
      } catch {
        if (!controller.signal.aborted) setState({ status: "error", message: loadError });
      }
    }

    const timer = window.setTimeout(() => void load(), term ? 180 : 0);
    return () => {
      window.clearTimeout(timer);
      controller.abort();
    };
  }, [attempt, category, term]);

  return (
    <section id="variant-glossary" className="shell glossary-section" aria-labelledby="glossary-heading">
      <div className="glossary-heading">
        <h2 id="glossary-heading">Variant glossary</h2>
        <p>Browse genetic changes by category or search for a term. Open an entry for its mechanism, example, and sources.</p>
      </div>

      <div className="glossary-filters">
        <div>
          <label htmlFor="glossary-search">Search glossary</label>
          <div className="glossary-input">
            <Search size={18} aria-hidden="true" />
            <input id="glossary-search" type="search" value={query} onChange={(event) => setQuery(event.target.value)} maxLength={maxQueryLength} autoComplete="off" placeholder="Search terms or definitions" />
          </div>
        </div>
        <div>
          <label htmlFor="glossary-category">Filter by category</label>
          <div className="glossary-select">
            <select id="glossary-category" value={category} onChange={(event) => setCategory(event.target.value)} disabled={!categories.length}>
              <option value="">All categories</option>
              {categories.map((item) => <option key={item} value={item}>{item}</option>)}
            </select>
            <ChevronDown size={17} aria-hidden="true" />
          </div>
        </div>
      </div>

      {state.status === "loading" && (
        <p className="glossary-status" role="status"><LoaderCircle className="motion-safe:animate-spin" size={17} aria-hidden="true" /> Loading glossary entries</p>
      )}
      {state.status === "error" && (
        <div className="glossary-feedback">
          <p role="status">{state.message}</p>
          <button className="secondary-button" type="button" onClick={() => setAttempt((value) => value + 1)}>Try again</button>
        </div>
      )}
      {state.status === "ready" && (
        state.entries.length ? (
          <>
            <p className="glossary-status" role="status">{state.entries.length} {state.entries.length === 1 ? "entry" : "entries"}</p>
            <ul className="glossary-list">
              {state.entries.map((entry) => (
                <li key={entry.title}>
                  <details className="glossary-card">
                    <summary>
                      <span><span className="glossary-term">{entry.title}</span><span className="glossary-category">{entry.glossary.category}</span></span>
                      <ChevronDown size={19} aria-hidden="true" />
                    </summary>
                    <div className="glossary-content result-layout">
                      <div className="result-copy">
                        <p className="explanation-label">Glossary definition</p>
                        <p className="result-description">{entry.description}</p>
                        <GlossaryDetails details={entry.glossary} />
                      </div>
                      <ResultSources sources={entry.sources} originalLabels />
                    </div>
                  </details>
                </li>
              ))}
            </ul>
          </>
        ) : (
          <div className="glossary-feedback">
            <p role="status">No glossary entries match these filters.</p>
            <button className="secondary-button" type="button" onClick={() => { setQuery(""); setCategory(""); }}>Clear filters</button>
          </div>
        )
      )}
    </section>
  );
}
