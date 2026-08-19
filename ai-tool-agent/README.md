# 🤖 Agentworks — AI Tool-Calling Agent Platform

A small, production-style agent platform. It is **not** a chatbot that pretends to
use tools — the LLM decides whether a tool is needed, the backend actually
executes it (calculator, live weather, Wikipedia, text utilities, prime/Fibonacci
math), and every tool call is persisted to the database alongside the
conversation so it can be replayed later.

```
USER → CHAT UI → AGENT (Gemini) → tool needed? ──yes──→ execute tool → result → back to Gemini → final answer
                                 └──────no───────────────────────────────────────────────────┘
                                                              ↓
                                                    saved to SQLite (messages + tool_calls)
```

---

## 1. Project structure

```
ai-tool-agent/
├── backend/
│   ├── main.py            FastAPI app + REST endpoints
│   ├── agent.py           The tool-calling loop (talks to the Gemini API)
│   ├── database.py        SQLAlchemy engine/session
│   ├── models.py          ORM models: Conversation, Message, ToolCall
│   ├── schemas.py         Pydantic request/response models
│   ├── config.py          Env-based configuration
│   ├── tools/
│   │   ├── calculator.py       safe AST-based arithmetic (no eval/exec)
│   │   ├── weather.py          Open-Meteo geocoding + forecast
│   │   ├── wikipedia.py        Wikipedia REST summary
│   │   ├── text_utils.py       word/char count, case, reverse
│   │   └── prime_fibonacci.py  is_prime / fibonacci
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx                layout + agent-call orchestration
│   │   ├── components/
│   │   │   ├── Sidebar.jsx        chat history, grouped by day
│   │   │   ├── ChatArea.jsx       message log + composer
│   │   │   ├── ToolCard.jsx       expandable tool-activity card
│   │   │   ├── MessageBubble.jsx  user/assistant bubble
│   │   │   └── ToolPanel.jsx      right-hand "available tools" panel
│   │   └── services/api.js        fetch wrapper for the backend API
│   └── package.json
├── .env.example
├── .gitignore
└── README.md
```

---

## 2. How the agent decides which tool to use

