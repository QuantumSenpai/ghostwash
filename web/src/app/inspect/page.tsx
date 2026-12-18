"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { FileDropzone } from "../../components/FileDropzone";
import { InspectionReport } from "../../components/InspectionReport";
import { TextInput } from "../../components/TextInput";
import { Button } from "../../components/ui/Button";
import { Panel } from "../../components/ui/Panel";
import { Segmented } from "../../components/ui/Segmented";
import { createJob, waitForJob } from "../../lib/api";
import { INSPECT_EXTENSIONS, MAX_CHARACTERS } from "../../lib/site";
import type { Inspection } from "../../lib/types";

const SAMPLE = "Moreover, we can leverage this robust tool to streamline the process.";

export default function InspectPage() {
  const [input, setInput] = useState<"text" | "file">("text");
  const [text, setText] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [report, setReport] = useState<Inspection | null>(null);
  const [isRunning, setIsRunning] = useState(false);
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");
  const request = useRef<AbortController | null>(null);
  const output = useRef<HTMLElement>(null);

  useEffect(() => () => request.current?.abort(), []);
  const valid = input === "text" ? Boolean(text.trim()) && text.length <= MAX_CHARACTERS : Boolean(file);

  async function inspect() {
    if (!valid || request.current) return;
    const controller = new AbortController();
    request.current = controller;
    setIsRunning(true);
    setReport(null);
    setError("");
    setStatus("Submitting…");
    if (window.matchMedia("(max-width: 640px)").matches) output.current?.scrollIntoView({ block: "start" });
    try {
      const job = await createJob({
        operation: "inspect", text: input === "text" ? text : undefined,
        file: input === "file" ? file ?? undefined : undefined,
      }, controller.signal);
      const result = await waitForJob(job.id, (job) =>
        setStatus(job.status === "queued" ? "Waiting for the local worker…" : "Checking for signals…"), controller.signal);
      if (result.status === "error" || !result.inspection) throw new Error(result.error || "Inspection failed");
      setReport(result.inspection);
      setStatus("Inspection complete");
    } catch (err) {
      if (!controller.signal.aborted) {
        setStatus("");
        setError(err instanceof Error ? err.message : "Inspection failed");
      }
    } finally {
      request.current = null;
      if (!controller.signal.aborted) setIsRunning(false);
    }
  }

  function downloadReport() {
    const url = URL.createObjectURL(new Blob([JSON.stringify(report, null, 2)], { type: "application/json" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = "ghostwash-inspection.json";
    link.click();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  return (
    <main className="workspace">
      <div className="workspace-title">
        <h1>Inspect</h1>
        <p>Check text, documents, images, or videos for AI-related signals. Inspecting a file leaves the original file intact.</p>
        <Link href="/studio" className="mt-2 inline-flex text-sm font-medium text-success underline underline-offset-4">Humanize a draft instead →</Link>
      </div>
      <div className="workspace-grid">
        <Panel padding="md" className="workspace-panel flex flex-col gap-5">
          <Segmented<"text" | "file"> label="Input" value={input} disabled={isRunning}
            onChange={(value) => { if (!isRunning) setInput(value); }}
            options={[{ label: "Paste text", value: "text" }, { label: "Upload file", value: "file" }]} />
          {input === "text"
            ? <TextInput value={text} onChange={setText} disabled={isRunning} />
            : <><FileDropzone selectedFile={file} onSelectFile={setFile} extensions={INSPECT_EXTENSIONS} disabled={isRunning} />
                <p className="text-xs text-text-secondary">Documents, source code, JPG, PNG, WebP, MP4, and MOV.</p></>}
          <div className="flex flex-wrap items-center justify-between gap-3 border-t border-border pt-4">
            {input === "text" ? <Button variant="ghost" size="sm" onClick={() => setText(SAMPLE)} disabled={isRunning}>Use sample text</Button> : <span />}
            <Button variant="primary" onClick={inspect} disabled={!valid || isRunning} isLoading={isRunning}>Inspect {input === "text" ? "text" : "file"}</Button>
          </div>
        </Panel>
        <section ref={output} className="scroll-mt-4">
          <Panel padding="md" className="workspace-panel flex flex-col gap-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="font-semibold">Evidence report</h2>
              {report && <Button variant="secondary" size="sm" onClick={downloadReport}>Download JSON</Button>}
            </div>
            {status && <p role="status" className="text-sm text-text-secondary">{status}</p>}
            {error && <p role="alert" className="break-words rounded-lg bg-error-bg p-3 text-sm text-error">{error}</p>}
            {report && <InspectionReport report={report} />}
            {!status && !error && <p className="rounded-lg bg-surface-muted p-5 text-sm leading-relaxed text-text-secondary">Add text or a file to see the available signals and what they can tell you.</p>}
          </Panel>
        </section>
      </div>
    </main>
  );
}
