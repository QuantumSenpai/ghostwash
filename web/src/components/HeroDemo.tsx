"use client";

import { useState } from "react";

const views = ["Original", "Refined", "Inspection"] as const;
type View = (typeof views)[number];

export function HeroDemo() {
  const [view, setView] = useState<View>("Refined");

  return (
    <div className="hero-demo" aria-label="Interactive Ghostwash example">
      <div className="hero-demo-top">
        <span className="hero-demo-file"><span aria-hidden="true">▤</span> field-notes.txt</span>
        <span className="hero-demo-sample">Sample file</span>
      </div>
      <div className="hero-demo-inner">
        <div className="hero-demo-selector" role="group" aria-label="Sample view">
          {views.map((item) => (
            <button key={item} type="button" aria-pressed={view === item} onClick={() => setView(item)}>
              {item}
            </button>
          ))}
        </div>
        <div className="hero-demo-content" aria-live="polite">
          {view === "Original" && (
            <p>Moreover, we can leverage this <mark>robust</mark> tool to <mark>streamline</mark> the process.</p>
          )}
          {view === "Refined" && (
            <p>We can leverage this <ins>solid</ins> tool to <ins>simplify</ins> the process.</p>
          )}
          {view === "Inspection" && (
            <dl className="hero-demo-evidence">
              <div><dt>Style score</dt><dd>31.82 → 15.00</dd></div>
              <div><dt>Tracked invisible characters</dt><dd>0</dd></div>
              <div><dt>AI authorship</dt><dd>Inconclusive</dd></div>
            </dl>
          )}
        </div>
      </div>
      <div className="hero-demo-bottom"><span><i /> Rules engine</span><span>1 section changed</span></div>
    </div>
  );
}
