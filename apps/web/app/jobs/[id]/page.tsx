"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import { JobProgress } from "@/components/JobProgress";
import { RevealCard } from "@/components/RevealCard";
import { fetchJob } from "@/lib/api";
import type { JobDetails } from "@/lib/types";

export default function JobStatusPage() {
  const params = useParams<{ id: string }>();
  const jobId = params.id;
  const [job, setJob] = useState<JobDetails | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (typeof jobId !== "string" || !jobId) {
      return;
    }

    let cancelled = false;
    let timeoutId: ReturnType<typeof setTimeout> | undefined;

    async function poll(): Promise<void> {
      try {
        const latest = await fetchJob(jobId);
        if (cancelled) {
          return;
        }
        setJob(latest);
        setError(null);
        if (latest.status === "queued" || latest.status === "processing") {
          timeoutId = setTimeout(() => {
            void poll();
          }, 3000);
        }
      } catch (loadError) {
        if (!cancelled) {
          setError(loadError instanceof Error ? loadError.message : "Unable to fetch job status.");
        }
      }
    }

    void poll();

    return () => {
      cancelled = true;
      if (timeoutId) {
        clearTimeout(timeoutId);
      }
    };
  }, [jobId]);

  return (
    <RevealCard>
      <div className="row-split">
        <h1 className="page-title">Job status</h1>
        <Link className="fluent-btn fluent-btn-subtle" href="/jobs">
          Back to jobs
        </Link>
      </div>
      {error ? <p className="error-text">{error}</p> : null}
      {job ? <JobProgress job={job} /> : <p className="small-muted">Loading status...</p>}
      {job?.status === "completed" || job?.status === "partial_failed" ? (
        <Link className="fluent-btn fluent-btn-primary" href={`/results/${job.id}`}>
          Open results
        </Link>
      ) : null}
    </RevealCard>
  );
}
