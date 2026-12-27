export class ApiFailure extends Error {
  status: number;
  details: string[];
  constructor(status: number, message: string, details: string[] = []) {
    super(message);
    this.name = 'ApiFailure';
    this.status = status;
    this.details = details;
  }
}

const apiBase = ((import.meta as { env?: Record<string, string | undefined> }).env?.VITE_API_BASE_URL ?? '').replace(/\/$/, '');

export function resolveApiUrl(url: string): string {
  return apiBase && url.startsWith('/') ? `${apiBase}${url}` : url;
}

export async function requestJson<T>(url: string, options: RequestInit, fetcher: typeof fetch = fetch): Promise<T> {
  const response = await fetcher(resolveApiUrl(url), options);
  let body;
  try {
    body = await response.json();
  } catch {
    throw new ApiFailure(
      response.status,
      response.ok
        ? 'Phản hồi máy chủ không hợp lệ. Vui lòng thử lại.'
        : `Máy chủ chưa trả được kết quả (HTTP ${response.status}). Vui lòng thử lại.`,
    );
  }
  if (!response.ok) {
    const details = Array.isArray(body?.errors)
      ? body.errors.filter((error: unknown) => typeof error === 'string').slice(0, 8)
      : [];
    const message = typeof body?.message === 'string'
      ? body.message
      : `Không xử lý được yêu cầu (HTTP ${response.status}).`;
    throw new ApiFailure(response.status, message, details);
  }
  return body as T;
}
