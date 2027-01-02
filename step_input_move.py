#!/usr/bin/env python3
"""R13-STEP-INPUT, trial: the step takes its input record and returns what it booked; every call site is moved by rule.

  python3 step_input_move.py <tree>           move the tree in place: definitions by anchor, calls by rule
  python3 step_input_move.py <tree> --dry     the same, nothing written
  python3 step_input_move.py --compare <tree before> <tree after>   every argument of every call is in the field it had

Definitions (``definitions.py`` beside this file) are replaced by their exact text. An anchor that is not there
exactly once is printed as ANCHOR and the run ends 1: somebody changed that function, and its part is done by hand.
Calls are found in the syntax tree, never by text:
  X.simulate_step(state, power, out, ...)  ->  X.simulate_step(state, StepInput(power, out, ...), dt).state
  X.simulate_trajectory_with_dhw(..., dt_hours=, step_hours=, dhw_draw_rates=, valve_targets=, trail=)  ->  (..., DhwWalk(...))
  X._step_source_kw after a step of X in the same function  ->  X_booked.source_kw, bound at every step of X there
What no rule can move (``*args``, ``**kw``, a stand-in for the step, a figure read in another function) is printed as HAND.
"""
from __future__ import annotations

import argparse
import ast
import io
import re
import sys
import tokenize
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = "custom_components/heatpump_optimizer"
WHERE = (PKG, "tests", "tools", "dev/audit/harnesses")
STEP = ("state", "electrical_power", "outdoor_temp", "wind_speed", "precipitation", "solar_radiation", "dt_hours",
        "external_heat_kw", "valve_target", "humidity", "hour_of_day", "measured_heat_kw", "source", "house_heat_kw",
        "room_heat_kw", "level_kw", "limits", "house")
FIELD = {"electrical_power": "electrical_power", "outdoor_temp": "outdoor", "wind_speed": "wind", "precipitation": "rain",
         "solar_radiation": "sun", "humidity": "humidity", "external_heat_kw": "ext_kw", "source": "source",
         "room_heat_kw": "room_heat_kw", "level_kw": "level_kw", "measured_heat_kw": "measured_kw",
         "valve_target": "valve_target", "hour_of_day": "hour_of_day"}
WALK_ARGS = ("initial_state", "space_power_schedule", "dhw_power_schedule", "weather")
WALK = {"step_hours": "step_hours", "dt_hours": "dt_hours", "dhw_draw_rates": "draw_rates", "valve_targets": "valve_targets", "trail": "trail"}
SIDE = {"_step_buffer_refused": "buffer_refused_kw", "_step_wood_refused": "wood_refused_kw", "_step_source_kw": "source_kw",
        "_step_emitter_kwh": "emitter_kwh", "_step_wood_draw_kw": "wood_draw_kw", "_step_wood_loss_kw": "wood_loss_kw",
        "_step_house": "metered"}
WIDTH = 150


class Text:
    """A source file by byte offsets, which is how the syntax tree counts."""

    def __init__(self, path):
        self.path, self.raw = path, path.read_bytes()
        self.tree = ast.parse(self.raw)
        self.starts, at = [], 0
        for line in self.raw.splitlines(keepends=True):
            self.starts.append(at)
            at += len(line)
        self.up = {child: node for node in ast.walk(self.tree) for child in ast.iter_child_nodes(node)}
        self.comments, self.calls = None, None

    def line(self, number):
        return self.raw[self.starts[number - 1]:self.starts[number] if number < len(self.starts) else len(self.raw)]

    def calls_of(self, scope):
        """The calls standing in ``scope`` itself."""
        if self.calls is None:
            self.calls = {}
            for node in self.up:
                if isinstance(node, ast.Call):
                    self.calls.setdefault(self.scope(node), []).append(node)
        return self.calls.get(scope, [])

    def span(self, node):
        return self.starts[node.lineno - 1] + node.col_offset, self.starts[node.end_lineno - 1] + node.end_col_offset

    def of(self, node):
        begin, end = self.span(node)
        return self.raw[begin:end].decode()

    def scope(self, node):
        while node in self.up:
            node = self.up[node]
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                return node
        return self.tree

    def statement(self, node):
        while not isinstance(node, ast.stmt):
            node = self.up[node]
        return node


def named(call, order, strict=True):
    """The call's arguments by parameter name, or ``None`` where a star hides them."""
    if any(isinstance(a, ast.Starred) for a in call.args) or any(k.arg is None for k in call.keywords) or len(call.args) > len(order):
        return None
    got = dict(zip(order, call.args))
    got.update({k.arg: k.value for k in call.keywords})
    return got


