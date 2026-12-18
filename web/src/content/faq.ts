export interface FaqItem {
  question: string;
  answer: string;
}

export const FAQ_ITEMS: FaqItem[] = [
  {
    question: "What does Ghostwash do?",
    answer: "Ghostwash refines writing and code comments using rules or an optional local rewriting model. The Inspect workspace reports writing patterns, signed credentials, and local model signals.",
  },
  {
    question: "Is my text stored or logged?",
    answer: "Uploaded files are deleted after processing. Job results and generated files expire through periodic cleanup after the configured retention period, which defaults to 24 hours. Restarting clears the in-memory job list.",
  },
  {
    question: "Which file formats are supported?",
    answer: "Humanize supports text, Markdown, Word, PDF, Excel XLSX, and common source files. Scanned pages need Tesseract and its language data. Inspect also supports JPG, PNG, WebP, MP4, and MOV. PDF exports rebuild the document layout.",
  },
  {
    question: "What are the input limits?",
    answer: "Files are limited to 20 MB. Pasted text is limited to 200,000 characters per job.",
  },
  {
    question: "Does it work in languages other than English?",
    answer: "The phrase patterns and style flag rules are English-focused. Text in other languages can still be processed, but flag detection is tailored to English.",
  },
  {
    question: "Is the output always accurate?",
    answer: "All rewrites are suggestions. You must always review meaning, nuance, and factual accuracy before using the refined text. Results can differ from any external checker.",
  },
  {
    question: "What can an inspection result tell me?",
    answer: "Style flags measure patterns in writing. Local classifiers report directional signals for sampled text or frames and can return inconclusive. Content Credentials report signed declarations and the credential’s validation state. Use the underlying evidence when interpreting results.",
  },
  {
    question: "Do I need an account to use Ghostwash?",
    answer: "No. Ghostwash requires no registration, no database, no advertising, and no analytics.",
  },
  {
    question: "How does Rules mode differ from Rules + ML?",
    answer: "Rules mode applies deterministic phrase adjustments and removes invisible formatting characters. Rules + ML adds local neural rewriting running on the same machine.",
  },
  {
    question: "Why is the first ML run slower?",
    answer: "The local language model weights must be loaded into memory on initial startup. Subsequent runs process without reload latency.",
  },
  {
    question: "Does Ghostwash send text to third-party AI APIs?",
    answer: "No. All rule evaluation and model inferences happen entirely on the local Ghostwash server. Nothing is transmitted to external AI providers.",
  },
  {
    question: "How are custom style samples handled?",
    answer: "Saved style samples are stored on the server until the server operator manually removes them. There is no automated in-app deletion button for saved styles.",
  },
];
