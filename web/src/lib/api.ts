import {
  HealthResponse,
  JobOut,
  JobStatusResponse,
  ModelInfo,
  Mode,
  OutFormat,
  Scope,
  SSEEvent,
  StylesResponse,
  Strength,
} from "./types";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "";

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let detail = "";
    try {
      const data = await res.json();
      if (typeof data?.detail === "string") {
        detail = data.detail;
      } else if (Array.isArray(data?.detail) && data.detail[0]?.msg) {
        detail = data.detail[0].msg;
      }
    } catch {
      detail = await res.text().catch(() => "");
    }
    if (res.status === 413) throw new Error(detail || "The uploaded content exceeds the size limit.");
    if (res.status === 415) throw new Error(detail || "Unsupported file format.");
    if (res.status === 422) throw new Error(detail || "Invalid input or parameters.");
    if (res.status === 404) throw new Error(detail || "Requested resource was not found.");
    throw new Error(detail || `Request failed with status ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export async function getModels(signal?: AbortSignal): Promise<ModelInfo[]> {
  const res = await fetch(`${BASE_URL}/api/models`, { signal });
  return handleResponse<ModelInfo[]>(res);
}

export async function createJob(params: {
  file?: File;
  text?: string;
  mode?: Mode;
  strength?: Strength;
  operation?: "refine" | "inspect";
  scope?: Scope;
  style?: string;
  model?: string;
  out_format?: OutFormat;
}, signal?: AbortSignal): Promise<JobOut> {
  const formData = new FormData();
  if (params.file) {
    formData.append("file", params.file);
  } else if (params.text !== undefined) {
    formData.append("text", params.text);
  }
  if (params.mode) formData.append("mode", params.mode);
  if (params.strength) formData.append("strength", params.strength);
  if (params.operation) formData.append("operation", params.operation);
  if (params.scope) formData.append("scope", params.scope);
  if (params.style) formData.append("style", params.style);
  if (params.model) formData.append("model", params.model);
  if (params.out_format) formData.append("out_format", params.out_format);

  const res = await fetch(`${BASE_URL}/api/jobs`, {
    method: "POST",
    body: formData,
    signal,
  });
  return handleResponse<JobOut>(res);
}

export async function getJob(id: string, signal?: AbortSignal): Promise<JobStatusResponse> {
  const res = await fetch(`${BASE_URL}/api/jobs/${encodeURIComponent(id)}`, { signal });
  return handleResponse<JobStatusResponse>(res);
}

export async function waitForJob(
  id: string,
  onProgress?: (job: JobStatusResponse) => void,
  signal?: AbortSignal,
): Promise<JobStatusResponse> {
  for (;;) {
    const job = await getJob(id, signal);
    onProgress?.(job);
    if (job.status === "done" || job.status === "error") return job;
    await new Promise((resolve) => setTimeout(resolve, 550));
    signal?.throwIfAborted();
  }
}

export function subscribeJobEvents(
  id: string,
  onEvent: (event: SSEEvent) => void,
  onError?: (err: Event) => void
): () => void {
  const es = new EventSource(`${BASE_URL}/api/jobs/${encodeURIComponent(id)}/events`);
  es.onmessage = (msg) => {
    try {
      const data: SSEEvent = JSON.parse(msg.data);
      onEvent(data);
      if (data.status === "done" || data.status === "error") {
        es.close();
      }
    } catch {}
  };
  es.onerror = (e) => {
    es.close();
    if (onError) onError(e);
  };
  return () => es.close();
}

export function getDownloadUrl(id: string, format?: OutFormat): string {
  const path = `${BASE_URL}/api/jobs/${encodeURIComponent(id)}/download`;
  return format && format !== "same" ? `${path}?format=${encodeURIComponent(format)}` : path;
}

export async function getStyles(signal?: AbortSignal): Promise<StylesResponse> {
  const res = await fetch(`${BASE_URL}/api/styles`, { signal });
  return handleResponse<StylesResponse>(res);
}

export async function createStyle(
  name: string,
  text: string,
  signal?: AbortSignal
): Promise<{ ok: boolean }> {
  const res = await fetch(`${BASE_URL}/api/style`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, text }),
    signal,
  });
  return handleResponse<{ ok: boolean }>(res);
}

export async function getHealth(signal?: AbortSignal): Promise<HealthResponse> {
  const res = await fetch(`${BASE_URL}/api/health`, { signal });
  return handleResponse<HealthResponse>(res);
}

export async function triggerWarmup(model?: string, signal?: AbortSignal): Promise<{ status: string }> {
  const url = model
    ? `${BASE_URL}/api/warmup?model=${encodeURIComponent(model)}`
    : `${BASE_URL}/api/warmup`;
  const res = await fetch(url, { method: "POST", signal });
  return handleResponse<{ status: string }>(res);
}
