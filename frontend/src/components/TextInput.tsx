interface TextInputProps {
  value: string
  onChange: (value: string) => void
  disabled?: boolean
  id?: string
}

export function TextInput({ value, onChange, disabled, id }: TextInputProps) {
  return (
    <textarea
      id={id}
      className="text-input"
      rows={14}
      value={value}
      disabled={disabled}
      onChange={(e) => onChange(e.target.value)}
      placeholder="Paste your text here (about two pages). The model returns a four-line summary, sentiment, and highlighted phrases with emojis."
      spellCheck
    />
  )
}
