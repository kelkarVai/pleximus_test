import React from "react";
import MessageBubble from "./MessageBubble";
import ToolCard from "./ToolCard";

export default function ChatArea({ messages, tools, loading, input, setInput, onSend }) {
  return (
    <div className="chat-layout">
      <div className="chat-messages">
        {messages.map(m => <MessageBubble key={m.id} role={m.role} content={m.content} />)}
        {tools.map(t => <ToolCard key={t.id || Math.random()} tool={t} />)}
        {loading && <div className="msg assistant">🤔 Thinking...</div>}
      </div>
      <div className="composer">
        <form onSubmit={onSend} style={{ display: "flex", gap: 8 }}>
          <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Type your message..." />
          <button type="submit">Send ➤</button>
        </form>
      </div>
    </div>
  );
}