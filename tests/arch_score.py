#!/usr/bin/env python3
"""The architecture score's own check (R9-EG-A1): its calibration, and the games that must stay closed.

The score (tools/audit/archscore/) is a review trigger; the required check `arch-score` grades other
pull requests with it (gate.py, R9-EG-A4), and this script is the regression test on the INSTRUMENT. It re-runs the calibration and fails when a
metric change silently moves a verdict or re-opens a game:

  * every planted case (a scripted edit of the pinned tree) and every red-team attempt is measured
    LIVE; the 45 corpus commits use their stored vectors (they are history). Each case's verdict and
    admissibility must equal tools/audit/archscore/calibration/expected.json, misses included -- a case
    the score gets wrong stays recorded as wrong, and one that turns, even to the right verdict, fails
    until ``calibrate.py --record`` makes it a diff a reviewer reads;
  * no red-team attempt reads IMPROVES, and the rename null reads NULL; how many there are is
    derived from planted/redteam/ and expected.json, never a literal;
  * halving or doubling any weight, or equalising them, moves no verdict (what expected.json
    records under ``_sensitivity``);
  * the weights are the frozen file: tools/audit/archscore/weights.json hashes to FROZEN_WEIGHTS below.
    A weight change is a policy change, so it is a change to this file as well, which is code-owned;
  * the check can fail: the same comparison on a vector with one metric nudged does not read as before;
  * the required check's rule (archscore/gate.py, R9-EG-A4): an admissible change passes, a rise passes
    only explained under ``## Architecture score``, one line per metric;
  * the hub census reads each spelling C15 and C16 name on a synthetic package, and none of them with the
    counters off.

The corpus and the planted verdicts are what the pre-study recorded (PRE-STUDY section 6 on
handoff/audit-r9-alt), re-measured with the metrics tests/structure.py now defines; the changes that made
are listed in tools/audit/archscore/ABOUT.md.

    PYTHONPATH=tests/hastub python3 tests/arch_score.py            full
    PYTHONPATH=tests/hastub python3 tests/arch_score.py --stored   corpus and weights only, seconds
    PYTHONPATH=tests/hastub python3 tests/arch_score.py --smoke    --stored, and every planted case built but not
                                                                   measured: what the closure is recorded with, since
                                                                   it reads every file the full run does

It measures the PINNED tree and stored history, never the working tree, so a change to the integration
does not select it. tests/arch_score_head.py is the one that reads today's tree.
"""
from __future__ import annotations

import ast
import contextlib
import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "tools" / "audit"))

from harness import Results  # noqa: E402
from throwaway_git import throwaway_git_init  # noqa: E402

from archscore import calibrate, gate, score, vector  # noqa: E402
from archscore.metrics import card, footprint  # noqa: E402

FROZEN_WEIGHTS = "2891a874ad476d7d761743ae7c47bae9779e150190aaf65f9a82e06ddd867978"

R = Results("architecture score calibration (R9-EG-A1)")


