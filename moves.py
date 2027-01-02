#!/usr/bin/env python3
"""The moves of R13-HUB-SPLIT as scripts, to run again on a later head.

  moves.py ROOT stopping worker questions settings rooms      any subset, in this order

Every move finds its functions by name, so a line number never matters; a name that is
gone or that still needs something of the module it leaves ends the run with a message.
"""
from __future__ import annotations

import ast
import builtins
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
PKG = ROOT / "custom_components/heatpump_optimizer"
LOCAL = {p.stem for p in PKG.glob("*.py")}


def names_of(text: str) -> set[str]:
    """Every name ``text`` loads, those of a quoted annotation included."""
    found: set[str] = set()
    for n in ast.walk(ast.parse(text)):
        if isinstance(n, ast.Name):
            found.add(n.id)
        for quoted in (getattr(n, "annotation", None), getattr(n, "returns", None)):
            if isinstance(quoted, ast.Constant) and isinstance(quoted.value, str):
                found |= {m.id for m in ast.walk(ast.parse(quoted.value, mode="eval")) if isinstance(m, ast.Name)}
    return found


class Mod:
    def __init__(self, name: str) -> None:
        self.name, self.path = name, PKG / f"{name}.py"
        self.read()

    def read(self) -> None:
        self.src = self.path.read_text(encoding="utf-8")
        self.lines, self.tree = self.src.splitlines(keepends=True), ast.parse(self.src)

    def write(self, src: str) -> None:
        compile(src, str(self.path), "exec")
        self.path.write_text(src, encoding="utf-8")
        self.read()

    def node(self, name: str) -> ast.stmt:
        for n in self.tree.body:
            targets = n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.AnnAssign) else []
            if getattr(n, "name", None) == name or any(getattr(t, "id", None) == name for t in targets):
                return n
        raise SystemExit(f"{self.name}.py has no top-level {name}: the move no longer fits this head")

    def span(self, name: str) -> tuple[int, int]:
        n = self.node(name)
        start = min([n.lineno, *(d.lineno for d in getattr(n, "decorator_list", []))]) - 1
        while start and self.lines[start - 1].startswith("#"):
            start -= 1
        return start, int(n.end_lineno or n.lineno)

    def take(self, names: list[str]) -> dict[str, str]:
        """Cut ``names`` out with the comment above each; their texts, by name."""
        spans = {name: self.span(name) for name in names}
        texts = {name: "".join(self.lines[a:b]) for name, (a, b) in spans.items()}
        keep = list(self.lines)
        for a, b in sorted(spans.values(), reverse=True):
            while b < len(keep) and not keep[b].strip():
                b += 1
            blank = a
            while blank and not keep[blank - 1].strip():
                blank -= 1
            gap = ["\n", "\n"] if b < len(keep) and keep[b].startswith(("def ", "async def ", "class ", "@")) else keep[blank:a]
            keep[blank:b] = gap
        self.write("".join(keep))
        return texts

    def imports(self) -> dict[str, tuple[str, str | None, str | None, bool]]:
        """Bound name -> (module, original name or None for ``import x``, asname, under TYPE_CHECKING)."""
        out: dict[str, tuple[str, str | None, str | None, bool]] = {}
        blocks = [(self.tree.body, False)] + [
            (n.body, True) for n in self.tree.body if isinstance(n, ast.If) and "TYPE_CHECKING" in ast.unparse(n.test)]
        for body, typing_only in blocks:
            for n in body:
                if isinstance(n, ast.Import):
                    for a in n.names:
                        out[a.asname or a.name.split(".")[0]] = (a.name, None, a.asname, typing_only)
                elif isinstance(n, ast.ImportFrom):
                    for a in n.names:
                        out[a.asname or a.name] = ("." * n.level + (n.module or ""), a.name, a.asname, typing_only)
        return out

    def drop_imports(self, names: set[str]) -> set[str]:
        """Drop each of ``names`` this module imports and no longer loads; what was dropped."""
        body = "".join(ast.unparse(n) + "\n" for n in self.tree.body if not isinstance(n, (ast.Import, ast.ImportFrom)))
        gone = {n for n in names & set(self.imports()) if n not in names_of(body)}
        out = list(self.lines)
        for n in sorted((x for x in ast.walk(self.tree) if isinstance(x, (ast.Import, ast.ImportFrom)) and x.col_offset in (0, 4)),
                        key=lambda x: -x.lineno):
            left = [a for a in n.names if (a.asname or a.name.split(".")[0]) not in gone]
            if len(left) == len(n.names):
                continue
            n.names = left
            out[n.lineno - 1:n.end_lineno] = [" " * n.col_offset + line(n) + "\n"] if left else []
        self.write("".join(out))
        return gone

    def add_imports(self, text: str, typing_only: bool = False) -> None:
        if typing_only:
            block = next(n for n in self.tree.body if isinstance(n, ast.If) and "TYPE_CHECKING" in ast.unparse(n.test))
            self.write("".join([*self.lines[:block.lineno], "    " + text, *self.lines[block.lineno:]]))
            return
        last = [n for n in self.tree.body if isinstance(n, ast.ImportFrom) and n.level] or [
            n for n in self.tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
        at = int(last[-1].end_lineno or 0)
        self.write("".join([*self.lines[:at], text, *self.lines[at:]]))


def line(n: ast.Import | ast.ImportFrom) -> str:
    text = ast.unparse(n)
    if len(text) <= 118:
        return text
    head, _, tail = text.partition(" import ")
    pad = " " * n.col_offset
    return f"{head} import (\n" + "".join(f"{pad}    {p},\n" for p in tail.split(", ")) + f"{pad})"


def import_text(source: Mod, body: str, skip: set[str]) -> str:
    """The imports ``body`` needs, bound as ``source`` binds them."""
    bound, runtime, typed = source.imports(), [], []
    own = {getattr(n, "name", None) for n in source.tree.body}
    for name in sorted(names_of(body) - skip - set(dir(builtins))):
        if name not in bound:
            if name in own or re.search(rf"^{name}\b", source.src, re.M):
                raise SystemExit(f"the moved code still needs {source.name}.{name}")
            continue
        module, original, asname, typing_only = bound[name]
        as_ = f" as {asname}" if asname and asname != original else ""
        (typed if typing_only else runtime).append(f"import {module}{as_}" if original is None else f"from {module} import {original}{as_}")
    order = lambda s: (2 if s.startswith("from .") else 1 if "homeassistant" in s or "numpy" in s else 0, s.startswith("from"), s)  # noqa: E731
    text = "".join(f"{s}\n" for s in sorted(runtime, key=order))
    if typed:
        text = "from typing import TYPE_CHECKING\n" + text + "\nif TYPE_CHECKING:\n" + "".join(f"    {s}\n" for s in typed)
    return merged(text)


def merged(text: str) -> str:
    """Join ``from x import a`` and ``from x import b``."""
    out: dict[str, list[str]] = {}
    for s in text.splitlines():
        head, sep, tail = s.partition(" import ")
        out.setdefault(head if sep else s, []).extend([tail] if sep else [])
    return "".join((f"{h} import {', '.join(sorted(set(t)))}\n" if t else f"{h}\n") for h, t in out.items())


def rename(text: str, table: dict[str, str]) -> str:
    return re.sub(rf"(?<![\w.])({'|'.join(map(re.escape, table))})\b", lambda m: table[m.group(1)], text) if table else text


def body_of(texts: dict[str, str], flat: tuple[str, ...] = ()) -> str:
    """Constants one under the other, functions two lines apart."""
    return "".join(t + ("" if n in flat else "\n\n") for n, t in texts.items())


def each_module(skip: tuple[str, ...] = ()) -> list[Mod]:
    return [Mod(p.stem) for p in sorted(PKG.glob("*.py")) if p.stem not in skip]


def repoint(names: dict[str, str], old: str, new: str, skip: tuple[str, ...] = ()) -> None:
    """``from .old import name`` and ``old.name`` read ``new`` instead (``names``: old name -> new name)."""
    for m in each_module(skip):
        used = [n for n in ast.walk(m.tree) if isinstance(n, ast.ImportFrom) and n.level == 1 and n.module == old
                and any(a.name in names for a in n.names)]
        lines, touched = list(m.lines), False
        for n in sorted(used, key=lambda x: -x.lineno):
            moved = [a for a in n.names if a.name in names]
            n.names = [a for a in n.names if a.name not in names]
            pad = " " * n.col_offset
            took = ", ".join(names[a.name] + (f" as {a.asname}" if a.asname else f" as {a.name}" if names[a.name] != a.name else "") for a in moved)
            lines[n.lineno - 1:n.end_lineno] = ([pad + line(n) + "\n"] if n.names else []) + [f"{pad}from .{new} import {took}\n"]
            touched = True
        src = "".join(lines)
        for name, to in names.items():
            src, n_sub = re.subn(rf"(?<![\w.]){old}\.{name}\b", f"{new}.{to}", src)
            if n_sub:
                touched = True
        if touched:
            m.write(src)
            if new in names_of(src) and new not in m.imports():  # read by the code, not named in a docstring
                m.add_imports(f"from . import {new}" + chr(10), m.imports().get(old, ("", None, None, False))[3])
            m.drop_imports({old})
            print(f"  re-pointed {m.name}.py: {old} -> {new}")


def stopping() -> None:
    """The stop flag leaves solve_gate for log_latch, which its docstring already calls a leaf."""
    gate, latch = Mod("solve_gate"), Mod("log_latch")
    texts = gate.take(["WORKER_STOPPING", "worker_stopping"])
    latch.drop_imports(set())
    src = latch.src.replace("from .solve_gate import worker_stopping\n", "")
    latch.write(src)
    at = latch.node("_LOGGER").end_lineno
    latch.write("".join([*latch.lines[:at], "\n", texts["WORKER_STOPPING"], *latch.lines[at:]]))
    latch.write(latch.src.rstrip("\n") + "\n\n\n" + texts["worker_stopping"])
    gate.drop_imports({"DOMAIN"})
    repoint({"WORKER_STOPPING": "WORKER_STOPPING", "worker_stopping": "worker_stopping"}, "solve_gate", "log_latch", ("log_latch",))


TRANSPORT = ["PROCESS_REPLY_TIMEOUT_S", "_SHUTDOWN_LOCK_TIMEOUT_S", "_PROCESS_LOCK", "_PROCESS_WORKER", "_JOB_LOCK", "_JOB_IN_WORKER",
             "_PROCESS_ATEXIT", "_worker_env", "_ensure_worker", "_shutdown_process_pool", "_run_in_process"]
ASYNC = ["WORKER_FALLBACK_CAP", "_WORKER_FALLBACK_CAUSES", "async_register_worker_shutdown", "_await_process", "_await_off_loop",
         "_note_worker_fallback", "_clear_worker_fallback", "_await_optimize", "_raise_update_failed"]
PUBLIC_PIPE = {"_run_in_process": "run_in_process", "_shutdown_process_pool": "shutdown_process_pool"}
PUBLIC_WORKER = {"_await_process": "await_process", "_await_off_loop": "await_off_loop", "_await_optimize": "await_optimize",
                 "_raise_update_failed": "raise_update_failed", "_clear_worker_fallback": "clear_worker_fallback"}
CANCEL = '''def cancel_job(cancelled: threading.Event) -> None:
    """Drop ``cancelled``'s job (D14-s3-02): queued, it never runs; in the worker, the worker is killed, as at stop."""
    with _JOB_LOCK:
        cancelled.set()
        if _JOB_IN_WORKER is not None and _JOB_IN_WORKER[0] is cancelled:
            _JOB_IN_WORKER[1].kill()
'''
CANCEL_OLD = '''        with _JOB_LOCK:
            cancelled.set()
            if _JOB_IN_WORKER is not None and _JOB_IN_WORKER[0] is cancelled:
                _JOB_IN_WORKER[1].kill()
'''


def worker() -> None:
    hub, pipe = Mod("coordinator"), Mod("worker_pipe")
    before = hub.imports()
    logger = 'logging.getLogger(__name__)'
    texts = hub.take([*TRANSPORT, *ASYNC])
    lower, upper = {n: texts[n] for n in TRANSPORT}, {n: texts[n] for n in ASYNC}
    # transport: below the gate, standard library and work only
    source = Mod("coordinator")
    flat = tuple(n for n in TRANSPORT if not n.startswith(("_worker", "_ensure", "_shutdown", "_run")))
    down = rename(body_of(lower, flat).replace("worker_pipe.", ""), PUBLIC_PIPE).replace("``_await_process``", "``solve_worker.await_process``")
    have = set(pipe.imports()) | {getattr(n, "name", "") for n in pipe.tree.body}
    need = import_text_from(before, down + CANCEL, have | set(lower) | set(PUBLIC_PIPE.values()) | {"_LOGGER", "cancel_job"})
    pipe.add_imports(need + f"\n_LOGGER = {logger}\n" + ("" if "logging" in have else ""))
    if "logging" not in pipe.imports():
        pipe.write(pipe.src.replace("\nimport os\n", "\nimport logging\nimport os\n", 1))
    pipe.write(pipe.src.rstrip("\n") + "\n\n\n" + down.rstrip("\n") + "\n\n\n" + CANCEL)
    # the awaiting half: above the gate, the latch and the notices
    up = body_of(upper, ("WORKER_FALLBACK_CAP", "_WORKER_FALLBACK_CAUSES"))
    if CANCEL_OLD not in up:
        raise SystemExit("_await_process no longer cancels as it did: read it before moving")
    up = rename(up.replace(CANCEL_OLD, "        worker_pipe.cancel_job(cancelled)\n"), PUBLIC_WORKER)
    up = rename(up, {"_create_issue": "issues.create_issue"})
    up = rename(up, {k: f"worker_pipe.{v}" for k, v in PUBLIC_PIPE.items()} | {"PROCESS_REPLY_TIMEOUT_S": "worker_pipe.PROCESS_REPLY_TIMEOUT_S"})
    before.setdefault("HeatPumpOptimizerConfigEntry", (".coordinator", "HeatPumpOptimizerConfigEntry", None, True))
    need = import_text_from(before, up, set(upper) | set(PUBLIC_WORKER.values()) | {"_LOGGER"})
    (PKG / "solve_worker.py").write_text(
        '"""The solve worker, awaited from the event loop: what Home Assistant waits for, and what happens when the worker cannot answer.\n\n'
        "``worker_pipe`` holds the child process itself; this module parks the loop on it, falls back to the executor or to the last\n"
        'plan, and keeps the notice that says so. It reads the solve gate and the notices, which ``worker_pipe`` lies below.\n"""\n'
        f"from __future__ import annotations\n\nimport logging\n{need}\n_LOGGER = {logger}\n\n" + up.rstrip("\n") + "\n", encoding="utf-8")
    compile((PKG / "solve_worker.py").read_text(), "solve_worker.py", "exec")
    hub = Mod("coordinator")
    kept = [n for n in PUBLIC_WORKER if n in names_of(hub.src)]
    hub.add_imports("from .solve_worker import (\n" + "".join(f"    {PUBLIC_WORKER[n]} as {n},\n" for n in kept) + ")\n")
    gone = hub.drop_imports(names_of(body_of(texts)))
    late = "PROCESS_REPLY_TIMEOUT_S"
    if late in names_of(hub.src):
        hub.write(rename(hub.src, {late: "worker_pipe." + late}))
        if "worker_pipe" not in hub.imports():
            hub.add_imports("from . import worker_pipe" + chr(10))
    left = names_of(hub.src) & ({*TRANSPORT, *ASYNC} - set(kept))
    if left:
        raise SystemExit(f"the coordinator still reads {sorted(left)}")
    print("  imports the coordinator no longer needs:", ", ".join(sorted(gone)))
    for name in ("button", "services"):
        m = Mod(name)
        if "ProcessWorkerUnavailable" in m.imports() and m.imports()["ProcessWorkerUnavailable"][0] == ".coordinator":
            repoint({"ProcessWorkerUnavailable": "ProcessWorkerUnavailable"}, "coordinator", "worker_pipe",
                    tuple(x for x in LOCAL | {"solve_worker"} if x != name))
    init = Mod("__init__")
    init.write(init.src.replace("coordinator_module.async_register_worker_shutdown(", "solve_worker.async_register_worker_shutdown("))
    init.add_imports("from . import solve_worker\n")


def import_text_from(bound: dict, body: str, skip: set[str]) -> str:
    shell = object.__new__(Mod)
    shell.name, shell.src, shell.tree = "coordinator", Mod("coordinator").src, ast.parse("")
    shell.imports = lambda: bound  # type: ignore[method-assign]
    return import_text(shell, body, skip)


def questions() -> None:
    """Has the house a wood boiler, has it a room heater: asked of the settings."""
    wood, source, entry = Mod("wood_fuel"), Mod("room_source"), Mod("entry_config")
    texts = wood.take(["wood_furnace_inferred", "wood_furnace_on"])
    consts = names_of("".join(texts.values())) & set(wood.imports())
    source.take(["configured"])
    asks = ('def room_source_configured(config: Mapping[str, Any] | EntryConfig | None) -> bool:\n'
            '    """Whether any room-source slot names a kind this version knows."""\n'
            '    ec = EntryConfig.from_mapping(config or {})\n'
            '    return not {ec.room_source_a_kind, ec.room_source_b_kind}.isdisjoint(ROOM_SOURCE_KINDS[1:])\n')
    entry.write(entry.src.rstrip("\n") + "\n\n\n" + texts["wood_furnace_inferred"] + "\n\n" + texts["wood_furnace_on"] + "\n\n" + asks)
    want = sorted((consts | {"ROOM_SOURCE_KINDS"}) - set(entry.imports()))
    entry.add_imports("from .const import (\n" + "".join(f"    {c},\n" for c in want) + ")\n")
    wood.drop_imports(consts)
    wood.add_imports("from .entry_config import wood_furnace_on\n")
    repoint({"wood_furnace_on": "wood_furnace_on", "wood_furnace_inferred": "wood_furnace_inferred"}, "wood_fuel", "entry_config", ("wood_fuel", "entry_config"))
    repoint({"configured": "room_source_configured"}, "room_source", "entry_config", ("room_source", "entry_config"))


def needed(mod: Mod, seeds: list[str]) -> list[str]:
    """``seeds`` and every top-level name of ``mod`` they read, in the file's order."""
    tops: dict[str, ast.stmt] = {}
    for n in mod.tree.body:
        targets = n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.AnnAssign) else []
        for name in [getattr(n, "name", None), *(getattr(t, "id", None) for t in targets)]:
            if name:
                tops[name] = n
    want, todo = set(), list(seeds)
    while todo:
        name = todo.pop()
        if name in want:
            continue
        want.add(name)
        a, b = mod.span(name)
        todo += [x for x in names_of("".join(mod.lines[a:b])) if x in tops]
    return [n for n in tops if n in want]


