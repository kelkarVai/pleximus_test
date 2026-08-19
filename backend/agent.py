import json
import time
from typing import Dict, Any, List
from openai import OpenAI
from config import settings

from tools.calculator import calculate
from tools.weather import get_weather
from tools.wikipedia import wikipedia_summary
from tools.text_utils import text_utility
from tools.prime_fibonacci import run_prime_fibonacci

SYSTEM_PROMPT = """
You are an AI tool-using assistant.
Use tools when required. Do not fake tool outputs.
Never invent tool results.
Use conversation context for follow-up questions.
If a tool fails, explain clearly.
"""

TOOL_REGISTRY = {
    "calculator": lambda args: calculate(args.get("expression", "")),
    "weather": lambda args: get_weather(args.get("city", "")),
    "text_utility": lambda args: text_utility(args.get("operation", ""), args.get("text", "")),
    "prime_fibonacci": lambda args: run_prime_fibonacci(args.get("operation", ""), args.get("number", None)),
    "wikipedia_summary": lambda args: wikipedia_summary(args.get("topic", "")),
}

TOOLS = [
    {"type": "function", "function": {"name": "calculator", "description": "Safely evaluate a mathematical expression.", "parameters": {"type": "object", "properties": {"expression": {"type": "string"}}, "required": ["expression"]}}},
    {"type": "function", "function": {"name": "weather", "description": "Get current weather for a city.", "parameters": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}}},
    {"type": "function", "function": {"name": "text_utility", "description": "Text operations: count_words, count_characters, uppercase, lowercase, reverse.", "parameters": {"type": "object", "properties": {"operation": {"type": "string"}, "text": {"type": "string"}}, "required": ["operation", "text"]}}},
    {"type": "function", "function": {"name": "prime_fibonacci", "description": "operation: is_prime|fibonacci", "parameters": {"type": "object", "properties": {"operation": {"type": "string"}, "number": {"type": "integer"}}, "required": ["operation", "number"]}}},
    {"type": "function", "function": {"name": "wikipedia_summary", "description": "Wikipedia summary by topic.", "parameters": {"type": "object", "properties": {"topic": {"type": "string"}}, "required": ["topic"]}}},
]

def run_agent(user_message: str, prior_messages: List[Dict[str, str]]):
    if not settings.GEMINI_API_KEY:
        raise Exception("GEMINI_API_KEY missing in backend/.env")

    client = OpenAI(
        api_key=settings.GEMINI_API_KEY,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
    )

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for m in prior_messages:
        if m["role"] in ("user", "assistant"):
            messages.append({"role": m["role"], "content": m["content"]})
    messages.append({"role": "user", "content": user_message})

    tool_activities = []

    for _ in range(6):
        resp = client.chat.completions.create(
            model=settings.GEMINI_MODEL,  # e.g. gemini-2.0-flash
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0.2
        )

        assistant_msg = resp.choices[0].message
        tool_calls = assistant_msg.tool_calls or []

        if not tool_calls:
            return assistant_msg.content or "I could not generate a response.", tool_activities

        messages.append({
            "role": "assistant",
            "content": assistant_msg.content or "",
            "tool_calls": [tc.model_dump() for tc in tool_calls]
        })

        for tc in tool_calls:
            fn_name = tc.function.name
            try:
                fn_args = json.loads(tc.function.arguments or "{}")
            except Exception:
                fn_args = {}

            start = time.time()
            if fn_name not in TOOL_REGISTRY:
                result = {"error": f"Unknown tool '{fn_name}'"}
                status = "failed"
            else:
                try:
                    result = TOOL_REGISTRY[fn_name](fn_args)
                    status = "failed" if isinstance(result, dict) and result.get("error") else "success"
                except Exception as e:
                    result = {"error": f"Tool execution error: {str(e)}"}
                    status = "failed"
            elapsed = time.time() - start

            tool_activities.append({
                "tool_name": fn_name,
                "arguments": fn_args,
                "result": result,
                "status": status,
                "execution_time": round(elapsed, 4),
            })

            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": json.dumps(result),
            })

    return "I reached maximum tool steps. Please refine your request.", tool_activities