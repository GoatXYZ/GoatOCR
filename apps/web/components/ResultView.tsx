import type { OcrResult } from "@/lib/types";

interface ResultViewProps {
  result: OcrResult;
}

export function ResultView({ result }: ResultViewProps) {
  if (!result.text && (!result.pages || result.pages.length === 0)) {
    return <p className="small-muted">No OCR output is available yet.</p>;
  }

  return (
    <section className="stack-md">
      <h2 className="section-title">Extracted text</h2>
      {result.pages && result.pages.length > 0 ? (
        <div className="stack-md">
          {result.pages.map((page) => (
            <article className="result-page" key={page.pageNumber}>
              <div className="small-muted">
                Page {page.pageNumber} · {page.method}
              </div>
              {page.errorMessage ? <div className="error-text">{page.errorMessage}</div> : null}
              <pre className="result-text">{page.text}</pre>
            </article>
          ))}
        </div>
      ) : (
        <pre className="result-text">{result.text}</pre>
      )}
    </section>
  );
}
