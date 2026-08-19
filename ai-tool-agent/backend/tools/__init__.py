from . import calculator, weather, wikipedia, text_utils, prime_fibonacci

TOOL_SCHEMAS = [
    {
        "name": "calculator",
        "description": (
            "Evaluate a mathematical expression using safe arithmetic "
            "(+, -, *, /, //, %, **, parentheses, unary minus). "
            "Use this for any arithmetic calculation instead of computing it yourself."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "The math expression to evaluate, e.g. '25 * 48' or '(20 + 10) * 4'",
                }
            },
            "required": ["expression"],
        },
    },
    {
        "name": "weather",
        "description": "Get the current weather for a city using the Open-Meteo API.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "City name, e.g. 'Mumbai'"}
            },
            "required": ["city"],
        },
    },
    {
        "name": "wikipedia",
        "description": "Get a short factual summary of a topic from Wikipedia.",
        "input_schema": {
            "type": "object",
            "properties": {
                "topic": {
                    "type": "string",
                    "description": "The topic to look up, e.g. 'Artificial Intelligence'",
                }
            },
            "required": ["topic"],
        },
    },
    {
        "name": "text_utility",
        "description": (
            "Perform simple text manipulation: count_words, count_characters, "
            "uppercase, lowercase, or reverse."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "The text to process"},
                "operation": {
                    "type": "string",
                    "enum": ["count_words", "count_characters", "uppercase", "lowercase", "reverse"],
                },
            },
            "required": ["text", "operation"],
        },
    },
    {
        "name": "prime_fibonacci",
        "description": "Check whether a number is prime, or compute the nth Fibonacci number.",
        "input_schema": {
            "type": "object",
            "properties": {
                "operation": {"type": "string", "enum": ["is_prime", "fibonacci"]},
                "number": {
                    "type": "number",
                    "description": "Number to check for primality (required when operation is 'is_prime')",
                },
                "n": {
                    "type": "integer",
                    "description": "Index of the Fibonacci sequence to compute (required when operation is 'fibonacci')",
                },
            },
            "required": ["operation"],
        },
    },
]

TOOL_META = {
    "calculator": {"icon": "🧮", "label": "Calculator"},
    "weather": {"icon": "🌤️", "label": "Weather"},
    "wikipedia": {"icon": "📖", "label": "Wikipedia"},
    "text_utility": {"icon": "🔤", "label": "Text Utility"},
    "prime_fibonacci": {"icon": "🔢", "label": "Prime/Fibonacci"},
}

REGISTERED_TOOL_NAMES = {schema["name"] for schema in TOOL_SCHEMAS}


def execute_tool(name: str, arguments: dict) -> dict:
    """Executes a registered tool by name. Raises ValueError for unknown tools,
    and the tool's own exception type for invalid input / execution failure."""
    if name == "calculator":
        return calculator.calculate(arguments.get("expression", ""))
    if name == "weather":
        return weather.get_weather(arguments.get("city", ""))
    if name == "wikipedia":
        return wikipedia.get_summary(arguments.get("topic", ""))
    if name == "text_utility":
        return text_utils.process_text(arguments.get("text", ""), arguments.get("operation", ""))
    if name == "prime_fibonacci":
        operation = arguments.get("operation")
        if operation == "is_prime":
            return prime_fibonacci.is_prime(arguments.get("number"))
        if operation == "fibonacci":
            return prime_fibonacci.fibonacci(arguments.get("n"))
        raise ValueError(f"Unknown prime_fibonacci operation: {operation}")
    raise ValueError(f"Unknown tool: {name}")
