const DEFAULT_API_URL = "";

export function getApiBaseUrl(): string {
  const rawValue = process.env.NEXT_PUBLIC_API_BASE_URL;
  const raw = rawValue && rawValue.trim().length > 0 ? rawValue : DEFAULT_API_URL;
  return raw.replace(/\/+$/, "");
}

export function getDownloadUrl(jobId: string): string {
  return `${getApiBaseUrl()}/api/jobs/${jobId}/download.txt`;
}

export const apiConfig = {
  baseUrl: getApiBaseUrl()
};
