import {
  BookOpen, ClipboardCheck, CloudUpload, Database, ExternalLink, FileSearch,
  FlaskConical, MessageSquareText, Microscope,
} from "lucide-react";
import { AnalysisFileInput } from "./analysis-file-input";
import styles from "./analysis-workspace.module.css";

const workflow = [
  { name: "Upload", status: "Local file check", icon: CloudUpload },
  { name: "Analyze", status: "In development", icon: Microscope },
  { name: "Interpret", status: "In development", icon: MessageSquareText },
  { name: "Review", status: "In development", icon: ClipboardCheck },
] as const;

export function AnalysisWorkspace() {
  return (
    <div className={`shell ${styles.workspace}`}>
      <section className={styles.intro} aria-labelledby="analysis-title">
        <div>
          <p className="eyebrow"><FlaskConical size={16} strokeWidth={1.8} aria-hidden="true" /> Genetic Analysis</p>
          <h1 id="analysis-title">From genetic data to <span>understandable insights.</span></h1>
          <p className={styles.lead}>Prepare a variant file for analysis. Genova is designed to pair biological findings with plain-language explanations and links to the underlying evidence.</p>
          <a className={`primary-button ${styles.startButton}`} href="#analysis-upload">
            <CloudUpload size={18} aria-hidden="true" /> Start genetic analysis
          </a>
        </div>
        <aside className={styles.introStatus} aria-label="Workspace status">
          <h2>Workspace status</h2>
          <dl>
            <div><dt>File format check</dt><dd className={styles.localStatus}>Available locally</dd></div>
            <div><dt>Analysis and interpretation</dt><dd>In development</dd></div>
          </dl>
        </aside>
      </section>

      <section className={`${styles.panel} ${styles.workflow}`} aria-labelledby="workflow-heading">
        <h2 id="workflow-heading">Analysis workflow</h2>
        <ol>
          {workflow.map(({ name, status, icon: Icon }, index) => (
            <li key={name} aria-current={index === 0 ? "step" : undefined}>
              <span className={styles.stepIcon}><Icon size={19} strokeWidth={1.7} aria-hidden="true" /></span>
              <div><strong>{name}</strong><span>{status}</span></div>
            </li>
          ))}
        </ol>
      </section>

      <div className={styles.columns}>
        <AnalysisFileInput />

        <section className={styles.panel} aria-labelledby="review-heading">
          <div className={styles.panelHeading}>
            <span className={styles.sectionIcon}><ClipboardCheck size={18} aria-hidden="true" /></span>
            <div>
              <h2 id="review-heading">Results &amp; interpretation</h2>
              <p>Outputs will appear after an analysis run.</p>
            </div>
          </div>
          <div className={styles.emptyStack}>
            <div className={styles.emptyState}>
              <FileSearch size={20} strokeWidth={1.7} aria-hidden="true" />
              <div><h3>Biological findings</h3><p>No findings yet. The analysis engine is in development.</p></div>
            </div>
            <div className={styles.emptyState}>
              <MessageSquareText size={20} strokeWidth={1.7} aria-hidden="true" />
              <div><h3>AI interpretation</h3><p>No interpretation yet. This will use the findings and their linked evidence.</p></div>
            </div>
          </div>
        </section>
      </div>

      <section className={`${styles.panel} ${styles.evidence}`} aria-labelledby="evidence-heading">
        <div className={styles.panelHeading}>
          <span className={styles.sectionIcon}><BookOpen size={18} aria-hidden="true" /></span>
          <div>
            <h2 id="evidence-heading">Scientific evidence</h2>
            <p>Before AI interpretation, Genova will look for source records that match the reported variant and reference assembly. The review will show available record links, accessions, review statuses, and conflicts.</p>
          </div>
        </div>
        <ul className={styles.evidenceLinks}>
          <li><a href="https://www.ncbi.nlm.nih.gov/clinvar/intro/" target="_blank" rel="noreferrer"><Database size={17} aria-hidden="true" /><span><strong>ClinVar</strong><small>Variant classifications</small></span><ExternalLink size={14} aria-hidden="true" /></a></li>
          <li><a href="https://www.ncbi.nlm.nih.gov/gene/" target="_blank" rel="noreferrer"><Database size={17} aria-hidden="true" /><span><strong>NCBI Gene</strong><small>Gene records</small></span><ExternalLink size={14} aria-hidden="true" /></a></li>
        </ul>
      </section>
    </div>
  );
}
