import Link from "next/link";
import { StatusBadge } from "@/components/StatusBadge";
import type { JobSummary } from "@/lib/types";

interface RecentJobsProps {
  jobs: JobSummary[];
}

export function RecentJobs({ jobs }: RecentJobsProps) {
  if (jobs.length === 0) {
    return <p className="small-muted">No jobs yet.</p>;
  }

  return (
    <ul className="jobs-list">
      {jobs.map((job) => (
        <li className="job-item" key={job.id}>
          <div>
            <div className="job-filename">{job.filename}</div>
            <div className="small-muted">{job.progress}% complete</div>
          </div>
          <div className="job-actions">
            <StatusBadge status={job.status} />
            <Link className="text-link" href={`/jobs/${job.id}`}>
              Status
            </Link>
            <Link className="text-link" href={`/results/${job.id}`}>
              Results
            </Link>
          </div>
        </li>
      ))}
    </ul>
  );
}
