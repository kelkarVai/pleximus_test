import ast
import operator as op

_ALLOWED_OPERATORS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Pow: op.pow,
    ast.Mod: op.mod,
    ast.USub: op.neg,
    ast.UAdd: op.pos,
}

def _safe_eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_OPERATORS:
        left = _safe_eval(node.left)
        right = _safe_eval(node.right)
        return _ALLOWED_OPERATORS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_OPERATORS:
        return _ALLOWED_OPERATORS[type(node.op)](_safe_eval(node.operand))
    raise ValueError("Unsupported expression")

def calculate(expression: str):
    if not expression or not expression.strip():
        return {"error": "Empty expression"}
    try:
        expr = expression.replace("×", "*").replace("÷", "/")
        tree = ast.parse(expr, mode='eval')
        result = _safe_eval(tree.body)
        return {"result": result}
    except ZeroDivisionError:
        return {"error": "Division by zero"}
    except Exception:
        return {"error": "Invalid mathematical expression"}