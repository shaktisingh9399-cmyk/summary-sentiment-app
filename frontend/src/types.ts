export type Sentiment = 'positive' | 'neutral' | 'negative'

export interface Highlight {
  text: string
  emoji: string
  reason?: string
}

export interface AnalyzeResponse {
  summary_lines: string[]
  sentiment: Sentiment
  sentiment_rationale: string
  highlights: Highlight[]
}

export interface ApiErrorBody {
  detail?: string
  code?: string
  errors?: unknown
  debug?: string
}
