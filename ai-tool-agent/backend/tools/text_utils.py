"""Local text manipulation utility."""

SUPPORTED_OPERATIONS = {"count_words", "count_characters", "uppercase", "lowercase", "reverse"}


class TextUtilError(Exception):
    pass


def process_text(text: str, operation: str) -> dict:
    if text is None or text == "":
        raise TextUtilError("Input text is empty")
    if operation not in SUPPORTED_OPERATIONS:
        raise TextUtilError(
            f"Unsupported operation '{operation}'. Supported: {', '.join(sorted(SUPPORTED_OPERATIONS))}"
        )

    if operation == "count_words":
        result = len(text.split())
    elif operation == "count_characters":
        result = len(text)
    elif operation == "uppercase":
        result = text.upper()
    elif operation == "lowercase":
        result = text.lower()
    else:  # reverse
        result = text[::-1]

    return {"text": text, "operation": operation, "result": result}
