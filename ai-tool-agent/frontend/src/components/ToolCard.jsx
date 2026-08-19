import { useState } from 'react'

const STATUS_LABEL = {
  running: 'Running',
  success: 'Completed',
  failed: 'Failed',
}

function parseMaybeJSON(value) {
  if (value == null) return value
  if (typeof value !== 'string') return value
  try {
    return JSON.parse(value)
  } catch {
    return value
  }
}

function formatValue(value) {
  if (value == null) return ''
  if (typeof value === 'object') return JSON.stringify(value, null, 2)
  return String(value)
}

export default function ToolCard({ toolCall, meta, defaultExpanded = false }) {
  const [expanded, setExpanded] = useState(defaultExpanded)

  const status = toolCall.status || 'running'
  const args = parseMaybeJSON(toolCall.arguments) || {}
  const result = parseMaybeJSON(toolCall.result)
  const icon = meta?.icon || '🔧'
  const label = meta?.label || toolCall.tool_name

  const errorMessage = status === 'failed' && result && typeof result === 'object' ? result.error : null

  return (
    <div className={`tool-card ${status} ${expanded ? 'expanded' : ''}`}>
      <div className="tool-card-head" onClick={() => setExpanded((e) => !e)}>
        <span className="tool-card-icon">{icon}</span>
        <span className="tool-card-name">{label}</span>
        <span className={`tool-card-status ${status}`}>
          <span className="tool-card-status-dot" />
          {STATUS_LABEL[status] || status}
        </span>
        <span className="tool-card-chevron">▶</span>
      </div>

      {expanded && (
        <div className="tool-card-body">
          <div className="tool-card-field">
            <div className="tool-card-field-label">Input</div>
            <div className="tool-card-field-value">{formatValue(args)}</div>
          </div>

          {status !== 'running' && (
            <div className="tool-card-field">
              <div className="tool-card-field-label">
                {status === 'failed' ? 'Error' : 'Result'}
              </div>
              <div className={`tool-card-field-value ${status === 'failed' ? 'error' : ''}`}>
                {status === 'failed'
                  ? errorMessage || formatValue(result)
                  : formatValue(result)}
              </div>
            </div>
          )}

          {typeof toolCall.execution_time === 'number' && status !== 'running' && (
            <div className="tool-card-field">
              <div className="tool-card-field-label">Execution time</div>
              <div className="tool-card-field-value">
                {toolCall.execution_time.toFixed(3)}s
              </div>
            </div>
          )}

          <div className="tool-card-field">
            <div className="tool-card-field-label">Status</div>
            <div className="tool-card-field-value">{STATUS_LABEL[status] || status}</div>
          </div>
        </div>
      )}
    </div>
  )
}
