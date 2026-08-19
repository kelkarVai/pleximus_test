# AI Tool Agent Platform

Production-style tool-calling conversational AI app using:

- FastAPI (backend)
- React + Vite (frontend)
- SQLite (persistence)
- Gemini (Google AI Studio free tier) for tool calling

## Features

- LLM-based tool selection (no keyword-only routing)
- Real tool execution:
  - Calculator (safe AST parser, no eval/exec)
  - Weather (Open-Meteo)
  - Wikipedia summary
  - Text utility
  - Prime/Fibonacci
- Conversation history persistence
- Tool execution history persistence
- Reopen previous chats
- Responsive 3-panel UI

## Setup

## 1) Backend

```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

Create `.env` in project root (or backend) from `.env.example`.

Run backend:

```bash
uvicorn main:app --reload
```

Backend runs at: `http://127.0.0.1:8000`

## 2) Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at: `http://127.0.0.1:5173`

## API Endpoints

- `POST /api/conversations`
- `GET /api/conversations`
- `GET /api/conversations/{id}`
- `DELETE /api/conversations/{id}`
- `POST /api/chat`
- `GET /api/conversations/{id}/messages`
- `GET /api/conversations/{id}/tools`

## Tool-Calling Flow

1. User message saved
2. Message + prior context sent to Gemini with tool schemas
3. Gemini decides tool call (or direct answer)
4. Backend validates tool name + args
5. Backend executes tool
6. Tool call and result saved in `tool_calls`
7. Tool result returned to Gemini
8. Final assistant response saved in `messages`
9. UI shows tool activity and final answer

## Test Scenarios

- `What is 25 * 48?` → Calculator
- `Weather in Mumbai` → Weather/Open-Meteo
- `Convert hello to uppercase` → Text utility
- `Is 97 prime?` → Prime/Fibonacci
- `Tell me about Artificial Intelligence` → Wikipedia
- `Hello` → No tool
- `100 / 0` → Graceful error

## Security Notes

- No `eval()` / `exec()`
- Only registered tools can run
- Tool args validated
- API keys in `.env` only
- `.env` excluded via `.gitignore`