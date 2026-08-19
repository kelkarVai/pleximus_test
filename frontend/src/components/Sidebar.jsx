import React from "react";

export default function Sidebar({
  conversations,
  currentId,
  onNewChat,
  onSelect,
  onDeleteOne,
  onDeleteAll
}) {
  return (
    <div className="panel">
      <div className="card">
        <h3>CHAT HISTORY</h3>
        <div style={{ display: "flex", gap: 8, marginTop: 8 }}>
          <button onClick={onNewChat}>+ New Chat</button>
          <button onClick={onDeleteAll} style={{ background: "#dc2626" }}>Clear All</button>
        </div>
      </div>

      {conversations.map(c => (
        <div
          key={c.id}
          className="card"
          style={{ border: c.id === currentId ? "1px solid #3b82f6" : undefined }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", gap: 8 }}>
            <div style={{ cursor: "pointer", flex: 1 }} onClick={() => onSelect(c.id)}>
              <div><strong>{c.title}</strong></div>
              <small>{new Date(c.updated_at).toLocaleString()}</small>
            </div>
            <button
              onClick={() => onDeleteOne(c.id)}
              style={{ background: "#b91c1c", padding: "6px 8px" }}
            >
              🗑
            </button>
          </div>
        </div>
      ))}
    </div>
  );
}