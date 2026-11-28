import { ExternalLink } from "lucide-react";
import { useId } from "react";
import type { Source } from "../lib/explorer";

export function ResultSources({ sources, originalLabels = false }: { sources: Source[]; originalLabels?: boolean }) {
  const titleId = useId();

  return (
    <aside className="result-sources" aria-labelledby={titleId}>
      <h3 id={titleId}>Sources</h3>
      <ul>
        {sources.map((source) => (
          <li key={`${source.url}-${source.title}`}>
            <a href={source.url} target="_blank" rel="noreferrer">
              {originalLabels ? (
                <strong>{source.title}</strong>
              ) : (
                <span><strong>{source.name}</strong><span>{source.title}</span></span>
              )}
              <ExternalLink size={15} className="shrink-0" aria-hidden="true" />
            </a>
          </li>
        ))}
      </ul>
    </aside>
  );
}
