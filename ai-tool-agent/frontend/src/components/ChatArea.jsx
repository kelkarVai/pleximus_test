import { useEffect, useRef, useState } from 'react'
import MessageBubble from './MessageBubble.jsx'
import ToolCard from './ToolCard.jsx'

const SUGGESTIONS = [
  'What is 25 × 48?',
  "What's the weather in Mumbai?",
  'Is 97 prime?',
  'Tell me about Artificial Intelligence',
]

export default function ChatArea({
  timeline,
  isThinking,
  thinkingLabel,
  toolMetaMap,
  onSend,
  onMenuClick,
}) {
  const [draft, setDraft] = useState('')
  const scrollRef = useRef(null)
  const textareaRef = useRef(null)

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight
    }
  }, [timeline, isThinking])

  const handleSend = () => {
    const text = draft.trim()
    if (!text) return
    onSend(text)
    setDraft('')
    if (textareaRef.current) textareaRef.current.style.height = 'auto'
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const handleInput = (e) => {
    setDraft(e.target.value)
    const el = e.target
    el.style.height = 'auto'
    el.style.height = Math.min(el.scrollHeight, 140) + 'px'
  }

  return (
    <section className="chat-area">
      <div className="chat-scroll" ref={scrollRef}>
        {timeline.length === 0 && !isThinking && (
          <div className="empty-state">
            <h2>What do you need done?</h2>
            <p>
              Ask a question. If it needs a calculation, a live weather lookup,
              or a Wikipedia summary, the agent will pick the right tool and
              show you exactly what it did.
            </p>
            <div className="empty-suggestions">
              {SUGGESTIONS.map((s) => (
                <button key={s} className="suggestion-chip" onClick={() => onSend(s)}>
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {timeline.map((item) =>
          item.type === 'message' ? (
            <MessageBubble
              key={item.id}
              role={item.role}
              content={item.content}
              timestamp={item.created_at}
            />
          ) : (
            <ToolCard
              key={item.key}
              toolCall={item.toolCall}
              meta={toolMetaMap[item.toolCall.tool_name]}
            />
          )
        )}

        {isThinking && (
          <div className="thinking-row">
            <span className="thinking-dots">
              <span />
              <span />
              <span />
            </span>
            {thinkingLabel || 'Thinking...'}
          </div>
        )}
      </div>

      <div className="composer">
        <div className="composer-inner">
          <button className="mobile-menu-btn" onClick={onMenuClick} aria-label="Toggle history">
            ☰
          </button>
          <textarea
            ref={textareaRef}
            rows={1}
            placeholder="Ask anything — try a calculation, a city, or a topic..."
            value={draft}
            onChange={handleInput}
            onKeyDown={handleKeyDown}
          />
          <button className="send-btn" onClick={handleSend} disabled={!draft.trim()} aria-label="Send">
            ➤
          </button>
        </div>
        <div className="composer-hint">Enter to send · Shift+Enter for a new line</div>
      </div>
    </section>
  )
}
