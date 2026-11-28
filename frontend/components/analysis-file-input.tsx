"use client";

import { AlertCircle, Check, CloudUpload, FileText, LoaderCircle, Microscope, X } from "lucide-react";
import { type DragEvent, useRef, useState } from "react";
import { analysisFileExtension, type AnalysisInputCheck, checkAnalysisInput } from "../lib/analysis-input";
import styles from "./analysis-workspace.module.css";

type FileState = AnalysisInputCheck | { status: "empty" } | { status: "checking"; name: string };

type AnalysisProgress =
  | { status: "idle" | "running" | "error" }
  | { status: "success"; result: { variantCount: number } };

const fileMessages = {
  idle: "Basic format checks completed. Ready to run analysis.",
  running: "Processing and annotation in progress…",
  error: "Analysis failed. See the details in Results & interpretation.",
};

export function AnalysisFileInput({ analysis, onFileChange, onRun }: {
  analysis: AnalysisProgress;
  onFileChange: () => void;
  onRun: (file: File) => void;
}) {
  const [state, setState] = useState<FileState>({ status: "empty" });
  const [dragging, setDragging] = useState(false);
  const fileInput = useRef<HTMLInputElement>(null);
  const chooseButton = useRef<HTMLButtonElement>(null);
  const dragDepth = useRef(0);
  const selection = useRef(0);
  const running = analysis.status === "running";
  const failed = analysis.status === "error";
  const FileStatusIcon = running ? LoaderCircle : failed ? AlertCircle : Check;
  const fileMessage = analysis.status === "success"
    ? `File processed. ${analysis.result.variantCount.toLocaleString("en")} ${analysis.result.variantCount === 1 ? "variant" : "variants"} reported.`
    : fileMessages[analysis.status];

  async function selectFiles(files: FileList | null) {
    if (running || !files?.length) return;
    onFileChange();
    const version = ++selection.current;
    if (files.length !== 1) {
      setState({ status: "error", message: "Choose one file at a time." });
      return;
    }

    const file = files[0];
    setState({ status: "checking", name: file.name });
    try {
      const result = await checkAnalysisInput(file);
      if (selection.current === version) setState(result);
    } catch {
      if (selection.current === version) {
        setState({ status: "error", message: "The browser couldn’t read this file. Choose it again or try another file." });
      }
    }
  }

  function onDragEnter(event: DragEvent<HTMLDivElement>) {
    if (running || !event.dataTransfer.types.includes("Files")) return;
    event.preventDefault();
    dragDepth.current += 1;
    setDragging(true);
  }

  function onDragLeave(event: DragEvent<HTMLDivElement>) {
    if (!event.dataTransfer.types.includes("Files")) return;
    dragDepth.current = Math.max(0, dragDepth.current - 1);
    if (dragDepth.current === 0) setDragging(false);
  }

  function onDrop(event: DragEvent<HTMLDivElement>) {
    event.preventDefault();
    dragDepth.current = 0;
    setDragging(false);
    void selectFiles(event.dataTransfer.files);
  }

  function removeFile() {
    selection.current += 1;
    setState({ status: "empty" });
    onFileChange();
    chooseButton.current?.focus();
  }

  return (
    <section id="analysis-upload" className={`${styles.panel} ${styles.uploadPanel}`} aria-labelledby="upload-heading" tabIndex={-1}>
      <div className={styles.panelHeading}>
        <span className={styles.sectionIcon}><FileText size={18} aria-hidden="true" /></span>
        <div>
          <h2 id="upload-heading">Upload genetic data</h2>
          <p>Choose one human GRCh38 variant file.</p>
        </div>
      </div>

      <div
        className={styles.dropZone}
        data-dragging={dragging}
        onDragEnter={onDragEnter}
        onDragLeave={onDragLeave}
        onDragOver={(event) => {
          if (!event.dataTransfer.types.includes("Files")) return;
          event.preventDefault();
          event.dataTransfer.dropEffect = running ? "none" : "copy";
        }}
        onDrop={onDrop}
      >
        <CloudUpload size={28} strokeWidth={1.65} aria-hidden="true" />
        <p>Drop a variant file here</p>
        <input
          ref={fileInput}
          type="file"
          accept={analysisFileExtension}
          disabled={running}
          hidden
          onChange={(event) => {
            void selectFiles(event.currentTarget.files);
            event.currentTarget.value = "";
          }}
        />
        <button ref={chooseButton} className={styles.chooseButton} type="button" disabled={running} onClick={() => fileInput.current?.click()}>
          {state.status === "ready" ? "Replace file" : "Choose file"}
        </button>
      </div>

      <div aria-live="polite">
        {state.status === "checking" && (
          <p className={styles.fileMessage}><LoaderCircle className="motion-safe:animate-spin" size={17} aria-hidden="true" /> <span>Checking the header of {state.name}…</span></p>
        )}
        {state.status === "error" && (
          <p className={`${styles.fileMessage} ${styles.fileError}`}><AlertCircle size={17} aria-hidden="true" /> <span>{state.message}</span></p>
        )}
        {state.status === "ready" && (
          <div className={`${styles.fileReady}${failed ? ` ${styles.fileError}` : ""}`}>
            <FileStatusIcon className={running ? "motion-safe:animate-spin" : undefined} size={18} aria-hidden="true" />
            <div>
              <p><strong>{state.file.name}</strong><span> · {state.file.size.toLocaleString("en")} bytes</span></p>
              <p>{fileMessage}</p>
            </div>
            <button type="button" onClick={removeFile} disabled={running} className={styles.removeButton} aria-label="Remove selected file"><X size={17} aria-hidden="true" /></button>
          </div>
        )}
      </div>

      <div className={styles.formats}>
        <h3>Supported file format</h3>
        <dl>
          <div><dt><code>{analysisFileExtension}</code></dt><dd>Uncompressed VCF using the human GRCh38 reference assembly</dd></div>
        </dl>
      </div>

      <div className={styles.uploadActions}>
        <button className={styles.runButton} type="button" disabled={running || state.status !== "ready"} aria-busy={running} aria-describedby="analysis-upload-notice" onClick={() => {
          if (state.status === "ready") onRun(state.file);
        }}>
          {running ? <LoaderCircle className="motion-safe:animate-spin" size={15} aria-hidden="true" /> : <Microscope size={15} aria-hidden="true" />}
          {running ? "Running analysis…" : "Run analysis"}
        </button>
        <p id="analysis-upload-notice">Running analysis uploads your VCF to Genova’s backend. The backend sends variant coordinates, identifiers, and alleles to Ensembl VEP.</p>
      </div>
    </section>
  );
}
