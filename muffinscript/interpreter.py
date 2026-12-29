import re
import time
from typing import Any

from muffinscript.ast import (
    ArithmeticNode,
    AssignNode,
    BoolNode,
    CatNode,
    FloatNode,
    IntNode,
    NullNode,
    PrintNode,
    SleepNode,
    StringNode,
)
from muffinscript.ast.base import (
    ForLoopNode,
    IfNode,
)
from muffinscript.ast.standard_lib import (
    FloatCoerceNode,
    IntCoerceNode,
    StringCoerceNode,
    TypeCheckNode,
)
from muffinscript.ast.types import ListNode
from muffinscript.constants import (
    INVALID_COERCION,
    PYTHON_TO_MUFFIN_TYPES,
    SUPPORTED_OPERATORS,
    SUPPORTED_TYPES,
    UNDEFINED_VARIABLE,
    UNSUPPORTED_STATEMENT,
)
from muffinscript.errors import (
    MuffinScriptBaseError,
    MuffinScriptRuntimeError,
)


def evaluate(node: Any, variables: dict[str, SUPPORTED_TYPES], line_number: int) -> SUPPORTED_TYPES:
    """Evaluates tokens to determine what to run."""
    if isinstance(node, PrintNode):
        print(evaluate(node.value, variables, line_number))
    elif isinstance(node, AssignNode):
        variables[node.var_name] = evaluate(node.expression, variables, line_number)
        return variables[node.var_name]
    elif isinstance(node, StringNode):
        if node.value in variables:
            return variables[str(node.value)]
        # String interpolation
        variables_to_replace = re.findall(r"#\{(.*?)}", str(node.value))
        if variables_to_replace:
            for var in variables_to_replace:
                if var in variables:
                    node.value = str(node.value).replace(f"#{{{var}}}", str(variables[var]))
                else:
                    raise MuffinScriptRuntimeError(UNDEFINED_VARIABLE, line_number)
        return node.value
    elif isinstance(node, (IntNode, FloatNode, BoolNode, NullNode)):
        return node.value
    elif isinstance(node, ListNode):
        return [evaluate(item, variables, line_number) for item in node.items]
    elif isinstance(node, ForLoopNode):
        if isinstance(node.iterable, str) and node.iterable in variables:
            iterable = variables[node.iterable]
        else:
            iterable = node.iterable
        if isinstance(iterable, ListNode):
            iterable = evaluate(iterable, variables, line_number)
        if not isinstance(iterable, list):
            raise MuffinScriptRuntimeError(UNSUPPORTED_STATEMENT, line_number)
        results = []
        for item in iterable:
            variables[node.item_name] = item
            for body_line in node.body:
                results.append(evaluate(body_line, variables, line_number))
        return results
    elif isinstance(node, ArithmeticNode):
        left = evaluate(node.left, variables, line_number)
        right = evaluate(node.right, variables, line_number)
        try:
            return SUPPORTED_OPERATORS[node.operator](left, right)
        except (TypeError, ZeroDivisionError) as error:
            raise MuffinScriptRuntimeError(str(error), line_number)
    elif isinstance(node, CatNode):
        return "".join([str(evaluate(arg, variables, line_number)) for arg in node.args])
    elif isinstance(node, SleepNode):
        time.sleep(evaluate(node.duration, variables, line_number))  # type: ignore
    elif isinstance(node, StringCoerceNode):
        return str(evaluate(node.value, variables, line_number))
    elif isinstance(node, IntCoerceNode):
        try:
            return int(evaluate(node.value, variables, line_number))  # type: ignore
        except (TypeError, ValueError):
            raise MuffinScriptRuntimeError(INVALID_COERCION, line_number)
    elif isinstance(node, FloatCoerceNode):
        try:
            return float(evaluate(node.value, variables, line_number))  # type: ignore
        except (TypeError, ValueError):
            raise MuffinScriptRuntimeError(INVALID_COERCION, line_number)
    elif isinstance(node, TypeCheckNode):
        if isinstance(node.value, BoolNode):
            return "bool"
        if isinstance(node.value, NullNode):
            return "null"
        value = evaluate(node.value, variables, line_number)
        # Booleans and null are stored as the strings "true", "false" and "null"
        if isinstance(node.value, str) and node.value in variables:
            if value in ("true", "false"):
                return "bool"
            if value == "null":
                return "null"
        python_type = type(value)
        muffin_type = PYTHON_TO_MUFFIN_TYPES.get(python_type)
        if muffin_type is None:
            raise MuffinScriptBaseError()
        return muffin_type
    elif isinstance(node, IfNode):
        condition = evaluate(node.condition, variables, line_number)
        results = []
        if condition and condition not in ("false", "null"):
            for statement in node.body:
                results.append(evaluate(statement, variables, line_number))
        elif node.else_body:
            for statement in node.else_body:
                results.append(evaluate(statement, variables, line_number))
        return results
    elif node in variables:
        return variables[node]
    elif isinstance(node, str):
        # String literals keep their quotes as raw tokens (eg: comparisons)
        if len(node) >= 2 and node[0] == node[-1] and node[0] in ('"', "'"):
            return node[1:-1]
        # If we got here, we have an undefined variable
        raise MuffinScriptRuntimeError(UNDEFINED_VARIABLE, line_number)
    elif node is True:
        return "true"
    elif node is False:
        return "false"
    elif node is None:
        return "null"

    return node
