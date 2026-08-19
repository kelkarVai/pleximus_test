export default function ToolPanel({ tools, activeToolName }) {
  return (
    <aside className="tool-panel">
      <h3>Available Tools</h3>
      {tools.map((tool) => {
        const isActive = tool.name === activeToolName
        return (
          <div key={tool.name} className={`tool-entry ${isActive ? 'active' : ''}`}>
            <div className="tool-entry-top">
              <span className="tool-entry-icon">{tool.icon}</span>
              <span className="tool-entry-label">{tool.label}</span>
            </div>
            <div className="tool-entry-desc">{tool.description}</div>
            <div className="tool-entry-state">
              <span className="tool-entry-state-dot" />
              {isActive ? 'Running' : 'Ready'}
            </div>
          </div>
        )
      })}
    </aside>
  )
}