def settings() -> None:
    """The stored shape of a zone group and its parse lie below physics; so does the valve's list of write targets."""
    groups, entry, valve, const = Mod("zone_groups"), Mod("entry_config"), Mod("mixing_valve"), Mod("const")
    seeds = sorted({a.name for n in ast.walk(entry.tree) if isinstance(n, ast.ImportFrom) and n.module == "zone_groups" for a in n.names})
    names, bound = needed(groups, seeds), groups.imports()
    kinds = {n: type(groups.node(n)).__name__ for n in names}
    texts = groups.take(names)
    body = body_of(texts, tuple(n for n in names if "Assign" in kinds[n]))
    need = import_text_from(bound, body, set(names))
    (PKG / "zone_spec.py").write_text(
        '"""A zone group as the settings store it: its fields, its parse, and the rules between the groups of a house.\n\n'
        'Physics reads the parsed groups (``zone_groups``); the settings read them without loading physics.\n"""\n'
        f"from __future__ import annotations\n\n{need}\n" + body.rstrip("\n") + "\n", encoding="utf-8")
    compile((PKG / "zone_spec.py").read_text(), "zone_spec.py", "exec")
    groups = Mod("zone_groups")
    back = sorted(names_of(groups.src) & set(names))
    groups.add_imports(f"from .zone_spec import {', '.join(back)}\n")
    groups.drop_imports(names_of(body))
    print(f"  {len(names)} names to zone_spec.py; zone_groups reads back {back}")
    repoint({n: n for n in names}, "zone_groups", "zone_spec", ("zone_groups", "zone_spec"))
    kinds_ = ["WRITE_TARGET_INDOOR", "WRITE_TARGET_FLOW", "WRITE_TARGET_KINDS"]
    told = valve.take(kinds_)
    const.write(const.src.rstrip("\n") + "\n\n" + "".join(told.values()))
    valve = Mod("mixing_valve")
    used = sorted(names_of(valve.src) & set(kinds_))
    if used:
        valve.add_imports(f"from .const import {', '.join(used)}\n")
    repoint({n: n for n in kinds_}, "mixing_valve", "const", ("mixing_valve", "const"))


