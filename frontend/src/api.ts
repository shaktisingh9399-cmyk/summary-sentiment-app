import type { AnalyzeResponse, ApiErrorBody } from './types'

const base = (import.meta.env.VITE_API_BASE_URL as string | undefined)?.replace(/\/$/, '') ?? ''

export class AnalyzeApiError extends Error {
  status: number
  body: ApiErrorBody

  constructor(message: string, status: number, body: ApiErrorBody) {
    super(message)
    this.name = 'AnalyzeApiError'
    this.status = status
    this.body = body
  }
}

export async function analyzeText(text: string): Promise<AnalyzeResponse> {
  const url = `${base}/api/v1/analyze/`
  const res = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text }),
  })

  let data: unknown = null
  try {
    data = await res.json()
  } catch {
    /* non-JSON response */
  }

  if (!res.ok) {
    const b = (data ?? {}) as ApiErrorBody
    const detail = typeof b.detail === 'string' ? b.detail : res.statusText
    throw new AnalyzeApiError(detail || 'Request failed', res.status, b)
  }

  return data as AnalyzeResponse
}
