"""Safe arithmetic calculator. Never uses eval()/exec() - parses an AST and
only evaluates a small whitelist of numeric operators."""

import ast
import operator as op

_ALLOWED_OPERATORS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.FloorDiv: op.floordiv,
    ast.Mod: op.mod,
    ast.Pow: op.pow,
    ast.USub: op.neg,
    ast.UAdd: op.pos,
}


class CalculatorError(Exception):
    pass


def _eval_node(node):
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        raise CalculatorError("Only numeric constants are allowed")

    if isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in _ALLOWED_OPERATORS:
            raise CalculatorError(f"Operator '{op_type.__name__}' is not allowed")
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        if op_type in (ast.Div, ast.FloorDiv, ast.Mod) and right == 0:
            raise CalculatorError("Division by zero")
        return _ALLOWED_OPERATORS[op_type](left, right)

    if isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in _ALLOWED_OPERATORS:
            raise CalculatorError(f"Operator '{op_type.__name__}' is not allowed")
        return _ALLOWED_OPERATORS[op_type](_eval_node(node.operand))

    raise CalculatorError(f"Unsupported expression element: {type(node).__name__}")


def calculate(expression: str) -> dict:
    if not expression or not str(expression).strip():
        raise CalculatorError("Expression is empty")
    try:
        tree = ast.parse(expression, mode="eval")
        result = _eval_node(tree.body)
    except CalculatorError:
        raise
    except SyntaxError as exc:
        raise CalculatorError(f"Invalid expression syntax: {exc.msg}")
    except ZeroDivisionError:
        raise CalculatorError("Division by zero")
    except Exception as exc:  # noqa: BLE001
        raise CalculatorError(f"Could not evaluate expression: {exc}")

    return {"expression": expression, "result": result}
