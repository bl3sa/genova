import { ArrowUpRight, FileText } from "lucide-react";
import {
  type AnalysisAnnotation,
  type AnalysisResult,
  dbSnpIds,
  describeConsequence,
  ensemblGeneLink,
} from "../lib/analysis-result";
import styles from "./analysis-results.module.css";

const ensemblConsequences = "https://static.ensembl.org/info/genome/variation/prediction/predicted_data.html";

function SupportingSources({ id, annotations }: { id: string | null; annotations: AnalysisAnnotation[] }) {
  const identifiers = [...new Set([id, ...annotations.map((annotation) => annotation.id)].flatMap(dbSnpIds))];
  const hasConsequences = annotations.some((annotation) => annotation.terms.length > 0);
  if (!identifiers.length && !hasConsequences) return null;

  return (
    <div className={styles.section}>
      <h4 className={styles.annotationLabel}>Supporting sources</h4>
      <ul className={styles.links}>
        {identifiers.map((identifier) => (
          <li key={identifier}>
            <a href={`https://www.ncbi.nlm.nih.gov/snp/${identifier}`} target="_blank" rel="noreferrer">
              dbSNP {identifier} <ArrowUpRight size={13} aria-hidden="true" />
            </a>
          </li>
        ))}
        {hasConsequences && (
          <li><a href={ensemblConsequences} target="_blank" rel="noreferrer">Ensembl consequence definitions <ArrowUpRight size={13} aria-hidden="true" /></a></li>
        )}
      </ul>
    </div>
  );
}

function AnnotationReport({ annotation }: { annotation: AnalysisAnnotation }) {
  const consequences = annotation.terms.map((term) => ({ term, ...describeConsequence(term) }));
  const main = consequences.find(({ term }) => term === annotation.mainConsequence) ??
    (consequences.length === 1 ? consequences[0] : null);
  const otherExplanations = consequences.filter((effect) => effect !== main && effect.explanation);

  return (
    <div className={styles.annotation}>
      <div className={styles.section}>
        <h4 className={styles.annotationLabel}>Genes reported by VEP</h4>
        {annotation.genes.length ? (
          <ul className={styles.links}>
            {annotation.genes.map(({ id, symbol }) => {
              const href = ensemblGeneLink(id);
              return (
                <li key={id ?? symbol}>
                  {href ? (
                    <a href={href} title={id ?? undefined} target="_blank" rel="noreferrer">
                      {symbol ?? id} <ArrowUpRight size={13} aria-hidden="true" />
                    </a>
                  ) : (
                    <span>{symbol ?? id}</span>
                  )}
                </li>
              );
            })}
          </ul>
        ) : (
          <p className={styles.muted}>VEP supplied no gene information for this annotation.</p>
        )}
      </div>

      <div className={styles.section}>
        <h4 className={styles.annotationLabel}>
          Predicted molecular consequences {annotation.alleles && <span>{annotation.alleles}</span>}
        </h4>
        {consequences.length ? (
          <ul className={styles.consequences}>
            {consequences.map(({ term, label }) => <li key={term} title={term}>{label}</li>)}
          </ul>
        ) : (
          <p className={styles.muted}>VEP supplied no consequence terms for this annotation.</p>
        )}
      </div>

      {consequences.length > 0 && (
        <div className={styles.section}>
          <h4 className={styles.annotationLabel}>Plain-language explanation</h4>
          <div className={styles.finding}>
            <h5>Main finding</h5>
            <p>{main?.explanation ?? (main
              ? `VEP reported ${main.label} for this annotation. The Ensembl definitions explain the term.`
              : "VEP reported several potential molecular effects for this annotation.")}</p>
          </div>
          {otherExplanations.length > 0 && (
            <dl className={styles.explanations}>
              {otherExplanations.map(({ term, label, explanation }) => (
                <div key={term}><dt>{label}</dt><dd>{explanation}</dd></div>
              ))}
            </dl>
          )}
        </div>
      )}
    </div>
  );
}

function annotationLocation(annotation: AnalysisAnnotation) {
  if (!annotation.chromosome || annotation.start === null) return null;
  const end = annotation.end !== null && annotation.end > annotation.start ? `–${annotation.end}` : "";
  return `${annotation.chromosome}:${annotation.start}${end}`;
}

export function AnalysisResults({ result }: { result: AnalysisResult }) {
  const count = result.variantCount.toLocaleString("en");

  return (
    <div className={styles.results}>
      <div className={styles.summary}>
        <p><strong>{count}</strong> {result.variantCount === 1 ? "variant processed" : "variants processed"}</p>
        <p><FileText size={14} aria-hidden="true" /> <span>{result.filename}</span></p>
      </div>

      <p className={styles.context}>
        VEP predicts molecular effects. Clinical significance requires additional evidence.
      </p>

      {result.variants.length === 0 ? (
        <p className={styles.muted}>The server returned no processed variants for this file.</p>
      ) : (
        <ol className={styles.variants} aria-label="Processed variants">
          {result.variants.map((variant, index) => {
            const location = `${variant.chromosome}:${variant.position}`;
            return (
              <li key={index} className={styles.card}>
                <header className={styles.variantHeading}>
                  <h3>{variant.id ?? `Variant at ${location}`}</h3>
                  {variant.id && <p className={styles.location}><span>Genomic position</span> {location}</p>}
                </header>
                <dl className={styles.alleles}>
                  <div><dt>Reference</dt><dd>{variant.reference}</dd></div>
                  <div><dt>Alternate</dt><dd>{variant.alternate}</dd></div>
                </dl>
                {variant.annotations.length ? (
                  variant.annotations.map((annotation, annotationIndex) => (
                    <AnnotationReport key={annotationIndex} annotation={annotation} />
                  ))
                ) : (
                  <p className={styles.muted}>No VEP annotation was matched to this record.</p>
                )}
                <SupportingSources id={variant.id} annotations={variant.annotations} />
              </li>
            );
          })}
        </ol>
      )}

      {result.unmatchedAnnotations.length > 0 && (
        <section aria-label="Additional VEP annotations" className={styles.unmatched}>
          <h3>Additional VEP annotations</h3>
          <p className={styles.muted}>VEP returned these annotations without a unique match to a submitted record.</p>
          <ul className={styles.variants}>
            {result.unmatchedAnnotations.map((annotation, index) => {
              const location = annotationLocation(annotation);
              return (
                <li key={index} className={styles.card}>
                  {annotation.id && <h4>{annotation.id}</h4>}
                  {location && <p className={styles.location}>{location}</p>}
                  <AnnotationReport annotation={annotation} />
                  <SupportingSources id={null} annotations={[annotation]} />
                </li>
              );
            })}
          </ul>
        </section>
      )}
    </div>
  );
}
