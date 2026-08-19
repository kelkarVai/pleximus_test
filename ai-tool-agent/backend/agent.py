"""The core tool-calling agent loop, backed by the Gemini API (Google AI Studio
free tier). The model decides which tool (if any) to use based on the tool
schemas provided - there is NO keyword matching here."""

import time

from google import genai
from google.genai import types

from config import GEMINI_API_KEY, GEMINI_MODEL
from tools import TOOL_SCHEMAS, execute_tool, REGISTERED_TOOL_NAMES

SYSTEM_PROMPT = """You are an AI tool-using assistant.

You have access to several tools.

Your responsibility is to understand the user's request and select the appropriate tool when one is required.

Available tools:
- calculator: local mathematical calculations
- weather: current weather for a city, via Open-Meteo
- wikipedia: short topic summaries from Wikipedia
- text_utility: text manipulation (count_words, count_characters, uppercase, lowercase, reverse)
- prime_fibonacci: check primality (is_prime) or compute a Fibonacci number (fibonacci)

Use tools when they provide a more reliable or necessary result. Do not use a tool when it is
unnecessary - for example for greetings or general conversation that needs no computation or lookup.

Never invent a tool result. Only report results that were actually returned by a tool call.

For current weather information, always use the weather tool instead of guessing.
For any arithmetic, always use the calculator tool instead of computing it yourself.
For prime-checking or Fibonacci numbers, always use the prime_fibonacci tool.
For text manipulation, always use the text_utility tool.
For factual topic summaries, always use the wikipedia tool.

If a tool fails, explain the failure clearly and suggest what the user might try instead.

Use previous conversation messages when interpreting follow-up questions (e.g. "that", "it", "again").

Do not expose internal implementation details unless the user asks.

After receiving a tool result, use it to produce a natural and concise final response - do not just
repeat the raw JSON back to the user."""

MAX_TOOL_ITERATIONS = 5

_client = None

_JSON_TYPE_TO_GEMINI = {
    "object": types.Type.OBJECT,
    "string": types.Type.STRING,
    "number": types.Type.NUMBER,
    "integer": types.Type.INTEGER,
    "boolean": types.Type.BOOLEAN,
    "array": types.Type.ARRAY,
}


def get_client():
    """Lazily creates the Gemini client so import doesn't fail without a key set."""
    global _client
    if _client is None and GEMINI_API_KEY:
        _client = genai.Client(api_key=GEMINI_API_KEY)
    return _client


def _convert_schema(json_schema: dict) -> types.Schema:
    """Converts our lowercase JSON-schema-style tool definitions (as also used
    for documentation) into the Gemini SDK's typed Schema objects."""
    schema_type = _JSON_TYPE_TO_GEMINI.get(json_schema.get("type", "string"), types.Type.STRING)
    kwargs = {"type": schema_type}

    if "description" in json_schema:
        kwargs["description"] = json_schema["description"]
    if "enum" in json_schema:
        kwargs["enum"] = json_schema["enum"]
    if schema_type == types.Type.OBJECT and "properties" in json_schema:
        kwargs["properties"] = {
            key: _convert_schema(value) for key, value in json_schema["properties"].items()
        }
        if "required" in json_schema:
            kwargs["required"] = json_schema["required"]
    if schema_type == types.Type.ARRAY and "items" in json_schema:
        kwargs["items"] = _convert_schema(json_schema["items"])

    return types.Schema(**kwargs)


def _build_gemini_tools():
    declarations = [
        types.FunctionDeclaration(
            name=tool["name"],
            description=tool["description"],
            parameters=_convert_schema(tool["input_schema"]),
        )
        for tool in TOOL_SCHEMAS
    ]
    return [types.Tool(function_declarations=declarations)]


_GEMINI_TOOLS = _build_gemini_tools()


def _build_contents(history):
    """history: list of {"role": "user"|"assistant", "content": str} rows from the DB
    -> Gemini Content list. Gemini uses "model" instead of "assistant" for role."""
    contents = []
    for m in history:
        role = "model" if m["role"] == "assistant" else "user"
        contents.append(types.Content(role=role, parts=[types.Part(text=m["content"])]))
    return contents


def run_agent(history, on_tool_call=None, on_tool_result=None):
    """
    Runs the full tool-calling loop against the Gemini API.

    history: list of {"role": "user"|"assistant", "content": str}, ending with the latest user message.
    on_tool_call(tool_name, arguments): called right before a tool executes.
    on_tool_result(tool_name, arguments, result, status, execution_time): called right after.

    Returns {"final_text": str, "tool_calls": [ {...} ]}
    """
    client = get_client()
    if client is None:
        raise RuntimeError("GEMINI_API_KEY is not configured on the server (see .env.example)")

    contents = _build_contents(history)
    executed_tool_calls = []
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        tools=_GEMINI_TOOLS,
    )

    for _ in range(MAX_TOOL_ITERATIONS):
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=contents,
            config=config,
        )

        candidate = response.candidates[0]
        parts = candidate.content.parts or []
        function_calls = [p.function_call for p in parts if getattr(p, "function_call", None)]

        if not function_calls:
            final_text = (response.text or "").strip()
            return {
                "final_text": final_text or "I'm not sure how to respond to that.",
                "tool_calls": executed_tool_calls,
            }

        # Echo the model's own turn (containing its function call requests) back
        # into the conversation before appending the function results, exactly
        # as the Gemini multi-turn function-calling protocol requires.
        contents.append(candidate.content)

        response_parts = []
        for fc in function_calls:
            tool_name = fc.name
            arguments = dict(fc.args) if fc.args else {}

            if on_tool_call:
                on_tool_call(tool_name, arguments)

            start = time.time()
            if tool_name not in REGISTERED_TOOL_NAMES:
                status = "failed"
                result = {"error": f"Unknown tool: {tool_name}"}
            else:
                try:
                    result = execute_tool(tool_name, arguments)
                    status = "success"
                except Exception as exc:  # noqa: BLE001
                    status = "failed"
                    result = {"error": str(exc)}
            execution_time = time.time() - start

            executed_tool_calls.append(
                {
                    "tool_name": tool_name,
                    "arguments": arguments,
                    "result": result,
                    "status": status,
                    "execution_time": execution_time,
                }
            )

            if on_tool_result:
                on_tool_result(tool_name, arguments, result, status, execution_time)

            response_parts.append(
                types.Part(
                    function_response=types.FunctionResponse(
                        name=tool_name,
                        response={"result": result},
                    )
                )
            )

        contents.append(types.Content(role="user", parts=response_parts))

    return {
        "final_text": "I attempted several tool calls but couldn't complete the request. Please try rephrasing.",
        "tool_calls": executed_tool_calls,
    }


def generate_title(user_message: str) -> str:
    """Generate a short conversation title. Falls back to the first few words on any failure."""
    fallback = " ".join(user_message.strip().split()[:5]) or "New Chat"
    client = get_client()
    if client is None:
        return fallback
    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=[types.Content(role="user", parts=[types.Part(text=user_message)])],
            config=types.GenerateContentConfig(
                system_instruction=(
                    "Generate a short 2-4 word title summarizing the user's message. "
                    "Respond with ONLY the title - no punctuation, no quotes, no explanation."
                ),
                max_output_tokens=20,
            ),
        )
        title = (response.text or "").strip().strip('"').strip()
        return title[:60] if title else fallback
    except Exception:  # noqa: BLE001
        return fallback
