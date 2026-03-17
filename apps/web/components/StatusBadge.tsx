import type { JobState } from "@/lib/types";

interface StatusBadgeProps {
  status: JobState;
}

export function StatusBadge({ status }: StatusBadgeProps) {
  return (
    <span className={`status-badge status-${status}`}>
      {status.replace("_", " ")}
    </span>
  );
}
