import React, { useEffect, useState } from "react";
import Sidebar from "./components/Sidebar";
import ChatArea from "./components/ChatArea";
import ToolPanel from "./components/ToolPanel";
const handleDeleteOne = async (id) => {
  await deleteConversation(id);
  await refreshConversations();
  if (currentId === id) {
    const res = await getConversations();
    if (res.data.length) {
      await loadConversation(res.data[0].id);
    } else {
      setCurrentId(null);
      setMessages([]);
      setTools([]);
    }
  }
};

const handleDeleteAll = async () => {
  await deleteAllConversations();
  setConversations([]);
  setCurrentId(null);
  setMessages([]);
  setTools([]);
};
export default function App() {
  const [conversations, setConversations] = useState([]);
  const [currentId, setCurrentId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [tools, setTools] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const refreshConversations = async () => {
    const res = await getConversations();
    setConversations(res.data);
    if (!currentId && res.data.length) setCurrentId(res.data[0].id);
  };

  const loadConversation = async (id) => {
    setCurrentId(id);
    const [mRes, tRes] = await Promise.all([getMessages(id), getTools(id)]);
    setMessages(mRes.data);
    setTools(tRes.data);
  };

  const handleNewChat = async () => {
    const res = await createConversation();
    await refreshConversations();
    await loadConversation(res.data.id);
  };

  const handleSend = async (e) => {
    e.preventDefault();
    if (!input.trim() || !currentId) return;
    const text = input;
    setInput("");
    setLoading(true);
    try {
      await sendChat(currentId, text);
      await loadConversation(currentId);
      await refreshConversations();
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { refreshConversations(); }, []);
  useEffect(() => { if (currentId) loadConversation(currentId); }, [currentId]);

  return (
    <div className="app">
      <Sidebar
  conversations={conversations}
  currentId={currentId}
  onNewChat={handleNewChat}
  onSelect={loadConversation}
  onDeleteOne={handleDeleteOne}
  onDeleteAll={handleDeleteAll}
/>
      <ChatArea
        messages={messages}
        tools={tools}
        loading={loading}
        input={input}
        setInput={setInput}
        onSend={handleSend}
      />
      <ToolPanel />
    </div>
  );
}