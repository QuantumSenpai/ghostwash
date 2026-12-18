import type { Inspection } from "../lib/types";

const credentialLabels: Record<string, string> = {
  ai_claim: "AI use declared",
  no_ai_claim: "No AI declaration in the credential",
  no_credentials: "No embedded credential found",
  unverified: "Credential could not be verified",
  unavailable: "Credential verifier unavailable",
  unsupported: "Credential format unsupported",
};
const modelLabels: Record<string, string> = {
  synthetic_leaning: "Leans synthetic",
  camera_leaning: "Leans toward camera imagery",
  inconclusive: "Inconclusive",
  ai_leaning: "Writing leans AI-generated",
  human_leaning: "Writing leans human-written",
};

export function InspectionReport({ report }: { report: Inspection }) {
  const { analysis, c2pa, model_signal: model, writing_model: writing } = report;

  return (
    <div className="grid gap-4">
      {analysis && (
        <section className="grid gap-3 rounded-lg border border-border p-4">
          <h3 className="text-sm font-semibold">Text signals</h3>
          {!!report.pdf_pages?.ocr_pages.length && <p className="text-xs text-text-secondary">OCR pages · {report.pdf_pages.ocr_pages.join(", ")}</p>}
          {!!report.pdf_pages?.unreadable_pages.length && <p className="text-xs text-warning">Unreadable scan pages · {report.pdf_pages.unreadable_pages.join(", ")}</p>}
          {report.text_status === "no_readable_text" ? (
            <p className="text-sm text-text-secondary">No readable text was found.</p>
          ) : (
            <>
              <div className="grid grid-cols-2 gap-2">
                <div className="rounded-md bg-surface-muted p-3"><strong className="block text-xl tabular-nums">{analysis.style_score.toFixed(2)}</strong><span className="text-xs text-text-secondary">Style score</span></div>
                <div className="rounded-md bg-surface-muted p-3"><strong className="block text-xl tabular-nums">{analysis.invisible_count}</strong><span className="text-xs text-text-secondary">Invisible characters</span></div>
              </div>
              <p className="text-xs leading-relaxed text-text-secondary">Style scores count patterns per 100 words. Authorship remains inconclusive from these signals alone.</p>
              {analysis.self_attributions.length > 0 && (
                <p className="break-words text-sm"><strong>Explicit AI mentions</strong> · {analysis.self_attributions.map(({ phrase }) => phrase).join(", ")}</p>
              )}
              {analysis.style_flags.length > 0 && (
                <ul aria-label="Top style flags" className="flex flex-wrap gap-2">
                  {analysis.style_flags.slice(0, 8).map(({ text, count }) => (
                    <li key={text} className="break-all rounded-md bg-surface-muted px-2 py-1 text-xs">{text} · {count}</li>
                  ))}
                </ul>
              )}
            </>
          )}
        </section>
      )}
      {writing && (
        <section className="grid gap-2 rounded-lg border border-border p-4">
          <h3 className="text-sm font-semibold">Writing model signal</h3>
          {writing.status === "scored" ? (
            <>
              <p className="text-sm">{modelLabels[writing.verdict || ""] || "Inconclusive"}</p>
              <ul className="grid gap-1 text-xs font-mono">{writing.segments?.map((segment) => (
                <li key={segment.index}>Segment {segment.index} · {segment.score.toFixed(2)} / 1</li>
              ))}</ul>
              <p className="text-xs leading-relaxed text-text-secondary">{writing.model} evaluated {writing.segments?.length} of {writing.total_segments} segments. English prose only. Higher values lean AI-generated.</p>
            </>
          ) : <p className="text-sm text-text-secondary">{writing.reason || "The writing model could not score this text."}</p>}
        </section>
      )}
      {c2pa && (
        <section className="grid gap-2 rounded-lg border border-border p-4">
          <h3 className="text-sm font-semibold">Content Credentials</h3>
          <p className="text-sm">{credentialLabels[c2pa.status] || "Credential result unavailable"}</p>
          {c2pa.validation && <p className="text-xs text-text-secondary">Signature validation · {c2pa.validation}</p>}
          {c2pa.reason && <p className="text-xs text-text-secondary">{c2pa.reason}</p>}
          {c2pa.evidence?.map((item, index) => (
            <p className="text-xs text-text-secondary" key={index}>Claim · AI {item.ai_use}{item.action ? ` · ${item.action}` : ""}</p>
          ))}
          <p className="text-xs text-text-secondary">Credentials cover the signed claims embedded in this file. An absent AI claim leaves origin unknown.</p>
        </section>
      )}
      {model && (
        <section className="grid gap-2 rounded-lg border border-border p-4">
          <h3 className="text-sm font-semibold">{report.format === "video" ? "Sampled video frames" : "Image model signal"}</h3>
          {model.status === "scored" ? (
            <>
              <p className="text-sm">{modelLabels[model.verdict || ""] || "Inconclusive"}
                {model.score !== undefined && <span className="ml-2 font-mono">{model.score.toFixed(2)} / 1</span>}</p>
              {model.frames && <ul className="grid gap-1 text-xs font-mono">{model.frames.map((frame) =>
                <li key={frame.time}>{frame.time.toFixed(2)} s · {frame.score.toFixed(2)} / 1</li>)}</ul>}
              <p className="text-xs leading-relaxed text-text-secondary">{model.model}. Higher values lean synthetic. The score is an uncalibrated model output{model.frames ? " based only on sampled frames" : ""}.</p>
            </>
          ) : <p className="text-sm text-text-secondary">{model.reason || "The model could not inspect this file."}</p>}
        </section>
      )}
    </div>
  );
}
