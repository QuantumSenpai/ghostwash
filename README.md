# Ghostwash

Ghostwash is a self-hosted workspace for refining writing and inspecting files for AI-related evidence.

## Start both apps

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
pnpm --dir web install
make detectors
make dev
```

Open [Ghostwash Studio](http://localhost:3000). The Next.js server forwards browser requests to FastAPI on port 8000. Set `GHOSTWASH_API_URL` on the frontend server if the API runs at another address.

`make detectors` downloads two pinned model sets totaling about 59 MB. Ghostwash verifies their SHA-256 checksums and loads them locally. Use `make media-model` or `make text-model` to install one set. Rules, writing-pattern inspection, and embedded credential checks still work without the learned models.

Install [FFmpeg](https://ffmpeg.org/download.html) for video frame sampling and [Tesseract](https://tesseract-ocr.github.io/tessdoc/Installation.html) with the appropriate language data for scanned PDFs. The default OCR language is English. Set `GHOSTWASH_OCR_LANGUAGE` to select another installed language. Rules mode requires no rewriting model. On Apple Silicon, the default ML backend uses MLX. To use a local Ollama server, set `HUMANIZER_BACKEND=ollama` and `HUMANIZER_OLLAMA_MODEL`.

## Formats

| Input | Humanize | Inspect |
| --- | --- | --- |
| Pasted text, TXT, Markdown | Rules or local ML | Writing patterns, tracked invisible characters, explicit AI mentions, and the local English writing classifier |
| DOCX | Edit editable paragraphs and tables, preserving formatting where possible | Extracted writing and embedded C2PA |
| PDF or PDF/X input | Extract text, use OCR where available, and export a newly laid-out PDF | Extracted writing, OCR coverage, and embedded C2PA |
| Excel XLSX | Edit plain text cells on visible sheets, preserving formulas, numbers, styles, hyperlinks, and rich text cells | Extracted writing and embedded C2PA |
| Python, JavaScript, TypeScript, Java, Go, Rust, C, C++, C#, Swift, Kotlin, Ruby, shell, PHP | Edit standalone line comments and remove exact generator banners | Comment-level writing patterns and explicit AI mentions |
| JPEG, PNG, WebP, MP4, MOV | — | Embedded C2PA, image classification, and timestamped model results on sampled video frames |

Code editing preserves executable source. Rewritten Excel files support ordinary workbooks. Excel shapes or other unsupported workbook features may be lost when a workbook is reserialized. PDF exports rebuild the layout. A PDF/X input produces a regular PDF, without a conformance claim.

## Interpret results

The Humanizer presents editorial style scores per 100 words, changed sections, and counts of tracked invisible characters removed. Those scores measure matching phrase patterns. The app can remove exact generator banners in eligible source comments and tracked formatting characters in editable text.

Inspect reports the signed claim and trust status separately from model output. The English writing classifier scores sampled prose segments and can return inconclusive. The image classifier produces a directional signal. For video, it samples two or three frames and requires agreement for a directional verdict. Absent credentials leave provenance unknown. Statistical scores and text patterns cannot establish authorship, determine the percentage of content written by AI, or certify clearance of a proprietary watermark. The media workflow inspects rather than modifies pixels or frames.

- Image model and publisher evaluation. [GPTTrace model card](https://huggingface.co/nakas/gpttrace-cf-vit-ft-v1)
- English writing model and publisher evaluation. [ColdVoice model card](https://huggingface.co/Coldstack/coldvoice-check-browser-v2)
- Credential validation and limitations of synthetic-content detection. [C2PA Python](https://github.com/contentauth/c2pa-python) · [NIST synthetic content report](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-4.pdf)

## CLI and checks

```sh
python -m core.cli --inspect samples/ai_article.pdf
python -m core.cli --inspect path/to/video.mp4
python -m core.cli path/to/workbook.xlsx --json
python -m core.cli path/to/module.ts -o /tmp/refined.ts
python -m eval.run_eval --rules-only --json samples/ai_sounding.txt samples/ai_report.docx
python -m pip install pytest
make test
pnpm --dir web build
```

The evaluation command saves outputs, before-and-after editorial signals, changed sections, and processing time. Omit `--rules-only` to compare rules and ML. Add `--scope all` to include unflagged prose in the ML pass. The command reports individual failures and exits nonzero if any requested case fails.