def is_step(node):
    return isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "simulate_step"


def moved_already(call):
    """A call in the new shape: its second argument is the record."""
    second = call.args[1] if len(call.args) > 1 else next((k.value for k in call.keywords if k.arg == "step"), None)
    return second is not None and ("StepInput" in ast.dump(second) or (isinstance(second, ast.Name) and second.id == "step") or (
        isinstance(second, ast.Attribute) and second.attr == "step"))


def laid_out(head, parts, indent):
    """``head(parts)`` on one line, or its arguments on lines of their own where that is too long."""
    line = f"{head}({', '.join(parts)})"
    if "\n" not in line and len(indent) + len(line) <= WIDTH:
        return line
    rows, row = [], ""
    for part in parts:
        if row and ("\n" in part or len(indent) + 4 + len(row) + len(part) + 2 > WIDTH):
            rows.append(row)
            row = ""
        row += (" " if row else "") + part + ","
    rows.append(row)
    return f"{head}(\n" + "\n".join(f"{indent}    {one}" for one in rows)[:-1] + ")"


def record(name, got, fields, indent, positional):
    """``StepInput(...)``: the leading fields by position, the rest by name."""
    parts, run = [], True
    for old, new in fields.items():
        if old not in got:
            run = False
            continue
        value = got[old]
        parts.append(value if run and old in positional else f"{new}={value}")
    return laid_out(name, parts, indent)


def comments_lost(text, call, kept):
    """Comments between the arguments, which no argument carries along."""
    begin, end = text.span(call)
    spans = [text.span(node) for node in kept]
    if text.comments is None:
        text.comments = [(text.starts[tok.start[0] - 1] + len(text.line(tok.start[0]).decode()[:tok.start[1]].encode()), tok.string)
                         for tok in tokenize.tokenize(io.BytesIO(text.raw).readline) if tok.type == tokenize.COMMENT]
    return [said for at, said in text.comments if begin <= at < end and not any(b <= at < e for b, e in spans)]


