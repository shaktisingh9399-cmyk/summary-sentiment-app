interface AnalyzeButtonProps {
  onClick: () => void
  loading: boolean
  disabled?: boolean
}

export function AnalyzeButton({ onClick, loading, disabled }: AnalyzeButtonProps) {
  return (
    <button
      type="button"
      className="primary-btn"
      onClick={onClick}
      disabled={disabled || loading}
    >
      {loading ? 'Analyzing…' : 'Analyze'}
    </button>
  )
}
