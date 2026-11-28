"use client";

import { Dna, Layers3, Search, ShieldCheck } from "lucide-react";
import { type FormEvent, useRef, useState } from "react";
import { type ExplorerResult as ExplorerData, maxQueryLength, type SearchState, serviceUnavailable } from "../lib/explorer";
import { ExplorerResult } from "./explorer-result";
import { VariantGlossary } from "./variant-glossary";

const topics = [
  { query: "DNA", type: "Fundamentals", description: "Get to know the molecule that carries genetic information.", icon: Dna, color: "violet" },
  { query: "BRCA1", type: "Human gene", description: "Learn what this human gene does and how it helps repair DNA.", icon: ShieldCheck, color: "mint" },
  { query: "Epigenetics", type: "Gene regulation", description: "Explore how cells change the way they use DNA instructions.", icon: Layers3, color: "blue" },
] as const;

export function GenomeExplorer() {
  const [query, setQuery] = useState("");
  const [state, setState] = useState<SearchState>({ status: "idle" });
  const searchInput = useRef<HTMLInputElement>(null);
  const request = useRef<AbortController | null>(null);
  const results = useRef<HTMLDivElement>(null);

  async function search(value: string) {
    const term = value.trim();
    if (!term) return;

    searchInput.current?.setCustomValidity("");
    request.current?.abort();
    const controller = new AbortController();
    request.current = controller;
    setQuery(value);
    setState({ status: "loading", query: term });
    const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    window.requestAnimationFrame(() => {
      results.current?.scrollIntoView({ behavior: reducedMotion ? "instant" : "smooth", block: "nearest" });
      results.current?.focus({ preventScroll: true });
    });

    try {
      const response = await fetch(`/api/explore?${new URLSearchParams({ q: term })}`, { signal: controller.signal });
      if (response.ok) {
        const result: ExplorerData = await response.json();
        if (!controller.signal.aborted) setState({ status: "success", result });
      } else {
        const error = await response.json().catch(() => null);
        if (controller.signal.aborted) return;
        setState({
          status: "error",
          query: term,
          title: response.status === 404 ? "No match found" : response.status < 500 ? "Check your search" : "Explorer unavailable",
          message: typeof error?.detail === "string" ? error.detail : serviceUnavailable,
          retry: response.status >= 500,
        });
      }
    } catch {
      if (!controller.signal.aborted) {
        setState({ status: "error", query: term, title: "Explorer unavailable", message: serviceUnavailable, retry: true });
      }
    }
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const input = searchInput.current;
    if (input && !query.trim()) {
      input.setCustomValidity("Enter a genetics term or gene symbol.");
      input.reportValidity();
      return;
    }
    void search(query);
  }

  return (
    <>
      <section className="hero explorer-hero" aria-labelledby="explorer-title">
        <div className="shell hero-content">
          <h1 id="explorer-title">Genome Explorer</h1>
          <p className="hero-intro">Look up genetics terms and human genes. Get plain-language explanations grounded in scientific sources.</p>
          <form className="search-form" role="search" onSubmit={handleSubmit}>
            <label htmlFor="genetics-search" className="sr-only">Search genetics terms or human genes</label>
            <Search className="search-icon" size={23} strokeWidth={1.75} aria-hidden="true" />
            <input
              id="genetics-search"
              ref={searchInput}
              type="search"
              placeholder="Search a term or gene symbol"
              value={query}
              onChange={(event) => {
                event.target.setCustomValidity("");
                setQuery(event.target.value);
              }}
              maxLength={maxQueryLength}
              autoComplete="off"
              spellCheck={false}
              required
            />
            <button className="primary-button" type="submit" disabled={state.status === "loading" && state.query === query.trim()}>Search</button>
          </form>
          <div className="quick-searches">
            <span>Try</span>
            {["Allele", "BRCA1", "Epigenetics"].map((term) => (
              <button key={term} type="button" onClick={() => void search(term)} disabled={state.status === "loading" && state.query === term}>{term}</button>
            ))}
            <a className="glossary-jump" href="#variant-glossary">Browse variant glossary</a>
          </div>
        </div>
      </section>

      <div ref={results} tabIndex={-1} className={`shell results-region ${state.status === "idle" ? "results-idle" : ""}`} aria-label="Search results">
        <div className="sr-only" role="status">
          {state.status === "success" && (
            state.result.suggestion
              ? `Did you mean ${state.result.suggestion}? Showing results for ${state.result.title}.`
              : `Showing results for ${state.result.title}.`
          )}
        </div>
        <ExplorerResult state={state} onSearch={(term) => void search(term)} />
      </div>

      <section className="shell topics-section" aria-labelledby="topics-heading">
        <h2 id="topics-heading">Start exploring</h2>
        <div className="topic-grid grid grid-cols-1 gap-4 sm:grid-cols-3">
          {topics.map(({ query: term, type, description, icon: Icon, color }) => (
            <button key={term} type="button" className={`topic-card topic-${color}`} onClick={() => void search(term)}>
              <span className="topic-icon"><Icon size={21} strokeWidth={1.75} aria-hidden="true" /></span>
              <span className="topic-type">{type}</span>
              <span className="topic-title">{term}</span>
              <span className="topic-description">{description}</span>
            </button>
          ))}
        </div>
      </section>
      <VariantGlossary />
    </>
  );
}
