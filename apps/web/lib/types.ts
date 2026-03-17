export type JobState = "queued" | "processing" | "completed" | "partial_failed" | "failed";

export interface JobSummary {
  id: string;
  filename: string;
  status: JobState;
  progress: number;
  pageCount: number;
  completedPages: number;
  createdAt?: string;
  updatedAt?: string;
}

export interface JobDetails extends JobSummary {
  errorMessage?: string;
}

export interface OcrResult {
  jobId: string;
  text: string;
  pages?: Array<{
    pageNumber: number;
    method: string;
    text: string;
    qualityFlag?: string;
    errorMessage?: string;
  }>;
}