class Mover:
    def __init__(self, root, dry=False):
        self.root, self.dry = root, dry
        self.hand, self.counts = [], {}

    def note(self, text, node, why):
        rel = text.path.relative_to(self.root)
        self.hand.append(f"HAND {rel}:{node.lineno} {why}: {' '.join(text.of(node).split())[:150]}")

    def count(self, what, text):
        key = (what, str(text.path.relative_to(self.root)))
        self.counts[key] = self.counts.get(key, 0) + 1

    # ---- what was booked -------------------------------------------------
    def readers(self, text):
        """Receivers whose booked figures are read in the function that steps them: {(scope, receiver): name}."""
        reads, calls, bound = {}, {}, {}
        for node in ast.walk(text.tree):
            if isinstance(node, ast.Attribute) and node.attr in SIDE and not text.of(node.value).endswith("self"):
                reads.setdefault((text.scope(node), text.of(node.value)), []).append(node)
            elif is_step(node):
                calls.setdefault((text.scope(node), text.of(node.func.value)), []).append(node)
        for key, nodes in reads.items():
            scope, receiver = key
            stores = [n for n in nodes if not isinstance(n.ctx, ast.Load)]
            mine = calls.get(key, [])
            if stores or not mine or not receiver.isidentifier():
                for n in nodes:
                    self.note(text, text.statement(n), "booked figure read where the step is not called")
                continue
            strange = [n for n in nodes if not self.follows(text, n, mine, receiver)]
            for n in strange:
                self.note(text, text.statement(n), "booked figure read after other code held the model")
            if len(strange) < len(nodes):
                bound[key] = (receiver + "_booked" if receiver != "model" else "booked", set(nodes) - set(strange))
        return bound

    @staticmethod
    def order(text, node):
        begin, _ = text.span(node)
        return begin

    def follows(self, text, read, calls, receiver):
        """Whether the last step before ``read`` is one of ``calls``: nothing between them was handed the model."""
        at = self.order(text, read)
        before = [c for c in calls if text.span(c)[1] <= at]
        if not before:
            return False
        last = max(before, key=lambda c: text.span(c)[1])
        begin, _ = text.span(last)
        scope = text.scope(read)
        for node in text.calls_of(scope):
            if node is last or is_step(node):
                continue
            b, e = text.span(node)
            if not begin < b < at or e > at and b < at and read in set(ast.walk(node)):
                continue
            touched = [n for n in ast.walk(node) if isinstance(n, ast.Name) and n.id == receiver]
            plain = all(isinstance(text.up[n], ast.Attribute) and text.up[n].attr in (*SIDE, "params") for n in touched)
            opaque = isinstance(node.func, ast.Name) and self.steps_inside(text, node.func.id)
            if (touched and not plain) or opaque:
                return False
        return True

    def steps_inside(self, text, name):
        """Whether the function ``name`` of this file steps a model."""
        known = getattr(text, "steppers", None)
        if known is None:
            known = text.steppers = {
                f.name for f in ast.walk(text.tree) if isinstance(f, ast.FunctionDef)
                and any(isinstance(n, ast.Attribute) and n.attr in ("simulate_step", "replay_step", "metered_step", "simulate_trajectory_with_dhw")
                        for n in ast.walk(f))}
        return name in known

    # ---- one file --------------------------------------------------------
    def file(self, path):
        text = Text(path)
        edits, need, bound = [], {}, self.readers(text)
        package = PKG in str(path)

        def rendered(node):
            """The source of ``node`` with the calls inside it moved."""
            begin, end = text.span(node)
            inside = [(b, e, new) for b, e, new in edits if begin <= b and e <= end]
            out, at = [], begin
            for b, e, new in sorted(inside):
                if b < at:
                    continue
                out += [text.raw[at:b].decode(), new]
                at = e
            return "".join(out) + text.raw[at:end].decode()

        for (_, _), (name, nodes) in bound.items():
            for n in nodes:
                edits.append((*text.span(n), f"{name}.{SIDE[n.attr]}"))
                self.count("figure read", text)

        calls = [n for n in ast.walk(text.tree) if isinstance(n, ast.Call)]
        calls.sort(key=lambda n: (text.span(n)[1] - text.span(n)[0]))  # the inner one first
        for call in calls:
            line = text.raw[text.starts[call.lineno - 1]:].split(b"\n", 1)[0].decode()
            indent = line[:len(line) - len(line.lstrip())]
            if isinstance(call.func, ast.Attribute) and call.func.attr == "simulate_trajectory_with_dhw":
                got = named(call, WALK_ARGS)
                if got is None:
                    self.note(text, call, "star in the walk's arguments")
                    continue
                if not set(got) & set(WALK):
                    continue
                parts = [rendered(a) for a in call.args]
                parts += [f"{k}={rendered(got[k])}" for k in WALK_ARGS[len(call.args):] if k in got]
                walk = record(self.spelled(text, call, "DhwWalk", need, package), {k: rendered(v) for k, v in got.items()}, WALK, indent + "    ",
                              ("step_hours", "dt_hours"))
                parts.append(walk if len(call.args) == 4 else f"walk={walk}")
                parts += [f"{k}={rendered(v)}" for k, v in got.items() if k not in WALK and k not in WALK_ARGS]
                edits = [e for e in edits if not (text.span(call)[0] <= e[0] and e[1] <= text.span(call)[1])]
                edits.append((*text.span(call), laid_out(rendered(call.func), parts, indent)))
                self.count("walk", text)
                continue
            if not is_step(call) or moved_already(call):
                continue
            got = named(call, STEP)
            if got is None:
                self.note(text, call, "star in the step's arguments")
                continue
            if "state" not in got or set(got) - set(STEP):
                self.note(text, call, "unknown argument")
                continue
            lost = comments_lost(text, call, list(got.values()) + [call.func])
            if lost:
                self.note(text, call, f"{len(lost)} comment(s) between the arguments dropped ({' '.join(lost)[:120]})")
            src = {k: rendered(v) for k, v in got.items()}
            step = record(self.spelled(text, call, "StepInput", need, package), src, FIELD, indent + "    ",
                          ("electrical_power", "outdoor_temp", "wind_speed", "precipitation", "solar_radiation"))
            parts = [src["state"], step] + ([src["dt_hours"]] if "dt_hours" in src else [])
            parts += [f"{k}={src[k]}" for k in ("house_heat_kw", "limits") if k in src]
            new = laid_out(rendered(call.func), parts, indent)
            begin, end = text.span(call)
            up, key = text.up[call], (text.scope(call), text.of(call.func.value))
            edits = [e for e in edits if not (begin <= e[0] and e[1] <= end)]
            if key in bound:
                name = bound[key][0]
                if isinstance(up, ast.Assign) and len(up.targets) == 1 and up.value is call and isinstance(up.targets[0], (ast.Name, ast.Attribute)):
                    target = text.span(up.targets[0])
                    edits += [(target[1], target[1], f", {name}"), (begin, end, new)]
                elif isinstance(up, ast.Expr):
                    edits.append((begin, end, f"{name} = {new}.booked"))
                else:
                    self.note(text, call, "the step and its figures in one expression")
                    edits.append((begin, end, f"{new}.state"))
            elif isinstance(up, ast.Expr):
                edits.append((begin, end, new))
            else:
                edits.append((begin, end, f"{new}.state"))
            self.count("step", text)
        for node in ast.walk(text.tree):
            if isinstance(node, ast.Attribute) and node.attr == "simulate_step" and not is_step(text.up[node]):
                if not (isinstance(text.up[node], ast.Call) and text.up[node].func is node):
                    self.note(text, text.statement(node), "the step named, not called")
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == "simulate_step" and not package:
                self.note(text, node, "a stand-in for the step")
        for at, line in need.values():
            edits.append((at, at, line))
        if not edits:
            return
        out, at = [], 0
        for b, e, new in sorted(edits, key=lambda x: (x[0], x[1])):
            if b < at:
                raise SystemExit(f"{path}: two edits overlap at byte {b}")
            out += [text.raw[at:b], new.encode()]
            at = e
        new = b"".join(out) + text.raw[at:]
        ast.parse(new)
        if not self.dry:
            path.write_bytes(new)

    def spelled(self, text, call, name, need, package):
        """The record's name where ``call`` stands, its import placed once."""
        for node in text.tree.body:
            if isinstance(node, ast.ImportFrom) and (node.module or "").endswith("zone_physics"):
                if any(a.name == name and a.asname is None for a in node.names):
                    return name
        if package and text.path.name == "zone_physics.py":
            return name
        if package:
            last = [n for n in text.tree.body if isinstance(n, ast.ImportFrom) and n.level == 1]
            old = next((n for n in last if n.module == "zone_physics"), None)
            if old is not None:
                names = sorted({a.name for a in old.names} | {k[1] for k in need if k[0] == "pkg"} | {name})
                at = text.span(old)
                for k in [k for k in need if k[0] == "pkg"]:
                    del need[k]
                for n in names:
                    need["pkg", n] = (at[1], "")
                need["pkg", names[0]] = (at[1], "".join(f", {n}" for n in names if n not in {a.name for a in old.names}))
                return name
            place = max((n for n in last if (n.module or "") < "zone_physics"), key=lambda n: n.lineno, default=last[-1])
            need[name] = (text.span(place)[1], f"\nfrom .zone_physics import {name}")
            return name
        tops = [n for n in text.tree.body if isinstance(n, ast.ImportFrom) and re.match(r"(custom_components\.)?heatpump_optimizer(\.|$)", n.module or "")]
        scope = text.scope(call)
        ready = [n for n in tops if scope is not text.tree or n.lineno < call.lineno]
        if ready:
            root = re.match(r"(custom_components\.)?heatpump_optimizer", ready[0].module).group(0)
            end = text.starts[ready[0].end_lineno - 1] + len(text.raw[text.starts[ready[0].end_lineno - 1]:].split(b"\n", 1)[0])
            need[name] = (end, f"\nfrom {root}.zone_physics import {name}  # noqa: E402")
            return name
        first = text.statement(call)
        holder = scope if isinstance(scope, (ast.FunctionDef, ast.AsyncFunctionDef)) else None
        while holder is not None and text.scope(holder) is not text.tree and isinstance(text.scope(holder), (ast.FunctionDef, ast.AsyncFunctionDef)):
            holder = text.scope(holder)
        if holder is not None:
            body = holder.body[1:] if isinstance(holder.body[0], ast.Expr) and isinstance(holder.body[0].value, ast.Constant) and len(holder.body) > 1 else holder.body
            inner = [n for n in ast.walk(holder) if isinstance(n, ast.ImportFrom) and re.match(r"(custom_components\.)?heatpump_optimizer(\.|$)", n.module or "")
                     and text.scope(n) is holder]
            first = min(inner, key=lambda n: n.lineno) if inner else body[0]
        elif isinstance(scope, ast.Module):
            self.note(text, call, "no package import above it")
        at = text.span(first)[0]
        need[name, id(holder)] = (at, f"from heatpump_optimizer.zone_physics import {name}\n{' ' * first.col_offset}")
        return name


