import React, { useState } from "react";

export default function ToolCard({ tool }) {
  const [open, setOpen] = useState(false);
  const statusIcon = tool.status === "success" ? "✅ Completed" : "❌ Failed";
  return (
    <div className="card">
      <div style={{ display: "flex", justifyContent: "space-between", cursor: "pointer" }} onClick={() => setOpen(!open)}>
        <strong>🔧 {tool.tool_name}</strong>
        <span>{statusIcon}</span>
      </div>
      {open && (
        <div style={{ marginTop: 8, fontSize: 14 }}>
          <div><b>Input:</b> {JSON.stringify(tool.arguments)}</div>
          <div><b>Result:</b> {JSON.stringify(tool.result)}</div>
          <div><b>Execution:</b> {tool.execution_time}s</div>
        </div>
      )}
    </div>
  );
}