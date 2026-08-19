const BASE = '/api'

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) {
    let detail = `Request failed with status ${res.status}`
    try {
      const err = await res.json()
      detail = err.detail || detail
    } catch {
      // response wasn't JSON, keep default detail
    }
    throw new Error(detail)
  }
  return res.json()
}

export const api = {
  listConversations: () => request('/conversations'),
  getConversation: (id) => request(`/conversations/${id}`),
  deleteConversation: (id) => request(`/conversations/${id}`, { method: 'DELETE' }),
  listTools: () => request('/tools'),
  sendMessage: (conversationId, message) =>
    request('/chat', {
      method: 'POST',
      body: JSON.stringify({ conversation_id: conversationId, message }),
    }),
}
