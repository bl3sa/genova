"use client";

import { AlertCircle, Check, CloudUpload, FileText, LoaderCircle, LockKeyhole, X } from "lucide-react";
import { type DragEvent, useRef, useState } from "react";
import { analysisFormats, type AnalysisInputCheck, checkAnalysisInput } from "../lib/analysis-input";
import styles from "./analysis-workspace.module.css";

type FileState = AnalysisInputCheck | { status: "empty" } | { status: "checking"; name: string };

export function AnalysisFileInput() {
  const [state, setState] = useState<FileState>({ status: "empty" });
  const [dragging, setDragging] = useState(false);
  const fileInput = useRef<HTMLInputElement>(null);
  const chooseButton = useRef<HTMLButtonElement>(null);
  const dragDepth = useRef(0);
  const selection = useRef(0);

  async function selectFiles(files: FileList | null) {
    if (!files?.length) return;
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
    if (!event.dataTransfer.types.includes("Files")) return;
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
    chooseButton.current?.focus();
  }

  return (
    <section id="analysis-upload" className={`${styles.panel} ${styles.uploadPanel}`} aria-labelledby="upload-heading" tabIndex={-1}>
      <div className={styles.panelHeading}>
        <span className={styles.sectionIcon}><FileText size={18} aria-hidden="true" /></span>
        <div>
          <h2 id="upload-heading">Upload genetic data</h2>
          <p>Choose a file for a local format check.</p>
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
          event.dataTransfer.dropEffect = "copy";
        }}
        onDrop={onDrop}
      >
        <CloudUpload size={28} strokeWidth={1.65} aria-hidden="true" />
        <p>Drop a variant file here</p>
        <input
          ref={fileInput}
          type="file"
          accept={analysisFormats.map(({ extension }) => extension).join(",")}
          hidden
          onChange={(event) => {
            void selectFiles(event.currentTarget.files);
            event.currentTarget.value = "";
          }}
        />
        <button ref={chooseButton} className={styles.chooseButton} type="button" onClick={() => fileInput.current?.click()}>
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
          <div className={styles.fileReady}>
            <Check size={18} aria-hidden="true" />
            <div>
              <p><strong>{state.input.name}</strong><span> · {state.input.bytes.toLocaleString("en")} bytes</span></p>
              <p>{state.input.check}</p>
            </div>
            <button type="button" onClick={removeFile} className={styles.removeButton} aria-label="Remove selected file"><X size={17} aria-hidden="true" /></button>
          </div>
        )}
      </div>

      <div className={styles.formats}>
        <h3>Planned file formats</h3>
        <dl>
          {analysisFormats.map(({ extension, description }) => (
            <div key={extension}><dt><code>{extension}</code></dt><dd>{description}</dd></div>
          ))}
        </dl>
      </div>

      <div className={styles.uploadActions}>
        <button className={styles.runButton} type="button" disabled aria-describedby="analysis-unavailable">
          <LockKeyhole size={15} aria-hidden="true" /> Run analysis
        </button>
        <p id="analysis-unavailable">Server upload and analysis are in development. Files stay on this device.</p>
      </div>
    </section>
  );
}
