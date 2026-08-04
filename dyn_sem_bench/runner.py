"""Execution utilities for generated code candidates."""

from __future__ import annotations

from typing import Any


def load_function(source: str, function_name: str):
    namespace = {"__builtins__": {"abs": abs, "all": all, "len": len, "list": list, "max": max, "min": min, "range": range, "sorted": sorted, "sum": sum, "zip": zip}}
    exec(source, namespace, namespace)
    if function_name not in namespace:
        raise NameError(f"function not defined: {function_name}")
    return namespace[function_name]


def approximately_equal(left: Any, right: Any, tol: float = 1e-8) -> bool:
    if isinstance(left, float) or isinstance(right, float):
        return abs(float(left) - float(right)) <= tol
    if isinstance(left, (list, tuple)) and isinstance(right, (list, tuple)):
        if len(left) != len(right):
            return False
        return all(approximately_equal(a, b, tol=tol) for a, b in zip(left, right))
    return left == right

