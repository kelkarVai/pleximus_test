"""Local mathematical utilities: primality check and Fibonacci sequence."""


class PrimeFibonacciError(Exception):
    pass


def is_prime(number) -> dict:
    if number is None:
        raise PrimeFibonacciError("A number is required")
    try:
        f = float(number)
    except (TypeError, ValueError):
        raise PrimeFibonacciError("Invalid number")
    if not f.is_integer():
        raise PrimeFibonacciError("Number must be an integer")

    n = int(f)
    if n < 2:
        return {"number": n, "is_prime": False}
    if n in (2, 3):
        return {"number": n, "is_prime": True}
    if n % 2 == 0:
        return {"number": n, "is_prime": False}

    i = 3
    while i * i <= n:
        if n % i == 0:
            return {"number": n, "is_prime": False}
        i += 2
    return {"number": n, "is_prime": True}


def fibonacci(n) -> dict:
    if n is None:
        raise PrimeFibonacciError("A value for n is required")
    try:
        n = int(n)
    except (TypeError, ValueError):
        raise PrimeFibonacciError("Invalid value for n")
    if n < 0:
        raise PrimeFibonacciError("n must be non-negative")

    if n == 0:
        return {"n": n, "value": 0}

    a, b = 0, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return {"n": n, "value": b}
