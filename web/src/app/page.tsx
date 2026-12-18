import Link from "next/link";
import { HeroDemo } from "../components/HeroDemo";

export default function HomePage() {
  return (
    <main id="main-content">
      <section className="landing-hero">
        <div className="landing-width landing-intro">
          <div className="landing-copy">
            <p className="landing-kicker"><span aria-hidden="true" /> Local editing and inspection</p>
            <h1>Make it read <em>like you.</em></h1>
            <p className="landing-description">
              Refine drafts, documents, spreadsheets, and code comments. Inspect text and media for AI signals with the evidence in view.
            </p>
            <div className="landing-actions">
              <Link className="landing-action landing-primary" href="/studio">
                Open Humanizer <span aria-hidden="true">↗</span>
              </Link>
              <Link className="landing-action landing-secondary" href="/inspect">
                Inspect a file <span aria-hidden="true">→</span>
              </Link>
            </div>
          </div>
          <HeroDemo />
        </div>
      </section>
      <section id="how-it-works" className="landing-workflow">
        <div className="landing-width">
          <h2>Choose what you want to do.</h2>
          <div className="landing-tools">
            <Link href="/studio">
              <span className="landing-tool-icon" aria-hidden="true">Aa</span>
              <div>
                <h3>Humanize</h3>
                <p>See what changed, then download the revised text, PDF, Word file, Excel workbook, or source file.</p>
              </div>
              <span className="landing-tool-arrow" aria-hidden="true">→</span>
            </Link>
            <Link href="/inspect">
              <span className="landing-tool-icon" aria-hidden="true">◎</span>
              <div>
                <h3>Inspect</h3>
                <p>Review writing signals, signed credentials, and local model signals for images and video frames.</p>
              </div>
              <span className="landing-tool-arrow" aria-hidden="true">→</span>
            </Link>
          </div>
        </div>
      </section>
    </main>
  );
}