**The LLM makes the decision — there is no `if "weather" in message` keyword
matching anywhere in this codebase.** `backend/tools/__init__.py` defines a
JSON-schema description for every tool (name, description, expected
arguments). `backend/agent.py` converts those into Gemini `FunctionDeclaration`
objects and sends them to the Gemini API (via Google AI Studio's free tier) on
every turn. Gemini either:

- replies directly (no tool needed — e.g. "Hello!"), or
- returns one or more `tool_use` blocks naming a tool and its arguments.

When a tool is requested, the backend:

1. validates the tool name against the registry (`REGISTERED_TOOL_NAMES`) —
   unregistered/unknown tool names are rejected before execution,
2. executes the real Python function for that tool,
3. records `{tool_name, arguments, result, status, execution_time}`,
4. sends the tool's result back to Gemini as a `function_response` part,
5. loops (up to 5 iterations) so multi-step requests — e.g. "compute the 20th
   Fibonacci number and tell me if it's prime" — can chain two tool calls
   before the final answer is produced.

Only after Gemini has everything it needs does it produce the natural-language
final response, which is what gets saved as the `assistant` message.

---

## 3. Data model

**conversations** — `id, title, created_at, updated_at`

**messages** — `id, conversation_id, role (user|assistant|tool), content, created_at`

**tool_calls** — `id, conversation_id, message_id, tool_name, arguments (json),
result (json), status (success|failed), execution_time, created_at`

`tool_calls.message_id` points at the **user message** that triggered the tool
call, so the UI can reconstruct the exact sequence — user message → tool
card(s) → assistant reply — when a conversation is reopened.

---

## 4. Setup

### Prerequisites
- Python 3.10+
- Node.js 18+
- A Gemini API key from Google AI Studio, free tier ([aistudio.google.com/apikey](https://aistudio.google.com/apikey))

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp ../.env.example .env
# edit .env and set GEMINI_API_KEY

uvicorn main:app --reload --port 8000
```

The API is now at `http://localhost:8000`. SQLite creates `backend/agent.db`
automatically on first run — no manual migration step needed.

> **Free-tier note:** Google AI Studio's free Gemini tier is generous but
> rate-limited per project (requests per minute/day). If you hit a 429 during
> testing, wait a minute or switch `GEMINI_MODEL` in `.env` to a lighter
> Flash-Lite variant, which has a higher free RPM.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Vite proxies `/api/*` to `http://localhost:8000`
(see `vite.config.js`), so no CORS setup is needed in development beyond what's
already in `backend/config.py`.

---

## 5. Running instructions (quick reference)

| Action | Command |
|---|---|
| Start backend | `cd backend && uvicorn main:app --reload --port 8000` |
| Start frontend | `cd frontend && npm run dev` |
| Reset the database | delete `backend/agent.db` and restart the backend |

---

## 6. Testing instructions

### Automated sanity checks (no API key required)
The pure-Python tool logic can be exercised directly:

```bash
cd backend
python - << 'PY'
from tools.calculator import calculate
from tools.prime_fibonacci import is_prime, fibonacci
from tools.text_utils import process_text

print(calculate("25 * 48"))          # {'expression': '25 * 48', 'result': 1200}
print(is_prime(97))                  # {'number': 97, 'is_prime': True}
print(fibonacci(20))                 # {'n': 20, 'value': 6765}
print(process_text("hi there", "uppercase"))
PY
```

### Manual end-to-end tests (requires `GEMINI_API_KEY` + both servers running)

| Input | Expected tool used | Expected behavior |
|---|---|---|
| `What is 25 × 48?` | Calculator | Tool card shows `1200`, reply says "1200" |
| `What's the weather in Mumbai?` | Weather | Tool card shows temperature + condition from Open-Meteo |
| `Convert hello to uppercase` | Text Utility | Tool card shows `HELLO` |
| `Is 97 prime?` | Prime/Fibonacci | Reply confirms 97 is prime |
| `Tell me about Artificial Intelligence` | Wikipedia | Tool card shows a short real summary |
| `Hello!` | none | Direct reply, no tool card appears |
| `100 / 0` | Calculator | Tool card shows `Failed`, reply explains the division-by-zero error gracefully |
| `What's the weather in XYZABC?` | Weather | Tool card shows `Failed`, reply explains the city couldn't be found |
| `What is 25 × 4?` then `Now divide that by 5` | Calculator (×2) | Second answer is `20` — confirms conversation memory works |
| `Calculate the 20th Fibonacci number and tell me whether it's prime` | Fibonacci then Prime | Two tool cards appear in sequence before the final answer |

### History checks
1. Send a few messages, then click **+ New Chat** and send a different message.
2. Confirm both conversations appear in the sidebar, grouped by day, with
   auto-generated titles.
3. Click back into the first conversation — messages and tool cards should
   reappear exactly as they happened, including failed tool calls.
4. Restart the backend (`Ctrl+C`, then re-run `uvicorn ...`) and reload the
   frontend — history should persist, proving SQLite storage works.

---

## 7. Security notes

- **No `eval()`/`exec()` anywhere.** `tools/calculator.py` parses expressions
  into an AST and only evaluates a small whitelist of numeric operators.
- **Tool allow-list.** `agent.py` checks every tool name Gemini requests
  against `REGISTERED_TOOL_NAMES` before executing anything; unknown tool
  names fail gracefully instead of running arbitrary code.
- **Secrets stay in `.env`**, which is git-ignored; `.env.example` documents
  the required variables without real values.
- **External calls are wrapped** — timeouts and `try/except` around every
  `requests` call in `weather.py` and `wikipedia.py` mean a slow or broken
  third-party API can never crash the app; it surfaces as a `failed` tool
  call with a clear message instead.

---

## 8. Example conversation transcript

```
👤 What is 25 × 48?

🧮 Calculator          ✅ Completed
   Input:  25 * 48
   Result: 1200

🤖 25 × 48 = 1200.

👤 Now divide that by 5.

🧮 Calculator          ✅ Completed
   Input:  1200 / 5
   Result: 240.0

🤖 That's 240.

👤 What's the weather in XYZABC?

🌤️ Weather             ❌ Failed
   Input:  {"city": "XYZABC"}
   Error:  Could not find a location named "XYZABC"

🤖 I couldn't find weather information for "XYZABC" — could you
   double-check the spelling or try a nearby larger city?
```

---

## 9. Design notes

The UI is deliberately built around **tool transparency**: every tool
execution renders as a card with a colored left border — amber while running,
teal on success, red on failure — that expands to show the exact input,
output, and execution time. That's the whole point of the assignment: the
person using this app should never wonder whether the agent "really" did
something, because they can see it happen and inspect the receipt afterward.
