function groupConversations(conversations) {
  const groups = { Today: [], Yesterday: [], Older: [] }
  const now = new Date()
  const todayStr = now.toDateString()
  const yesterday = new Date(now)
  yesterday.setDate(now.getDate() - 1)
  const yesterdayStr = yesterday.toDateString()

  for (const c of conversations) {
    const d = new Date(c.updated_at || c.created_at)
    const dStr = d.toDateString()
    if (dStr === todayStr) groups.Today.push(c)
    else if (dStr === yesterdayStr) groups.Yesterday.push(c)
    else groups.Older.push(c)
  }
  return groups
}

export default function Sidebar({ conversations, activeId, onSelect, onNew, onDelete, open }) {
  const groups = groupConversations(conversations)

  return (
    <aside className={`sidebar ${open ? 'open' : ''}`}>
      <button className="new-chat-btn" onClick={onNew}>
        <span>＋</span> New Chat
      </button>

      <div className="history-scroll">
        {conversations.length === 0 && (
          <div className="history-empty">
            No conversations yet. Ask something to get started — try a calculation,
            a city's weather, or a Wikipedia topic.
          </div>
        )}

        {Object.entries(groups).map(([label, items]) =>
          items.length > 0 ? (
            <div key={label}>
              <div className="history-group-label">{label}</div>
              {items.map((c) => (
                <button
                  key={c.id}
                  className={`history-item ${c.id === activeId ? 'active' : ''}`}
                  onClick={() => onSelect(c.id)}
                >
                  <span className="history-item-title">{c.title || 'Untitled'}</span>
                  <span
                    className="history-item-delete"
                    onClick={(e) => {
                      e.stopPropagation()
                      onDelete(c.id)
                    }}
                    title="Delete conversation"
                  >
                    ✕
                  </span>
                </button>
              ))}
            </div>
          ) : null
        )}
      </div>
    </aside>
  )
}
