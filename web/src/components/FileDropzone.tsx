"use client";

import { useId, useState } from "react";
import { Button } from "./ui/Button";
import { MAX_FILE_SIZE_BYTES, REWRITE_EXTENSIONS, fileExtension } from "../lib/site";

interface FileDropzoneProps {
  selectedFile: File | null;
  onSelectFile: (file: File | null) => void;
  extensions?: readonly string[];
  disabled?: boolean;
}

export function FileDropzone({
  selectedFile, onSelectFile, extensions = REWRITE_EXTENSIONS, disabled = false,
}: FileDropzoneProps) {
  const inputId = useId();
  const [error, setError] = useState("");
  const [dragging, setDragging] = useState(false);

  function choose(file?: File) {
    if (!file || disabled) return;
    if (!extensions.includes(fileExtension(file.name))) {
      setError("This file format isn’t supported here.");
    } else if (file.size > MAX_FILE_SIZE_BYTES || file.size === 0) {
      setError(file.size ? "Choose a file smaller than 20 MB." : "This file is empty.");
    } else {
      setError("");
      onSelectFile(file);
    }
  }

  if (selectedFile) {
    return (
      <div className="flex min-w-0 items-center gap-3 rounded-lg border border-border bg-surface-muted p-3">
        <div className="min-w-0 flex-1">
          <p className="break-all text-sm font-medium">{selectedFile.name}</p>
          <p className="text-xs text-text-secondary">{(selectedFile.size / 1024).toFixed(1)} KB</p>
        </div>
        <Button variant="ghost" size="sm" disabled={disabled} onClick={() => onSelectFile(null)}>Remove file</Button>
      </div>
    );
  }

  return (
    <div className="grid gap-2">
      <div className={`relative grid min-h-39 place-items-center rounded-lg border border-dashed px-4 py-7 text-center focus-within:ring-2 focus-within:ring-focus ${dragging ? "border-focus bg-success-bg" : "border-border bg-surface-muted"}`}
        onDragOver={(event) => { event.preventDefault(); if (!disabled) setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={(event) => { event.preventDefault(); setDragging(false); choose(event.dataTransfer.files[0]); }}>
        <input id={inputId} type="file" className="sr-only" accept={extensions.join(",")} disabled={disabled}
          onChange={(event) => { choose(event.target.files?.[0]); event.target.value = ""; }} />
        <label htmlFor={inputId} className="cursor-pointer">
          <span aria-hidden="true" className="mb-2 block text-lg text-success">↑</span>
          <span className="block text-sm font-semibold">Choose a file</span>
          <span className="mt-1 block text-xs text-text-secondary">or drop it here · 20 MB max</span>
        </label>
      </div>
      {error && <p className="text-xs text-error" role="alert">{error}</p>}
    </div>
  );
}