def rooms() -> None:
    """The floor lift leaves the room readings: ``rooms`` keeps what a thermometer says, ``room_lift`` what a solve is given for it."""
    old = Mod("rooms")
    lift = ["ROOM_LIFT_CAP_C", "ROOM_LIFT_RAMP_C_PER_H", "ROOM_LIFT_DEADBAND_C", "HeldLift", "FloorLimits", "_LIFTS", "lift_of", "hold",
            "gate", "largest_shortfall", "_comfort_at", "_margins", "resolve", "_resolve_groups", "floor_limits", "_lift_series"]
    bound = old.imports()
    texts = old.take(lift)
    body = body_of(texts, ("ROOM_LIFT_CAP_C", "ROOM_LIFT_RAMP_C_PER_H", "ROOM_LIFT_DEADBAND_C"))
    for name in ("RoomReading", "TARGET_COUNTS_IN", "summarize", "usable_c"):
        bound[name] = (".rooms", name, None, False)
    need = import_text_from(bound, body, set(lift))
    (PKG / "room_lift.py").write_text(
        '"""The floor lift (#3616, phase 2): what a solve is given for a room short of its own target.\n\n'
        "It raises the solve's comfort floor, through the margin array the solver already takes, by no more than the house's own\n"
        'band (:func:`resolve`, :func:`floor_limits`). ``rooms`` holds the readings and knows nothing of the solver.\n"""\n'
        f"from __future__ import annotations\n\n{need}\n" + body.rstrip("\n") + "\n", encoding="utf-8")
    compile((PKG / "room_lift.py").read_text(), "room_lift.py", "exec")
    old = Mod("rooms")
    src = old.src.replace("# -- The floor lift (phase 2) ------------------------------------------------\n", "").rstrip("\n") + "\n"
    src = src.replace("if TYPE_CHECKING:\n    from .optimizer import OptimizationConfig\n", "if TYPE_CHECKING:\n    from .room_lift import HeldLift\n")
    old.write(src)
    old.drop_imports(names_of(body))
    repoint({n: n for n in lift if not n.startswith("_")}, "rooms", "room_lift", ("rooms", "room_lift"))


if __name__ == "__main__":
    for step in sys.argv[2:]:
        print(step)
        globals()[step]()
