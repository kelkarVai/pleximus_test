import React from "react";

const toolList = [
  ["🧮 Calculator", "Local mathematical calculations"],
  ["🌤️ Weather", "Current weather using Open-Meteo"],
  ["📖 Wikipedia", "Topic summaries"],
  ["🔤 Text Utility", "Text manipulation"],
  ["🔢 Prime/Fibonacci", "Mathematical utilities"],
];

export default function ToolPanel() {
  return (
    <div className="panel right">
      <div className="card"><h3>AVAILABLE TOOLS</h3></div>
      {toolList.map(([name, desc]) => (
        <div key={name} className="card">
          <strong>{name}</strong>
          <div style={{ marginTop: 6, opacity: 0.85 }}>{desc}</div>
          <div style={{ marginTop: 6 }}>🟢 Ready</div>
        </div>
      ))}
    </div>
  );
}