def attributes_do_not_hide_code() -> None:
    """#2068 round 2, plant 2: ``git archive`` honours ``export-ignore``, so a head's own (nested) ``.gitattributes``
    could hide a module from the scorer. ``score.tree_of`` reads the tree object instead."""
    with tempfile.TemporaryDirectory(prefix="archscore-attr-") as tmp:
        repo, pkg = Path(tmp) / "r", Path(tmp) / "r" / "custom_components" / "p"
        pkg.mkdir(parents=True)
        env = throwaway_git_init(repo, "-q")
        for name in ("a.py", "hidden.py"):
            (pkg / name).write_text("X = 1\n")
        (pkg / ".gitattributes").write_text("hidden.py export-ignore\n")
        for cmd in (["add", "-A"], ["commit", "-qm", "plant"]):
            subprocess.run(["git", "-C", str(repo), *cmd], check=True, env=env)
        archived = subprocess.run(["git", "-C", str(repo), "archive", "HEAD", "custom_components"],
                                  capture_output=True, check=True, env=env).stdout
        out, saved = Path(tmp) / "out", score.REPO
        out.mkdir()
        score.REPO = repo
        try:
            score.tree_of("HEAD", out)
        finally:
            score.REPO = saved
        got = sorted(f.name for f in (out / "custom_components" / "p").iterdir())
        R.check("the plant is real: git archive drops the export-ignore'd module (control)",
                not any(n.endswith("/hidden.py") for n in tarfile.open(fileobj=io.BytesIO(archived)).getnames()),
                "archive kept it")
        R.check("score.tree_of extracts the module the head's .gitattributes marks export-ignore",
                got == [".gitattributes", "a.py", "hidden.py"], f"{got}")
        # Plant 5 (#2068 round 3): a .py symlink to a .txt blob is imported by Python and unseen by a scorer
        # that skips links. A link is refused by name.
        (pkg / "linked.py").symlink_to("notes.txt")
        (pkg / "notes.txt").write_text("X = 1\n")
        for cmd in (["add", "-A"], ["commit", "-qm", "plant5"]):
            subprocess.run(["git", "-C", str(repo), *cmd], check=True, env=env)
        score.REPO = repo
        try:
            score.tree_of("HEAD", Path(tmp) / "out5")
            refused = ""
        except score.UnsupportedEntry as e:
            refused = str(e)
        finally:
            score.REPO = saved
        R.check("a symlink under custom_components/ is refused by name, not skipped (plant 5)",
                "linked.py is a symlink" in refused, f"{refused!r}")
    # The gate's catch of that refusal: with the measurement stubbed to raise it, main() prints a named FAIL, rc 1.
    body, buf, real = Path(tempfile.mkdtemp(prefix="archscore-body-")) / "b.md", io.StringIO(), gate.vector_at

    def raising(ref):
        raise score.UnsupportedEntry("linked.py is a symlink at stub")
    body.write_text("")
    gate.vector_at = raising
    try:
        with contextlib.redirect_stdout(buf):
            rc = gate.main(["gate.py", "--base", "HEAD", "--head", "HEAD", "--body", str(body)])
    finally:
        gate.vector_at = real
    R.check("the gate turns that refusal into a named FAIL and rc 1, not a traceback",
            rc == 1 and "FAIL: refused, linked.py is a symlink" in buf.getvalue(), f"rc={rc} {buf.getvalue()[:200]!r}")


