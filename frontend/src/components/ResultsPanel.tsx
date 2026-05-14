import type { AnalyzeResponse, Sentiment } from '../types'

function sentimentLabel(s: Sentiment): string {
  if (s === 'positive') return 'Positive'
  if (s === 'negative') return 'Negative'
  return 'Neutral'
}

interface ResultsPanelProps {
  result: AnalyzeResponse | null
}

export function ResultsPanel({ result }: ResultsPanelProps) {
  if (!result) {
    return (
      <section className="results empty" aria-live="polite">
        <p className="muted">Results will appear here after you run an analysis.</p>
      </section>
    )
  }

  return (
    <section className="results" aria-live="polite">
      <div className="results-header">
        <h2>Summary</h2>
        <span className={`badge badge-${result.sentiment}`}>{sentimentLabel(result.sentiment)}</span>
      </div>
      <ol className="summary-lines">
        {result.summary_lines.map((line, i) => (
          <li key={i}>{line}</li>
        ))}
      </ol>

      <h3 className="subhead">Why this sentiment</h3>
      <p className="rationale">{result.sentiment_rationale}</p>

      <h3 className="subhead">Highlights</h3>
      <ul className="highlights">
        {result.highlights.map((h, i) => (
          <li key={i} className="highlight-card">
            <span className="highlight-emoji" aria-hidden>
              {h.emoji}
            </span>
            <div className="highlight-body">
              <p className="highlight-text">{h.text}</p>
              {h.reason ? <p className="highlight-reason muted">{h.reason}</p> : null}
            </div>
          </li>
        ))}
      </ul>
    </section>
  )
}
