"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { ResultView } from "@/components/ResultView";
import { RevealCard } from "@/components/RevealCard";
import { getDownloadUrl } from "@/lib/config";
import { fetchResult } from "@/lib/api";
import type { OcrResult } from "@/lib/types";

export default function ResultsPage() {
  const params = useParams<{ id: string }>();
  const jobId = params.id;
  const [result, setResult] = useState<OcrResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (typeof jobId !== "string" || !jobId) {
      return;
    }

    async function loadResult(): Promise<void> {
      setLoading(true);
      setError(null);
      try {
        const data = await fetchResult(jobId);
        setResult(data);
      } catch (loadError) {
        setError(loadError instanceof Error ? loadError.message : "Unable to load OCR results.");
      } finally {
        setLoading(false);
      }
    }

    void loadResult();
  }, [jobId]);

  return (
    <RevealCard>
      <div className="row-split">
        <h1 className="page-title">Results</h1>
        <div className="row-gap">
          <Link className="fluent-btn fluent-btn-subtle" href={`/jobs/${jobId}`}>
            Back to status
          </Link>
          <a className="fluent-btn fluent-btn-primary" href={getDownloadUrl(jobId)}>
            Download text
          </a>
        </div>
      </div>
      {loading ? <p className="small-muted">Loading OCR output...</p> : null}
      {error ? <p className="error-text">{error}</p> : null}
      {!loading && !error && result ? <ResultView result={result} /> : null}
    </RevealCard>
  );
}
