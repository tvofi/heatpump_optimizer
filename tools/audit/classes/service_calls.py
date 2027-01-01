"""What sends a service call, for every census of the package's writes.

Two spellings send: `<x>.services.async_call(domain, service, data)`, and the
write door's `call` and `send_command` (`write_door.py`, ADR-R13-001), which
take `hass` first. A census that knows only the first counts one write, the
door's own, and no longer sees which function commands which domain.
"""
from __future__ import annotations

import ast

DOOR, DOOR_SENDS = "write_door", frozenset({"call", "send_command"})


def door_names(tree: ast.AST) -> set[str]:
    """The local names a module gives the door's functions."""
    return {a.asname or a.name for n in ast.walk(tree)
            if isinstance(n, ast.ImportFrom) and n.level and n.module == DOOR for a in n.names if a.name in DOOR_SENDS}


def sender(node: ast.AST, names: set[str]) -> int | None:
    """The place of the domain among the arguments of the sender ``node`` names, called or handed on; None for no sender.

    ``names`` is :func:`door_names` of its module.
    """
    if isinstance(node, ast.Attribute) and node.attr == "async_call":
        return 0 if isinstance(node.value, ast.Attribute) and node.value.attr == "services" else None
    if isinstance(node, ast.Attribute) and node.attr in DOOR_SENDS:
        return 1 if isinstance(node.value, ast.Name) and node.value.id == DOOR else None
    return 1 if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id in names else None


def sent(call: ast.AST, names: set[str]) -> list[ast.expr] | None:
    """The arguments from the domain on of a ``call`` that sends, else None."""
    at = sender(call.func, names) if isinstance(call, ast.Call) else None
    return None if at is None else call.args[at:]


def domain_node(call: ast.Call, names: set[str]) -> ast.expr | None:
    """The domain a sending ``call`` is given, by place or by keyword."""
    args = sent(call, names)
    return args[0] if args else next((k.value for k in call.keywords if k.arg == "domain"), None)
