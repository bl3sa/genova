import type { GlossaryDetails as GlossaryData } from "../lib/explorer";

export function GlossaryDetails({ details }: { details: GlossaryData }) {
  return (
    <>
      <dl className="glossary-facts">
        <div><dt>Biological mechanism</dt><dd>{details.mechanism}</dd></div>
        <div><dt>Example</dt><dd>{details.example}</dd></div>
        <div><dt>Potential biological impact</dt><dd>{details.impact}</dd></div>
      </dl>
      {details.verification_notes.length > 0 && (
        <div className="glossary-notes">
          <p>Verification notes</p>
          <ul>
            {details.verification_notes.map((note) => <li key={note}>{note}</li>)}
          </ul>
          {details.verification_sources && details.verification_sources.length > 0 && (
            <ul className="glossary-note-links" aria-label="Companion references">
              {details.verification_sources.map((source) => (
                <li key={source.url}><a href={source.url} target="_blank" rel="noreferrer">{source.title}</a></li>
              ))}
            </ul>
          )}
        </div>
      )}
    </>
  );
}
