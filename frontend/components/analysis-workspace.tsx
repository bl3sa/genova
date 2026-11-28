"use client";

import {
  AlertCircle, BookOpen, ClipboardCheck, CloudUpload, Database, ExternalLink, FileSearch,
  FlaskConical, LoaderCircle, MessageSquareText, Microscope,
} from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { type AnalysisResult, parseAnalysisResult } from "../lib/analysis-result";
import { AnalysisFileInput } from "./analysis-file-input";
import { AnalysisResults } from "./analysis-results";
import { DnaBackground } from "./dna-background";
import styles from "./analysis-workspace.module.css";

const workflow = [
  { name: "Upload", status: "Local file check", icon: CloudUpload },
  { name: "Analyze", status: "Ensembl VEP", icon: Microscope },
  { name: "Interpret", status: "Consequence explanations", icon: MessageSquareText },
  { name: "Review", status: "Results and sources", icon: ClipboardCheck },
] as const;

type RunState =
  | { status: "idle" | "running" }
  | { status: "success"; result: AnalysisResult }
  | { status: "error"; message: string };

function errorDetail(data: unknown): string | undefined {
  if (data && typeof data === "object" && "detail" in data && typeof data.detail === "string") {
    return data.detail;
  }
}

export function AnalysisWorkspace() {
  const [run, setRun] = useState<RunState>({ status: "idle" });
  const activeRequest = useRef<AbortController>(null);
  const resultsPanel = useRef<HTMLElement>(null);
  const running = run.status === "running";
  const currentStep = running ? 1 : run.status === "success" ? 3 : 0;

  useEffect(() => () => activeRequest.current?.abort(), []);

  useEffect(() => {
    if (run.status === "success" || run.status === "error") resultsPanel.current?.focus();
  }, [run.status]);

  async function runAnalysis(file: File) {
    if (activeRequest.current) return;

    const controller = new AbortController();
    activeRequest.current = controller;
    setRun({ status: "running" });

    try {
      const form = new FormData();
      form.append("file", file);
      const response = await fetch("/api/upload-vcf", { method: "POST", body: form, signal: controller.signal });
      const data: unknown = await response.json().catch(() => null);
      if (controller.signal.aborted) return;

      if (!response.ok) {
        setRun({ status: "error", message: errorDetail(data) ?? "Analysis failed. Please try again." });
        return;
      }

      const result = parseAnalysisResult(data);
      setRun(result
        ? { status: "success", result }
        : { status: "error", message: "The analysis service returned an unexpected response. Please try again." });
    } catch {
      if (!controller.signal.aborted) {
        setRun({ status: "error", message: "Couldn’t reach the analysis service. Check your connection and try again." });
      }
    } finally {
      activeRequest.current = null;
    }
  }

  return (
    <div className={`shell ${styles.workspace}`}>
      <section className={styles.intro} aria-labelledby="analysis-title">
        <DnaBackground />
        <div>
          <p className="eyebrow"><FlaskConical size={16} strokeWidth={1.8} aria-hidden="true" /> Genetic Analysis</p>
          <h1 id="analysis-title">From genetic data to <span>understandable insights.</span></h1>
          <p className={styles.lead}>Analyze a human variant file with Ensembl VEP. Review its predicted effects with plain-language explanations and links to the source records.</p>
          <a className={`primary-button ${styles.startButton}`} href="#analysis-upload">
            <CloudUpload size={18} aria-hidden="true" /> Start genetic analysis
          </a>
        </div>
      </section>

      <section className={`${styles.panel} ${styles.workflow}`} aria-labelledby="workflow-heading">
        <h2 id="workflow-heading">Analysis workflow</h2>
        <ol>
          {workflow.map(({ name, status, icon: Icon }, index) => (
            <li key={name} aria-current={index === currentStep ? "step" : undefined}>
              <span className={styles.stepIcon}><Icon size={19} strokeWidth={1.7} aria-hidden="true" /></span>
              <div><strong>{name}</strong><span>{status}</span></div>
            </li>
          ))}
        </ol>
      </section>

      <div className={styles.columns}>
        <AnalysisFileInput analysis={run} onFileChange={() => setRun({ status: "idle" })} onRun={runAnalysis} />

        <section ref={resultsPanel} tabIndex={-1} className={`${styles.panel} ${styles.resultsPanel}`} aria-labelledby="review-heading">
          <div className={styles.panelHeading}>
            <span className={styles.sectionIcon}><ClipboardCheck size={18} aria-hidden="true" /></span>
            <div>
              <h2 id="review-heading">Results &amp; interpretation</h2>
              <p>Ensembl VEP predictions and their supporting records.</p>
            </div>
          </div>
          {run.status === "success" ? <AnalysisResults result={run.result} /> : (
            <div className={styles.emptyStack}>
              {run.status === "running" && (
                <div className={styles.emptyState} role="status">
                  <LoaderCircle className="motion-safe:animate-spin" size={20} aria-hidden="true" />
                  <div><h3>Analysis in progress</h3><p>Uploading the VCF and requesting Ensembl annotations…</p></div>
                </div>
              )}
              {run.status === "error" && (
                <div className={`${styles.emptyState} ${styles.analysisError}`} role="alert">
                  <AlertCircle size={20} aria-hidden="true" />
                  <div><h3>Analysis couldn’t finish</h3><p>{run.message}</p></div>
                </div>
              )}
              {run.status === "idle" && (
                <div className={styles.emptyState}>
                  <FileSearch size={20} strokeWidth={1.7} aria-hidden="true" />
                  <div><h3>No results yet</h3><p>Choose a VCF file and run analysis to see the results.</p></div>
                </div>
              )}
            </div>
          )}
        </section>
      </div>

      <section className={`${styles.panel} ${styles.evidence}`} aria-labelledby="evidence-heading">
        <div className={styles.panelHeading}>
          <span className={styles.sectionIcon}><BookOpen size={18} aria-hidden="true" /></span>
          <div>
            <h2 id="evidence-heading">Scientific evidence</h2>
            <p>Ensembl VEP reports predicted molecular effects on genes and transcripts. Results link to variant and gene records when identifiers are available.</p>
          </div>
        </div>
        <ul className={styles.evidenceLinks}>
          <li><a href="https://www.ensembl.org/info/docs/tools/vep/index.html" target="_blank" rel="noreferrer"><Database size={17} aria-hidden="true" /><span><strong>Ensembl VEP</strong><small>Annotation methods</small></span><ExternalLink size={14} aria-hidden="true" /></a></li>
          <li><a href="https://www.ensembl.org/info/genome/variation/prediction/predicted_data.html" target="_blank" rel="noreferrer"><BookOpen size={17} aria-hidden="true" /><span><strong>Consequence terms</strong><small>Ensembl definitions</small></span><ExternalLink size={14} aria-hidden="true" /></a></li>
        </ul>
      </section>
    </div>
  );
}
