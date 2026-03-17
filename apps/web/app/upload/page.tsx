"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { RecentJobs } from "@/components/RecentJobs";
import { RevealCard } from "@/components/RevealCard";
import { UploadForm } from "@/components/UploadForm";
import { createJob, fetchJobs } from "@/lib/api";
import type { JobSummary } from "@/lib/types";

export default function UploadPage() {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [newJob, setNewJob] = useState<JobSummary | null>(null);
  const [recentJobs, setRecentJobs] = useState<JobSummary[]>([]);

  useEffect(() => {
    void fetchJobs()
      .then(setRecentJobs)
      .catch(() => undefined);
  }, []);

  async function onUpload(file: File): Promise<void> {
    setBusy(true);
    setError(null);
    try {
      const job = await createJob(file);
      setNewJob(job);
      setRecentJobs((current) => [job, ...current.filter((item) => item.id !== job.id)].slice(0, 10));
    } catch (uploadError) {
      setError(uploadError instanceof Error ? uploadError.message : "Upload failed.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="page-grid">
      <RevealCard>
        <h1 className="page-title">Upload</h1>
        <p className="page-subtitle">Send one PDF to the OCR queue and track the job page by page.</p>
        <UploadForm busy={busy} onUpload={onUpload} />
        {error ? <p className="error-text">{error}</p> : null}
      </RevealCard>

      <RevealCard>
        <h2 className="section-title">Latest job</h2>
        {newJob ? (
          <div className="stack-md">
            <div className="small-muted">{newJob.filename}</div>
            <div className="small-muted">
              Status: {newJob.status} · {newJob.completedPages} / {newJob.pageCount} pages
            </div>
            <div className="row-gap">
              <Link className="fluent-btn fluent-btn-outline" href={`/jobs/${newJob.id}`}>
                Track status
              </Link>
              <Link className="fluent-btn fluent-btn-subtle" href={`/results/${newJob.id}`}>
                View results
              </Link>
            </div>
          </div>
        ) : (
          <p className="small-muted">No job submitted in this session yet.</p>
        )}
        <div className="stack-md">
          <h2 className="section-title">Recent queue</h2>
          <RecentJobs jobs={recentJobs} />
        </div>
      </RevealCard>
    </div>
  );
}
