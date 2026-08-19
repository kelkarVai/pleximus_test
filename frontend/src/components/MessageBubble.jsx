import React from "react";

export default function MessageBubble({ role, content }) {
  return <div className={`msg ${role}`}>{content}</div>;
}