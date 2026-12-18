"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { FileDropzone } from "../../components/FileDropzone";
import { ModeToggle } from "../../components/ModeToggle";
import { OutputPanel } from "../../components/OutputPanel";
import { StudioControls } from "../../components/StudioControls";
import { TextInput } from "../../components/TextInput";
import { Panel } from "../../components/ui/Panel";
import { Segmented } from "../../components/ui/Segmented";
import { createJob, getHealth, getModels, getStyles, waitForJob } from "../../lib/api";
import { CODE_EXTENSIONS, fileExtension, MAX_CHARACTERS } from "../../lib/site";
import { HealthResponse, ModelInfo } from "../../lib/types";
import { useJobStore } from "../../store/useJobStore";

export default function StudioPage() {
  const store = useJobStore();
  const [input, setInput] = useState<"text" | "file">(store.selectedFile ? "file" : "text");
  const [styles, setStyles] = useState<string[]>([]);
  const [models, setModels] = useState<ModelInfo[]>([]);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [progress, setProgress] = useState(0);
  const request = useRef<AbortController | null>(null);
  const output = useRef<HTMLElement>(null);

  useEffect(() => {
    const config = new AbortController();
    getHealth(config.signal).then(setHealth).catch(() => {});
    getStyles(config.signal).then(({ styles }) => setStyles(styles)).catch(() => {});
    getModels(config.signal).then(setModels).catch(() => {});
    return () => {
      config.abort();
      if (request.current) {
        request.current.abort();
        useJobStore.getState().setIsSubmitting(false);
      }
    };
  }, []);

  const file = input === "file" ? store.selectedFile : null;
  const extension = file ? fileExtension(file.name) : "";
  const isCode = CODE_EXTENSIONS.includes(extension);
  const sameFormat = isCode || extension === ".xlsx";
  const mode = isCode ? "rules" : store.mode;
  const availableModels = health?.backend === "ollama" ? [] : models;
  const model = store.model || availableModels.find((item) => item.default && item.installed)?.key
    || availableModels.find((item) => item.installed)?.key || "";
  const modelLoaded = model ? !!availableModels.find((item) => item.key === model && item.loaded) : !!health?.model_loaded;
  const canSubmit = input === "file" ? !!file : Boolean(store.inputText.trim()) && store.inputText.length <= MAX_CHARACTERS;

  async function refine() {
    if (!canSubmit || request.current) return;
    const controller = new AbortController();
    request.current = controller;
    store.setIsSubmitting(true);
    store.setError(null);
    store.setActiveJob(null);
    setProgress(0);
    if (window.matchMedia("(max-width: 640px)").matches) output.current?.scrollIntoView({ block: "start" });

    try {
      const job = await createJob({
        file: file || undefined,
        text: input === "text" ? store.inputText : undefined,
        mode,
        strength: store.strength,
        scope: store.scope,
        style: mode === "ml" ? store.style : undefined,
        model: mode === "ml" && availableModels.length > 0 ? model || undefined : undefined,
        out_format: file && !sameFormat ? store.outFormat : "same",
      }, controller.signal);
      store.setCurrentJobId(job.id);
      const result = await waitForJob(job.id, (state) => setProgress(state.progress), controller.signal);
      store.setActiveJob(result);
    } catch (err) {
      if (!controller.signal.aborted) store.setError(err instanceof Error ? err.message : "The job could not be completed.");
    } finally {
      request.current = null;
      if (!controller.signal.aborted) store.setIsSubmitting(false);
    }
  }

  return (
    <main className="workspace">
      <div className="workspace-title">
        <h1>Humanize</h1>
        <p>Refine the wording, review the changes, and export a new copy.</p>
        <Link href="/inspect" className="mt-2 inline-flex text-sm font-medium text-success underline underline-offset-4">Inspect for AI signals instead →</Link>
      </div>
      <div className="workspace-grid">
        <Panel padding="md" className="workspace-panel flex flex-col gap-5">
          <Segmented<"text" | "file"> label="Input" value={input} disabled={store.isSubmitting}
            onChange={(value) => { if (!store.isSubmitting) setInput(value); }}
            options={[{ label: "Paste text", value: "text" }, { label: "Upload file", value: "file" }]} />
          {input === "text"
            ? <TextInput value={store.inputText} onChange={store.setInputText} disabled={store.isSubmitting} />
            : <><FileDropzone selectedFile={file} onSelectFile={store.setSelectedFile} disabled={store.isSubmitting} />
                <p className="text-xs text-text-secondary">Text, Markdown, Word, PDF, Excel, and source code.</p></>}
          {isCode ? <p className="rounded-lg bg-surface-muted p-3 text-sm text-text-secondary">Rules refine standalone source comments. The executable code is preserved.</p> : (
            <ModeToggle mode={mode} onModeChange={store.setMode} scope={store.scope} onScopeChange={store.setScope}
              strength={store.strength} onStrengthChange={store.setStrength} model={model} models={availableModels}
              onModelChange={store.setModel} modelLoaded={modelLoaded} disabled={store.isSubmitting} />
          )}
          <StudioControls styles={mode === "ml" ? styles : []} selectedStyle={store.style} onStyleChange={store.setStyle}
            outFormat={store.outFormat} onOutFormatChange={store.setOutFormat} isFileJob={input === "file" && !sameFormat}
            canSubmit={canSubmit} isSubmitting={store.isSubmitting} onSubmit={refine} />
        </Panel>
        <section ref={output} aria-label="Humanizer output" aria-busy={store.isSubmitting} className="workspace-panel scroll-mt-4">
          <Panel padding="md">
            <OutputPanel job={store.activeJob} isRunning={store.isSubmitting} progress={progress}
              error={store.error} inputText={input === "text" ? store.inputText : undefined} onRetry={refine} />
          </Panel>
        </section>
      </div>
    </main>
  );
}