def definitions(root, dry):
    """Replace the functions that change themselves; the anchors that were not there."""
    sys.path.insert(0, str(HERE))
    import definitions as d
    bad, files = [], {}
    for name, rows in d.EDITS.items():
        path = root / name
        text = files.setdefault(path, path.read_text())
        for row in rows:
            if row[0] == "RE":
                text, n = re.subn(row[1], row[2], text, flags=re.S)
                if not n:
                    bad.append(f"ANCHOR {name}: 0 times: {' '.join(row[1].split())[:110]}")
                continue
            old, new = row
            if text.count(old) != 1:
                bad.append(f"ANCHOR {name}: {text.count(old)} times: {' '.join(old.split())[:110]}")
                continue
            text = text.replace(old, new)
        files[path] = text
    if not dry:
        for path, text in files.items():
            path.write_text(text)
    return bad


def sources(root):
    for base in WHERE:
        for path in sorted((root / base).rglob("*.py")):
            if path.is_file() and "mutation_ledger" not in path.parts:
                raw = path.read_bytes()
                if b"simulate_step" in raw or b"simulate_trajectory_with_dhw" in raw or any(k.encode() in raw for k in SIDE):
                    yield path


def steps_of(root, new):
    """Every call of the step or the walk, as {field: source} in the order of the files."""
    found = {}
    for path in sources(root):
        text = Text(path)
        rows = []
        for call in ast.walk(text.tree):
            if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Attribute):
                continue
            shape = call.func.attr
            if shape == "simulate_step":
                got = named(call, ("state", "step", "dt_hours") if new else STEP)
                if got is None:
                    continue
                if new and "step" in got:
                    step = got.pop("step")
                    if not isinstance(step, ast.Call):
                        rows.append((call.lineno, shape, {"step": ast.dump(step)}))
                        continue
                    inner = named(step, tuple(FIELD.values()))
                    if inner is None:
                        continue
                    got.update({next(o for o, n in FIELD.items() if n == k): v for k, v in inner.items()})
                got.pop("house", None)
            elif shape == "simulate_trajectory_with_dhw":
                got = named(call, (*WALK_ARGS, "walk") if new else WALK_ARGS)
                if got is None:
                    continue
                if new and "walk" in got:
                    inner = named(got.pop("walk"), tuple(WALK.values()))
                    got.update({next(o for o, n in WALK.items() if n == k): v for k, v in inner.items()})
            else:
                continue
            rows.append((call.lineno, shape, {k: ast.dump(v) for k, v in got.items()}))
        found[str(path.relative_to(root))] = rows
    return found


