import { useCallback, useState } from 'react'
import { analyzeText, AnalyzeApiError } from './api'
import { AnalyzeButton } from './components/AnalyzeButton'
import { ResultsPanel } from './components/ResultsPanel'
import { TextInput } from './components/TextInput'
import type { AnalyzeResponse } from './types'
import './App.css'

const MIN_CHARS = 80

export default function App() {
  const [text, setText] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<AnalyzeResponse | null>(null)

  const run = useCallback(async () => {
    setError(null)
    setResult(null)
    if (text.trim().length < MIN_CHARS) {
      setError(`Please paste at least ${MIN_CHARS} characters so the model has enough context.`)
      return
    }
    setLoading(true)
    try {
      const data = await analyzeText(text)
      setResult(data)
    } catch (e) {
      if (e instanceof AnalyzeApiError) {
        setError(e.message + (e.body.debug ? ` (${e.body.debug})` : ''))
      } else if (e instanceof Error) {
        setError(e.message)
      } else {
        setError('Something went wrong.')
      }
    } finally {
      setLoading(false)
    }
  }, [text])

  return (
    <div className="app">
      <header className="header">
        <h1>Summary &amp; sentiment</h1>
        <p className="tagline">
          Paste long text. You get a four-line summary, overall sentiment, and quoted highlights with emojis
          that support the label.
        </p>
      </header>

      <main className="layout">
        <div className="panel input-panel">
          <label htmlFor="paste" className="label">
            Input
          </label>
          <TextInput id="paste" value={text} onChange={setText} disabled={loading} />
          <div className="toolbar">
            <span className="muted char-count">
              {text.trim().length} / {MIN_CHARS}+ characters
            </span>
            <AnalyzeButton onClick={run} loading={loading} />
          </div>
          {error ? (
            <p className="error" role="alert">
              {error}
            </p>
          ) : null}
        </div>

        <div className="panel output-panel">
          <ResultsPanel result={result} />
        </div>
      </main>
    </div>
  )
}
