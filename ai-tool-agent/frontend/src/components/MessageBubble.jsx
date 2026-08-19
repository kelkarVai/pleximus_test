function formatTime(ts) {
  if (!ts) return ''
  try {
    return new Date(ts).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
  } catch {
    return ''
  }
}

export default function MessageBubble({ role, content, timestamp }) {
  const isUser = role === 'user'
  return (
    <div className={`msg-row ${isUser ? 'user' : 'assistant'}`}>
      <div className="avatar">{isUser ? '👤' : '🤖'}</div>
      <div>
        <div className="bubble">{content}</div>
        {timestamp && <div className="msg-meta">{formatTime(timestamp)}</div>}
      </div>
    </div>
  )
}
