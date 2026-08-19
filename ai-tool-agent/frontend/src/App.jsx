import { useEffect, useState, useCallback } from 'react'
import Sidebar from './components/Sidebar.jsx'
import ChatArea from './components/ChatArea.jsx'
import ToolPanel from './components/ToolPanel.jsx'
import { api } from './services/api.js'
import './App.css'

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms))
}

/** Interleaves messages with the tool calls that were triggered by each user
 * message, so the log reads: user message -> tool cards -> assistant reply. */
function buildTimeline(messages, toolCalls) {
  const sortedMessages = [...messages].sort(
    (a, b) => new Date(a.created_at) - new Date(b.created_at)
  )
  const timeline = []
  for (const m of sortedMessages) {
    timeline.push({ type: 'message', ...m, key: `msg-${m.id}` })
    if (m.role === 'user') {
      const related = toolCalls
        .filter((t) => t.message_id === m.id)
        .sort((a, b) => new Date(a.created_at) - new Date(b.created_at))
      for (const t of related) {
        timeline.push({ type: 'toolcall', toolCall: t, key: `tool-${t.id}` })
      }
    }
  }
  return timeline
}

export default function App() {
  const [conversations, setConversations] = useState([])
  const [activeId, setActiveId] = useState(null)
  const [messages, setMessages] = useState([])
  const [toolCalls, setToolCalls] = useState([])
  const [tools, setTools] = useState([])
  const [isThinking, setIsThinking] = useState(false)
  const [thinkingLabel, setThinkingLabel] = useState('Thinking...')
  const [runningTool, setRunningTool] = useState(null)
  const [error, setError] = useState('')
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [online, setOnline] = useState(true)

  const toolMetaMap = Object.fromEntries(tools.map((t) => [t.name, t]))

  const refreshConversations = useCallback(async () => {
    try {
      const list = await api.listConversations()
      setConversations(list)
      setOnline(true)
    } catch {
      setOnline(false)
    }
  }, [])

  useEffect(() => {
    refreshConversations()
    api.listTools().then(setTools).catch(() => {})
  }, [refreshConversations])

  const handleNewChat = () => {
    setActiveId(null)
    setMessages([])
    setToolCalls([])
    setError('')
    setSidebarOpen(false)
  }

  const handleSelect = async (id) => {
    setSidebarOpen(false)
    setError('')
    try {
      const data = await api.getConversation(id)
      setActiveId(id)
      setMessages(data.messages)
      setToolCalls(data.tool_calls)
    } catch (err) {
      setError(err.message)
    }
  }

  const handleDelete = async (id) => {
    try {
      await api.deleteConversation(id)
      setConversations((prev) => prev.filter((c) => c.id !== id))
      if (id === activeId) handleNewChat()
    } catch (err) {
      setError(err.message)
    }
  }

  const handleSend = async (text) => {
    setError('')
    const tempUserMsg = {
      id: `temp-${Date.now()}`,
      conversation_id: activeId || 'temp',
      role: 'user',
      content: text,
      created_at: new Date().toISOString(),
    }
    setMessages((prev) => [...prev, tempUserMsg])
    setIsThinking(true)
    setThinkingLabel('Thinking...')

    let response
    try {
      response = await api.sendMessage(activeId, text)
    } catch (err) {
      setIsThinking(false)
      setError(err.message)
      setMessages((prev) => prev.filter((m) => m.id !== tempUserMsg.id))
      return
    }

    // Swap the optimistic temp message for the real, persisted one.
    setMessages((prev) =>
      prev.filter((m) => m.id !== tempUserMsg.id).concat(response.user_message)
    )

    if (!activeId) {
      setActiveId(response.conversation_id)
    }

    // Reveal tool calls one at a time so the user can follow what the agent
    // is doing - the execution already happened server-side; this only
    // paces the display of the real results.
    for (const tc of response.tool_calls) {
      const meta = toolMetaMap[tc.tool_name]
      setThinkingLabel(`Using ${meta?.label || tc.tool_name}...`)
      setRunningTool(tc.tool_name)

      setToolCalls((prev) => [...prev, { ...tc, status: 'running' }])
      await sleep(500)

      setToolCalls((prev) => prev.map((t) => (t.id === tc.id ? tc : t)))
      await sleep(200)
    }

    setRunningTool(null)
    if (response.tool_calls.length > 0) {
      setThinkingLabel('Generating response...')
      await sleep(250)
    }

    setMessages((prev) => [...prev, response.assistant_message])
    setIsThinking(false)

    refreshConversations()
  }

  const timeline = buildTimeline(messages, toolCalls)

  return (
    <div className="shell">
      <header className="topbar">
        <div className="brand">
          <span className="brand-mark">🤖 Agentworks</span>
          <span className="brand-tag">AI Tool Agent</span>
        </div>
        <div className="status-pill">
          <span className={`status-dot ${online ? '' : 'offline'}`} />
          {online ? 'Online' : 'Offline'}
        </div>
      </header>

      {error && <div className="error-banner">{error}</div>}

      <div className="layout">
        <Sidebar
          conversations={conversations}
          activeId={activeId}
          onSelect={handleSelect}
          onNew={handleNewChat}
          onDelete={handleDelete}
          open={sidebarOpen}
        />
        <ChatArea
          timeline={timeline}
          isThinking={isThinking}
          thinkingLabel={thinkingLabel}
          toolMetaMap={toolMetaMap}
          onSend={handleSend}
          onMenuClick={() => setSidebarOpen((o) => !o)}
        />
        <ToolPanel tools={tools} activeToolName={runningTool} />
      </div>
    </div>
  )
}
