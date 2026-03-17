import { apiConfig } from "@/lib/config";
import type { JobDetails, JobSummary, OcrResult } from "@/lib/types";

function toProgress(value: unknown): number {
  if (typeof value !== "number" || Number.isNaN(value)) {
    return 0;
  }
  return Math.max(0, Math.min(100, Math.round(value)));
}

function asJobSummary(raw: Record<string, unknown>): JobSummary {
  return {
    id: String(raw.id ?? ""),
    filename: String(raw.filename ?? "Unknown file"),
    status: (raw.status as JobSummary["status"]) ?? "queued",
    progress: toProgress(raw.progress),
    pageCount: typeof raw.page_count === "number" ? raw.page_count : 0,
    completedPages: typeof raw.completed_pages === "number" ? raw.completed_pages : 0,
    createdAt: typeof raw.created_at === "string" ? raw.created_at : undefined,
    updatedAt: typeof raw.updated_at === "string" ? raw.updated_at : undefined
  };
}

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${apiConfig.baseUrl}${path}`, {
    ...init,
    headers: {
      Accept: "application/json",
      ...(init?.headers ?? {})
    }
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Request failed with ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export async function createJob(file: File): Promise<JobSummary> {
  const payload = new FormData();
  payload.append("file", file);

  const raw = await requestJson<Record<string, unknown>>("/api/jobs", {
    method: "POST",
    body: payload
  });
  return asJobSummary(raw);
}

export async function fetchJobs(limit = 20): Promise<JobSummary[]> {
  const data = await requestJson<Array<Record<string, unknown>>>(`/api/jobs?limit=${limit}`);
  return data.map(asJobSummary);
}

export async function fetchJob(jobId: string): Promise<JobDetails> {
  const raw = await requestJson<Record<string, unknown>>(`/api/jobs/${jobId}`);
  const job = asJobSummary(raw);
  return {
    ...job,
    errorMessage: typeof raw.error_message === "string" ? raw.error_message : undefined
  };
}

export async function fetchResult(jobId: string): Promise<OcrResult> {
  const raw = await requestJson<Record<string, unknown>>(`/api/jobs/${jobId}/result`);
  const pages = Array.isArray(raw.pages)
    ? raw.pages.reduce<NonNullable<OcrResult["pages"]>>((items, page) => {
        if (typeof page !== "object" || page === null) {
          return items;
        }
        const record = page as Record<string, unknown>;
        items.push({
          pageNumber: typeof record.page_number === "number" ? record.page_number : 0,
          method: typeof record.method === "string" ? record.method : "unknown",
          text: typeof record.text === "string" ? record.text : "",
          qualityFlag: typeof record.quality_flag === "string" ? record.quality_flag : undefined,
          errorMessage: typeof record.error_message === "string" ? record.error_message : undefined
        });
        return items;
      }, [])
    : undefined;

  return {
    jobId,
    text: typeof raw.text === "string" ? raw.text : "",
    pages
  };
}
