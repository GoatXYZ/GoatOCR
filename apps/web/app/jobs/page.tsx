"use client";

import { useEffect, useState } from "react";
import { RecentJobs } from "@/components/RecentJobs";
import { RevealCard } from "@/components/RevealCard";
import { fetchJobs } from "@/lib/api";
import type { JobSummary } from "@/lib/types";

export default function JobsPage() {
  const [jobs, setJobs] = useState<JobSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadJobs(): Promise<void> {
    setLoading(true);
    setError(null);
    try {
      const response = await fetchJobs();
      setJobs(response);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Failed to load jobs.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadJobs();
  }, []);

  return (
    <RevealCard>
      <div className="row-split">
        <div>
          <h1 className="page-title">Recent jobs</h1>
          <p className="page-subtitle">Track progress and open OCR output.</p>
        </div>
        <button className="fluent-btn fluent-btn-outline" onClick={() => void loadJobs()} type="button">
          Refresh
        </button>
      </div>
      {loading ? <p className="small-muted">Loading jobs...</p> : null}
      {error ? <p className="error-text">{error}</p> : null}
      {!loading && !error ? <RecentJobs jobs={jobs} /> : null}
    </RevealCard>
  );
}