def compare(before, after):
    """Calls whose arguments are not the same, file by file, in order."""
    old, new = steps_of(before, False), steps_of(after, True)
    same = off = 0
    for name, rows in old.items():
        mine = new.get(name, [])
        if len(rows) != len(mine):
            print(f"COUNT {name}: {len(rows)} calls before, {len(mine)} after")
        for (at, shape, a), (to, shape2, b) in zip(sorted(rows, key=lambda r: r[0]), sorted(mine, key=lambda r: r[0])):
            if "step" in b:
                continue
            nested = any("simulate_step" in v for v in a.values()) or any("_step_" in v for v in a.values())
            if shape == shape2 and (a == b or (nested and a.keys() == b.keys())):
                same += 1
            else:
                off += 1
                print(f"DIFFERS {name}:{at} -> {to}: {sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))}")
    print(f"RESULT calls_same={same} calls_different={off}")
    return 1 if off else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tree", nargs="?", type=Path)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--calls-only", action="store_true", help="leave the definitions: how far do the rules reach on this head?")
    ap.add_argument("--compare", nargs=2, type=Path)
    a = ap.parse_args()
    if a.compare:
        return compare(*(p.resolve() for p in a.compare))
    root = a.tree.resolve()
    bad = [] if a.calls_only else definitions(root, a.dry)
    mover = Mover(root, a.dry)
    for path in list(sources(root)):
        mover.file(path)
    total = {}
    for (what, _), n in mover.counts.items():
        total[what] = total.get(what, 0) + n
    for row in (*bad, *mover.hand):
        print(row)
    print("RESULT", *(f"{k.replace(' ', '_')}={v}" for k, v in sorted(total.items())), f"by_hand={len(mover.hand)}", f"anchors_missing={len(bad)}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
