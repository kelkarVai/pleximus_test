def text_utility(operation: str, text: str):
    if text is None or text == "":
        return {"error": "Text input is empty"}

    op = (operation or "").strip().lower()

    if op == "count_words":
        return {"operation": op, "result": len(text.split())}
    if op == "count_characters":
        return {"operation": op, "result": len(text)}
    if op == "uppercase":
        return {"operation": op, "result": text.upper()}
    if op == "lowercase":
        return {"operation": op, "result": text.lower()}
    if op == "reverse":
        return {"operation": op, "result": text[::-1]}

    return {"error": f"Unsupported text operation '{operation}'"}