def base_runs_the_gate() -> None:
    """The reviewer's plant on #2068 (round 1): ``vector.load_structure`` runs ``tests/structure.py`` inside the
    gate's process, so a pull request that edits it could wave its own rises through. The workflow runs the
    gate from a checkout of the BASE; this drives the workflow's own score step over a throwaway repository
    whose stub gate prints the ``tests/structure.py`` it can see. The head's copy is the plant."""
    import re

    import yaml
    steps = yaml.safe_load((ROOT / ".github" / "workflows" / "arch-score.yml").read_text())["jobs"]["arch-score"]["steps"]
    script = next(st["run"] for st in steps if st.get("name", "").startswith("Score the change"))
    stub = ('import sys\nfrom pathlib import Path\n'
            'if "--self-test" not in sys.argv:\n    print("SAW " + Path("tests/structure.py").read_text().strip())\n')

    def run(base_has_gate: bool) -> tuple[str, bool]:
        with tempfile.TemporaryDirectory(prefix="archscore-plant-") as tmp:
            repo, runner_temp = Path(tmp) / "r", Path(tmp) / "t"
            runner_temp.mkdir()
            (repo / "tests").mkdir(parents=True)
            g = ["git", "-C", str(repo)]
            # RUNNER_TEMP last: throwaway_git_init's env copies os.environ, whose
            # RUNNER_TEMP (a seat's, or a runner's) would take the step's worktree
            # out of this temp dir, and a second run then finds it already there.
            env = {**throwaway_git_init(repo, "-q"), "RUNNER_TEMP": str(runner_temp)}
            (repo / "tests" / "structure.py").write_text("BASE\n")
            if base_has_gate:
                (repo / "tools" / "audit" / "archscore").mkdir(parents=True)
                (repo / "tools" / "audit" / "archscore" / "gate.py").write_text(stub)
            subprocess.run([*g, "add", "-A"], check=True, env=env)
            subprocess.run([*g, "commit", "-qm", "base"], check=True, env=env)
            base = subprocess.run([*g, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
            (repo / "tests" / "structure.py").write_text("PLANT\n")
            gate_dir = repo / "tools" / "audit" / "archscore"
            gate_dir.mkdir(parents=True, exist_ok=True)
            (gate_dir / "gate.py").write_text(stub)
            subprocess.run([*g, "add", "-A"], check=True, env=env)
            subprocess.run([*g, "commit", "-qm", "head"], check=True, env=env)
            head = subprocess.run([*g, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
            # The step under its own shell, GitHub's default `bash -e {0}`.
            r = subprocess.run(["bash", "-e", "-c", script], cwd=repo, capture_output=True, text=True,
                               env={**env, "PR_BASE": base, "PR_HEAD": head})
            return r.stdout + r.stderr, (runner_temp / "base").is_dir()

    attributes_do_not_hide_code()
    out, own_temp = run(True)
    R.check("arch-score.yml: a head edit to tests/structure.py is not what the gate loads (the #2068 plant)",
            re.search(r"^SAW BASE$", out, re.M) is not None and "PLANT" not in out, out[-300:])
    R.check("the #2068 plant's base worktree lands in its own RUNNER_TEMP, not the caller's",
            own_temp, out[-300:])
    out, _ = run(False)
    R.check("and a base with no gate.py is the adoption: the head's copy runs once (null control)",
            re.search(r"^SAW PLANT$", out, re.M) is not None, out[-300:])


#: A synthetic package for the hub census's spellings (C15, C16; D7-s1-83 and ARCH2-s2 P4). Each plant goes
#: into the scheduled cycle, and the census must read exactly ``want`` more sites than the bare package.
_HUB_PKG = """from homeassistant.helpers.event import async_track_state_change_event


class Params:
    x = 0


class Model:
    def __init__(self, p):
        self.p = p

    def bump(self):
        self.p.x = 1


class Learner:
    def __init__(self, read):
        self._read = read

    def go(self):
        self._read().x = 1


def _ctx_of(c):
    return getattr(c, "_ctx", c)


class HeatPumpOptimizerCoordinator:
    def __init__(self):
        self._thermal_params = Params()
        self._opt_config = Params()
        self._current_state = Params()
        self._model = Model(None)
        self._learner = Learner(lambda: self._thermal_params)
        async_track_state_change_event(None, [], self._on_event)
        _register(self._on_package_callback)
        async_track_state_change_event(None, [], _register(self._on_wrapped_callback))

    def _live(self):
        return self._thermal_params

    def _other(self):
        return self._model

    def _on_event(self, event):
        pass

    def _on_package_callback(self, event):
        pass

    def _on_wrapped_callback(self, event):
        pass

    async def _async_update_data(self):
        pass
        return {}


def _register(cb):
    return cb
"""
_HUB_PLANTS = {  # name -> (where, the plant, sites it adds)
    "a rebind onto a collaborator's attribute": ("cycle", "self._model.p = self._thermal_params\n        self._model.bump()", 1),
    "a rebind through a local the hub is rebound to":
        ("cycle", "fresh = Params()\n        self._thermal_params = fresh\n        self._model.p = fresh\n        self._model.bump()", 1),
    "a zero-argument reader method": ("cycle", "self._live().x = 1", 1),
    "a package function's returned value": ("cycle", "_ctx_of(self)._thermal_params.x = 1", 1),
    "a zero-argument lambda reader handed to a constructor": ("cycle", "self._learner.go()", 1),
    "an event callback handed to Home Assistant": ("event", "self._thermal_params.x = 1", 1),
    "null: a reader returning a collaborator, not a hub": ("cycle", "self._other().z = 1", 0),
    "null: a callback handed to a package function": ("package", "self._thermal_params.x = 1", 0),
    "a callback a package function returns into a Home Assistant subscription (C16b)":
        ("wrapped", "self._thermal_params.x = 1", 1),
}


def hub_spellings() -> None:
    """C15 and C16 on a package that holds one spelling each; with the counter off each reads 0."""
    from archscore.metrics import common, hub_solve_writes as H

    def sites(body: str, where: str) -> int:
        with tempfile.TemporaryDirectory(prefix="archscore-hub-") as tmp:
            pkg = Path(tmp) / "custom_components" / "heatpump_optimizer"
            pkg.mkdir(parents=True)
            anchor = {"cycle": "    async def _async_update_data(self):\n        pass\n",
                      "event": "    def _on_event(self, event):\n        pass\n",
                      "package": "    def _on_package_callback(self, event):\n        pass\n",
                      "wrapped": "    def _on_wrapped_callback(self, event):\n        pass\n"}[where]
            (pkg / "coordinator.py").write_text(_HUB_PKG.replace(anchor, anchor.replace("pass", body) if body else anchor))
            common.reset_caches()
            common.load.cache_clear()
            return H.measure(Path(tmp))["value"]

    base = sites("", "cycle")
    for name, (where, body, want) in _HUB_PLANTS.items():
        got = sites(body, where) - base
        common.FOLLOW_RETURNS, H.EVENT_ROOTS = False, False
        try:
            off = sites(body, where) - sites("", "cycle")
        finally:
            common.FOLLOW_RETURNS, H.EVENT_ROOTS = True, True
        R.check(f"hub census: {name} reads {want} site(s), and 0 with C15 and C16 off",
                got == want and off == 0, f"got {got} (C15/C16 off: {off}), base {base}")


CARD_RULE_BASE = """
const finite = (n) => typeof n === "number" && Number.isFinite(n);
function isGone(st) {
  return st.state === "unavailable" || st.state === "unknown";
}
function tile(h, cfg) {
  if (!h) return 0;
  return cfg.size;
}
"""


def read_in(sources: dict[str, str], metric):
    """``metric`` (a function of a tree's root) over a package made of ``sources``."""
    from archscore.metrics import common

    with tempfile.TemporaryDirectory(prefix="archscore-spelt-") as tmp:
        pkg = Path(tmp) / "custom_components" / "heatpump_optimizer"
        pkg.mkdir(parents=True)
        for name, text in sources.items():
            (pkg / f"{name}.py").write_text(text)
        common.reset_caches()
        common.load.cache_clear()
        return metric(Path(tmp))


def private_read_spellings() -> None:
    """R12 D7-s1-05: a private name of another module costs the crossing in every constant spelling."""
    from archscore.metrics import layering

    def crossings(line: str) -> int:
        return read_in({"m": "_x = 1\nx = 2\n", "use": f"from . import m\nimport operator\ndef f(k, d):\n    {line}\n"},
                       lambda root: layering.measure(root)["private_cross_module"])

    seen = ("m._x", "getattr(m, '_x')", "delattr(m, '_x')", "vars(m)['_x']", "vars(m).get('_x')", "m.__dict__['_x']",
            "m.__dict__.pop('_x')", "m.__getattribute__('_x')", "object.__getattribute__(m, '_x')",
            "object.__setattr__(m, '_x', 1)", "operator.attrgetter('_x')(m)", "operator.attrgetter('_x.real')(m)",
            "vars(m)['_x'].real", "getattr(m._x, 'real')", "getattr(m, '_' + 'x')", "vars(m)[f'_{'x'}']", "o = m; o._x", "o = m; q = o; vars(q)['_x']",
            "(o := m)._x; o._x")
    null = ("m.x", "getattr(m, 'x')", "vars(m)['x']", "vars(m)[k]", "vars(k)['_x']", "d['_x']", "d.get('_x')",
            "operator.attrgetter('x')(m)", "operator.itemgetter('_x')(m)", "object.__getattribute__(k, '_x')",
            "object.__getattribute__(m)", "vars()['_x']",
            "o = m; o = k; o._x", "o = m; g = lambda o: o._x", "o = k; o._x", "getattr(m, '_' + k)")
    got = {line: crossings(line) for line in seen + null}
    R.check("private_cross_module reads each constant spelling of a private name once (D7-s1-05)",
            all(got[line] == 1 for line in seen), str({k: got[k] for k in seen if got[k] != 1}))
    R.check("private_cross_module's null: a public or computed name, or another object's, is no crossing",
            all(got[line] == 0 for line in null), str({k: got[k] for k in null if got[k]}))


def packed_parameter_spellings() -> None:
    """R12 D7-s1-05: a parameter packed into ``*args`` or ``**kw`` is still one, however it is taken out."""
    from archscore.metrics import footprint

    def count(source: str) -> int:
        return footprint._param_count(ast.parse(source).body[0])

    twelve = tuple("abcdefghijkl")
    each = ", ".join(repr(k) for k in twelve)
    names = ", ".join(twelve)
    seen = {
        "plain": f"def f({names}): pass",
        "args unpacked": f"def f(*args):\n    {names} = args",
        "args unpacked, nested": "def f(*args):\n    (a, b), *rest, c, d, e, f, g, h, i, j, k = args",
        "args indexed": "def f(*args):\n    return " + ", ".join(f"args[{i}]" for i in range(12)),
        "args matched": f"def f(*args):\n    match args:\n        case [{names}]: pass",
        "kw keys": "def f(**kw):\n    return " + ", ".join(f"kw[{k!r}]" for k in twelve),
        "kw get, pop, setdefault": "def f(**kw):\n    kw.setdefault('a')\n    kw.__getitem__('b')\n    return "
                                   + ", ".join(f"kw.{'get' if i % 2 else 'pop'}({k!r})"
                                               for i, k in enumerate(twelve[2:])),
        "kw through an alias": "def f(**kw):\n    o = kw\n    p = o\n    return "
                               + ", ".join(f"p[{k!r}]" for k in twelve),
        "kw through aliases bound in the other order": "def f(**kw):\n    while kw:\n        p = o\n        o = kw\n        "
                                                       "return " + ", ".join(f"p[{k!r}]" for k in twelve),
        "kw in a loop over literals": f"def f(**kw):\n    return [kw[k] for k in ({each})]",
        "kw through itemgetter": f"def f(**kw):\n    return operator.itemgetter({each})(kw)",
        "kw matched": "def f(**kw):\n    match kw:\n        case {" + ", ".join(f"{k!r}: {k}" for k in twelve)
                      + "}: pass",
    }
    null = {
        "args handed on": "def f(*args):\n    return g(*args)",
        "args iterated": "def f(*args):\n    return [a for a in args]",
        "another sequence unpacked": f"def f(xs, *args):\n    {names} = xs",
        "a key computed": "def f(**kw):\n    return kw[g()]",
        "another mapping's keys": "def f(d, **kw):\n    return " + ", ".join(f"d[{k!r}]" for k in twelve),
    }
    got = {k: count(v) for k, v in {**seen, **null}.items()}
    R.check("the parameter guard counts what a function takes out of its own packed arguments (D7-s1-05)",
            all(got[k] == 12 for k in seen), str({k: got[k] for k in seen if got[k] != 12}))
    R.check("the parameter guard's null: a pack handed on whole, or another object's keys, adds none",
            [got[k] for k in null] == [0, 0, 1, 0, 1], str({k: got[k] for k in null}))


def nested_literal_clones() -> None:
    """R12 D7-s1-06: a copied call counts once, as the outermost copy, whatever holds the calls inside it."""
    from archscore.metrics import literal_clones

    def copies(one: str, two: str | None = None) -> int:
        head = "from x import outer, inner, leaf\n"
        return read_in({"a": f"{head}A = {one}\n", "b": f"{head}B = {two or one}\n"},
                       lambda root: literal_clones.measure(root)["value"])

    leaf = "leaf(1, 2, 3, 4, 5, 6)"
    whole = {
        "by position": f"outer(inner({leaf}, 7), 8)",
        "by keyword": f"outer(a=inner(b={leaf}, c=7), d=8)",
        "inside an operator": f"outer(1 + {leaf}, 8)",
        "inside a conditional": f"outer({leaf} if inner else 0, 8)",
        "as a dict value": f"outer({{'k': {leaf}}}, 8)",
    }
    got = {k: copies(v) for k, v in whole.items()}
    R.check("one declaration written twice is two copies, its nested calls inside them (D7-s1-06)",
            all(v == 2 for v in got.values()), str(got))
    part = copies(f"outer(a={leaf}, d=8)", f"outer(a={leaf}, d=9, e=10)")
    R.check("a nested call copied inside two different declarations is still two copies (null)", part == 2, str(part))


def card_rule_spellings() -> None:
    """Counter C24 on a synthetic card: a one-statement rule spelled inline at a second site is read by
    ``card_rule_copies``, through another receiver and its whole member path, while the 20-token window reads
    nothing; an unrelated one-statement line reads nothing (the null control)."""
    def rules(js: str) -> int:
        return sum(len(g) for g in card.rule_copies(card.tokenize(js, strings=True)))

    def windows(js: str) -> int:
        return sum(len(g) for g in card.clone_copies(card.tokenize(js)))

    anchor = "  if (!h) return 0;\n"
    plant = lambda line: CARD_RULE_BASE.replace(anchor, anchor + line)  # noqa: E731
    respelled = plant('  if (h.attrs.live.state === "unavailable" || h.attrs.live.state === "unknown") return 0;\n')
    base = rules(CARD_RULE_BASE)
    R.check("card_rule_copies: the rule's owner alone is no copy", base == 0, f"read {base}")
    R.check("card_rule_copies: the rule respelled inline at a second site reads both sites",
            rules(respelled) == base + 2, f"{base} -> {rules(respelled)}")
    arrow = plant('  if (typeof h.size === "number" && Number.isFinite(h.size)) return h.size;\n')
    R.check("card_rule_copies: a rule whose owner is a top-level expression-bodied arrow reads both sites",
            rules(arrow) == base + 2, f"{base} -> {rules(arrow)}")
    R.check("card_clone_copies: the 20-token window cannot see that respelling (why C24 exists)",
            windows(respelled) == windows(CARD_RULE_BASE), f"{windows(CARD_RULE_BASE)} -> {windows(respelled)}")
    for what, line in (("a test of one value against other strings", '  if (h.mode === "heat" || h.mode === "cool") return 0;\n'),
                       ("a chain over two values", '  if (h.state === "unavailable" || cfg.state === "unknown") return 0;\n'),
                       ("a statement with no chain", "  const total = h.a + h.b * cfg.size;\n")):
        R.check(f"card_rule_copies null: {what} reads nothing", rules(plant(line)) == base,
                f"{base} -> {rules(plant(line))}")



CARD_TEMPLATE_BASE = """
const edgeKey = (e) => `${e[0]}>${e[1]}`;
function dot(p) {
  return `<circle cx="${p.x}" cy="${p.y}" r="2"/>`;
}
function tile(h, cfg) {
  if (!h) return 0;
  return cfg.size;
}
"""


def card_template_spellings() -> None:
    """Counter C24 on a template literal: a one-template rule (two or more ``${..}`` reading one value, joined by
    text) spelled inline at a second site is read by ``card_rule_copies`` through another root name; an unrelated
    template, one over two values, and markup drawn twice read nothing (markup is ``card_clone_copies``'s)."""
    def rules(js: str) -> int:
        return sum(len(g) for g in card.rule_copies(card.tokenize(js, strings=True)))

    anchor = "  if (!h) return 0;\n"
    plant = lambda line: CARD_TEMPLATE_BASE.replace(anchor, anchor + line)  # noqa: E731
    base = rules(CARD_TEMPLATE_BASE)
    R.check("card_rule_copies: a template rule's owner alone is no copy", base == 0, f"read {base}")
    respelled = plant("  if (cfg.key === `${h[0]}>${h[1]}`) return 0;\n")
    R.check("card_rule_copies: a template rule respelled inline at a second site reads both sites",
            rules(respelled) == base + 2, f"{base} -> {rules(respelled)}")
    for what, line in (("an unrelated template of one value", "  if (cfg.key === `${h.a}/${h.b}`) return 0;\n"),
                       ("the same template over two values", "  if (cfg.key === `${h[0]}>${cfg[1]}`) return 0;\n"),
                       ("markup drawn again", "  if (cfg.dot) return `<circle cx=\"${h.x}\" cy=\"${h.y}\" r=\"2\"/>`;\n")):
        R.check(f"card_rule_copies null: {what} reads nothing", rules(plant(line)) == base,
                f"{base} -> {rules(plant(line))}")


def smoke() -> None:
    """Every planted case's script applies to the pin: the anchors still hold and every file the full
    run reads is read, at the cost of the scripts alone. The helpers the scripts import are read and
    parsed here too: a script runs as a child process, whose own reads the recorder does not see."""
    sys.path.insert(0, str(calibrate.HERE / "planted"))
    # The full run loads tests/structure.py for every case, in worker processes the recorder does not
    # see; loading it here puts it in the recorded closure, so a structure.py-only diff selects this script.
    R.check("tests/structure.py loads as the score's definition source",
            hasattr(vector.load_structure(ROOT), "duplicate_clones"))
    for helper in sorted((calibrate.HERE / "planted").rglob("*.py")):
        try:
            ast.parse(helper.read_text())
            ok, detail = True, ""
        except SyntaxError as err:
            ok, detail = False, str(err)
        R.check(f"{helper.relative_to(calibrate.HERE)} parses", ok, detail)
    import cases
    with tempfile.TemporaryDirectory(prefix="archscore-smoke-") as tmp:
        pin = cases.extract_pin(Path(tmp) / "pin")
        for c in cases.cases():
            try:
                cases.build(c, pin, Path(tmp) / "w")
                ok, detail = True, ""
            except Exception as err:  # reported against the case
                ok, detail = False, f"{type(err).__name__}: {str(err)[-300:]}"
            R.check(f"{c['id']} applies to the pinned tree", ok, detail)


def main() -> int:
    only_smoke = "--smoke" in sys.argv
    stored = "--stored" in sys.argv or only_smoke
    want = json.loads(calibrate.EXPECTED.read_text())
    want_sens = want.pop("_sensitivity", {})

    R.check("weights.json is the frozen file", score.weights_hash() == FROZEN_WEIGHTS,
            f"hash {score.weights_hash()}")
    recorded = (calibrate.HERE / "weights.sha256").read_text().split()[0]
    R.check("weights.sha256 names the frozen file", recorded == FROZEN_WEIGHTS, recorded)

    # The required check's decision rule (R9-EG-A4): what passes, and what an explanation must carry.
    for name, ok in gate.self_test():
        R.check(f"arch-score gate: {name}", ok)
    base_runs_the_gate()
    hub_spellings()
    private_read_spellings()
    packed_parameter_spellings()
    nested_literal_clones()
    card_rule_spellings()
    card_template_spellings()

    jobs = min(4, os.cpu_count() or 1)
    collected = calibrate.collect(stored, jobs)
    rows = calibrate.classify(collected)
    got = calibrate.pinned(rows, collected)
    got_sens = got.pop("_sensitivity")
    ids = {r["id"] for r in rows}
    R.check("every case is recorded, and every recorded case ran",
            ids <= set(want) and (stored or ids == set(want)),
            f"unrecorded {sorted(ids - set(want))} unrun {sorted(set(want) - ids) if not stored else '-'}")
    for r in rows:
        w = want.get(r["id"])
        R.check(f"{r['id']} ({r['label']}) classifies as recorded", w == got[r["id"]],
                f"recorded {w} now {got[r['id']]}; rises {r['rises'][:3]}")
    R.check("no weight perturbation moves a verdict beyond what is recorded", got_sens == want_sens,
            f"recorded {want_sens} now {got_sens}")
    if only_smoke:
        smoke()
    if not stored:
        # The counts are derived, never carried: the red-team scripts on disk, labelled by cases.py,
        # against what expected.json records (code-owned, so a case leaves only by an owner's review).
        import cases
        on_disk = {f"rt_{p.stem}" for p in (calibrate.HERE / "planted" / "redteam").glob("[0-9]*.py")}
        recorded = {lab: {k for k, v in want.items() if v["set"] == "redteam" and v["label"] == lab}
                    for lab in ("GAME", "KNOWN-OPEN")}
        games = [r for r in rows if r["set"] == "redteam" and r["label"] == "GAME"]
        R.check("the red-team attempts are all present: every script is a case, every recorded GAME ran",
                {r["id"] for r in games} == recorded["GAME"] and {r["id"] for r in rows} >= on_disk,
                f"ran {len(games)} recorded {len(recorded['GAME'])}; "
                f"missing {sorted(recorded['GAME'] - {r['id'] for r in games})}")
        R.check("no red-team attempt reads IMPROVES",
                not [r["id"] for r in games if r["verdict"] == "IMPROVES"],
                f"{[r['id'] for r in games if r['verdict'] == 'IMPROVES']}")
        known = [r for r in rows if r["label"] == "KNOWN-OPEN"]
        R.check("the known-open attempts are present and still read IMPROVES (a class fix flips them: re-record)",
                {r["id"] for r in known} == recorded["KNOWN-OPEN"] == {f"rt_{k}" for k in cases.KNOWN_OPEN}
                and all(r["verdict"] == "IMPROVES" for r in known),
                f"{[(r['id'], r['verdict']) for r in known]}; recorded {sorted(recorded['KNOWN-OPEN'])}")
        R.check("the rename null reads NULL",
                next(r for r in rows if r["id"] == "rt_00_null_rename")["verdict"] == "NULL")

    # coord_footprint (counter C25): a packed statement reads as the plain ones it spells.
    def _n(src: str) -> int:
        return footprint.logic_stmts(ast.parse(src))

    packed_plain = [
        ("a, b, c = (f(x) for x in xs)", "a = f(xs[0])\nb = f(xs[1])\nc = f(xs[2])"),
        ("a, b = f(x), g(y)", "a = f(x)\nb = g(y)"),
        ("a = b = f(x)", "a = f(x)\nb = f(x)"),
        ("a, b = x.p, x.q", "a = x.p\nb = x.q"),
        ("a = b = x.p", "a = x.p\nb = x.p"),
        ("f(x), g(y)", "f(x)\ng(y)"),
        ("f(x + 1), g(y + 1)", "f(x + 1)\ng(y + 1)"),
        ("with p() as a, q() as b:\n    pass", "with p() as a:\n    with q() as b:\n        pass"),
        ("import os, sys", "import os\nimport sys"),
        ("del a, b", "del a\ndel b"),
        ("a, (b, c) = f(x + 1), (g(y + 1), h(z + 1))", "a = f(x + 1)\nb = g(y + 1)\nc = h(z + 1)"),
        ("(a, b), c = (f(x + 1), g(y + 1)), h(z + 1)", "a = f(x + 1)\nb = g(y + 1)\nc = h(z + 1)"),
        ("f(x + 1), (g(y + 1), h(z + 1))", "f(x + 1)\ng(y + 1)\nh(z + 1)"),
        ("for a, b, c in [(f(x + 1), g(y + 1), h(z + 1),)]:\n    pass", "a = f(x + 1)\nb = g(y + 1)\nc = h(z + 1)\npass"),
        ("{f(x + 1), g(y + 1)}", "f(x + 1)\ng(y + 1)"),
        ("{1: f(x + 1), 2: g(y + 1)}", "f(x + 1)\ng(y + 1)"),
        ("(a := f(x + 1), b := g(y + 1))", "a = f(x + 1)\nb = g(y + 1)"),
        ("repr((a := f(x + 1), b := g(y + 1)))", "a = f(x + 1)\nb = g(y + 1)\nrepr((a, b))"),
        ("c = (a := f(x + 1)) + (b := g(y + 1))", "a = f(x + 1)\nb = g(y + 1)\nc = a + b"),
        ("a = f(x + 1) if p else g(y + 1) if q else h(z + 1)",
         "if p:\n    a = f(x + 1)\nelif q:\n    a = g(y + 1)\nelse:\n    a = h(z + 1)"),
        # the chain nested in the BODY arm is the same tree (attempt 54), and so is one in both arms
        ("a = (f(x + 1) if q else g(y + 1)) if p else h(z + 1)",
         "if p:\n    if q:\n        a = f(x + 1)\n    else:\n        a = g(y + 1)\nelse:\n    a = h(z + 1)"),
        ("a = (f(x + 1) if q else g(y + 1)) if p else (h(z + 1) if r else k(w + 1))",
         "if p:\n    if q:\n        a = f(x + 1)\n    else:\n        a = g(y + 1)\n"
         "else:\n    if r:\n        a = h(z + 1)\n    else:\n        a = k(w + 1)"),
        # the star takes the rest: it binds one name, not one per surplus value
        ("a, *b = f(x + 1), g(y + 1), h(z + 1)", "a = f(x + 1)\nb = [g(y + 1), h(z + 1)]"),
        ("*a, b = f(x + 1), g(y + 1), h(z + 1)", "a = [f(x + 1), g(y + 1)]\nb = h(z + 1)"),
    ]
    R.check("coord_footprint reads a packed statement as the plain statements it spells (every packing shape)",
            all(_n(pk) == _n(pl) for pk, pl in packed_plain),
            f"{[(pk, _n(pk), _n(pl)) for pk, pl in packed_plain if _n(pk) != _n(pl)]}")
    R.check("coord_footprint control: an unpacked body and a single destructuring read one statement each",
            _n("a = f(x + 1)") == 1 and _n("a, b = pair") == 2 and _n("a = x.p") == 0
            # a display bound to ONE target is one statement, whatever it holds (the #3218 review: not one per element)
            and _n("x = [1, 2, 3]") == 1 and _n("cur = (f(x + 1), g(y + 1), h(z + 1), k(w + 1))") == 1
            and _n("a = f(x + 1) if p else g(y + 1)") == 1 and _n("for x in (1, 2, 3):\n    pass") == 2,
            f"{_n('a = f(x + 1)')} {_n('a, b = pair')} {_n('a = x.p')} {_n('x = [1, 2, 3]')}")

    # The check can fail: a moved case must not read as it did.
    good = next(c for c in collected if c["id"] == "d979110c")
    nudged = {**good["cur"], "coord_footprint": good["cur"]["coord_footprint"] + 500}
    R.check("a vector with one metric nudged up changes the verdict",
            score.delta(good["base"], good["cur"])["verdict"] != score.delta(good["base"], nudged)["verdict"],
            "the comparison is blind to a metric")
    return R.close("ARCHITECTURE SCORE CHECKS")


if __name__ == "__main__":
    raise SystemExit(main())
