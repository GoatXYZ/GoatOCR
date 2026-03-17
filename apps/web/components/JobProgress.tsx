import { StatusBadge } from "@/components/StatusBadge";
import type { JobDetails } from "@/lib/types";

interface JobProgressProps {
  job: JobDetails;
}

export function JobProgress({ job }: JobProgressProps) {
  return (
    <section className="stack-md">
      <div className="row-split">
        <h2 className="section-title">Job {job.id}</h2>
        <StatusBadge status={job.status} />
      </div>
      <div className="progress-track" aria-label="OCR progress">
        <div className="progress-fill" style={{ width: `${job.progress}%` }} />
      </div>
      <div className="small-muted">{job.progress}% complete</div>
      <div className="small-muted">
        {job.completedPages} / {job.pageCount} pages processed
      </div>
      {job.errorMessage ? <div className="error-text">{job.errorMessage}</div> : null}
    </section>
  );
}
