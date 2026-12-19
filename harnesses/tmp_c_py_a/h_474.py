"""D6 c_py_a harness: suggest_settings' bad-format refusal advises an action the same action refuses.

Usage: python3 h_474.py [ROOT]   (ROOT = a tree holding custom_components/ and tests/hastub; default the baseline worktree)
Instrumented symbol: custom_components.heatpump_optimizer.services:handle_suggest_settings.
Count key: the message the production handler RAISES. A row is false when a ServiceValidationError message raised by
handle_suggest_settings advises "leave it empty to go back" while the handler, driven with an empty reply and no AI Task
entity, raises a refusal instead of going back (a service call has nowhere to go back to).
Null control: the one-source refusal's own claim ("not both") driven with both sources set - it must hold (0).
Prints RESULT false_rows=<n> and RESULT null_control_false=<n>.
"""
import ast, asyncio, os, pathlib, subprocess, sys, types

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else
                    "/tmp/claude-0/-home-user-heatpump-optimizer/ed959517-1161-575d-9126-fa658abe91b9/scratchpad/wt").resolve()
sys.path[:0] = [str(ROOT / "tests/hastub"), str(ROOT)]
os.chdir(ROOT)
from custom_components.heatpump_optimizer import services  # noqa: E402

PHRASE = "leave it empty to go back"


def raised_messages(fn):
    """Every ServiceValidationError literal message the handler can raise (read off its AST)."""
    tree = ast.parse(pathlib.Path(services.__file__).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.AsyncFunctionDef) and node.name == fn:
            for call in ast.walk(node):
                if isinstance(call, ast.Call) and getattr(call.func, "id", "") == "ServiceValidationError" and call.args:
                    a = call.args[0]
                    if isinstance(a, ast.Constant) and isinstance(a.value, str):
                        yield a.value


def drive(answer, entity):
    data = {"answer": answer}
    if entity is not None:
        data["ai_task_entity"] = entity
    try:
        asyncio.run(services.handle_suggest_settings(None, types.SimpleNamespace(data=data)))
        return None
    except Exception as err:  # noqa: BLE001
        return str(err)


msgs = list(raised_messages("handle_suggest_settings"))
advising = [m for m in msgs if PHRASE in m]
empty_outcome = drive("", None)
false_rows = sum(1 for _ in advising) if empty_outcome is not None else 0
print(f"# advising messages: {advising}")
print(f"# empty reply, no entity -> {empty_outcome!r}")
both_outcome = drive("x", "ai_task.y")
null_false = 0 if (both_outcome and "not both" in both_outcome) else 1
print(f"# both sources -> {both_outcome!r}")
print(f"RESULT false_rows={false_rows}")
print(f"RESULT null_control_false={null_false}")
