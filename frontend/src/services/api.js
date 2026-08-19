import axios from "axios";
const API = axios.create({ baseURL: "http://127.0.0.1:8000" });

export const createConversation = () => API.post("/api/conversations", { title: "New Chat" });
export const getConversations = () => API.get("/api/conversations");
export const getMessages = (id) => API.get(`/api/conversations/${id}/messages`);
export const getTools = (id) => API.get(`/api/conversations/${id}/tools`);
export const sendChat = (conversation_id, message) => API.post("/api/chat", { conversation_id, message });
export const deleteConversation = (id) => API.delete(`/api/conversations/${id}`);
export const deleteAllConversations = () => API.delete(`/api/conversations`);