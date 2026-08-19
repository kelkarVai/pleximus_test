def is_prime(number: int):
    if not isinstance(number, int):
        return {"error": "Number must be an integer"}
    if number < 2:
        return {"number": number, "is_prime": False}
    if number == 2:
        return {"number": number, "is_prime": True}
    if number % 2 == 0:
        return {"number": number, "is_prime": False}
    i = 3
    while i * i <= number:
        if number % i == 0:
            return {"number": number, "is_prime": False}
        i += 2
    return {"number": number, "is_prime": True}

def fibonacci(n: int):
    if not isinstance(n, int):
        return {"error": "n must be an integer"}
    if n < 0:
        return {"error": "n must be non-negative"}
    if n == 0:
        return {"n": 0, "value": 0}
    if n == 1:
        return {"n": 1, "value": 1}
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return {"n": n, "value": b}

def run_prime_fibonacci(operation: str, number: int):
    op = (operation or "").strip().lower()
    if op == "is_prime":
        return is_prime(number)
    if op == "fibonacci":
        return fibonacci(number)
    return {"error": f"Unsupported operation '{operation}'"}