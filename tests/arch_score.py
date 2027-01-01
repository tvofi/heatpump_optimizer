#!/usr/bin/env python3
"""The architecture score's own check (R9-EG-A1): its calibration, and the games that must stay closed.

The score (tools/audit/archscore/) is a review trigger; the required check `arch-score` grades other
pull requests with it (gate.py, R9-EG-A4), and this script is the regression test on the INSTRUMENT. It re-runs the calibration and fails when a
metric change silently moves a verdict or re-opens a game:

  * every planted case (a scripted edit of the pinned tree) and every red-team attempt is measured
    LIVE; the 45 corpus commits use their stored vectors (they are history). Each case's verdict and
    admissibility must equal tools/audit/archscore/calibration/expected.json, misses included. A case
    the score gets wrong stays recorded as wrong, and one that turns fails until
    ``calibrate.py --record`` makes it a diff a reviewer reads;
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
import itertools
import json
import multiprocessing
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


def card_rule_spellings() -> None:
    """Counter C24 on a synthetic card. A one-statement rule spelled inline at a
    second site is read by ``card_rule_copies``, through another receiver and its
    whole member path, while the 20-token window reads nothing. An unrelated
    one-statement line reads nothing (the null control)."""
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
    """Counter C24 on a template literal. A one-template rule (two or more
    ``${..}`` reading one value, joined by text) spelled inline at a second
    site is read by ``card_rule_copies`` through another root name. An
    unrelated template, one over two values, and markup drawn twice read nothing
    (markup is ``card_clone_copies``'s)."""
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


def unread_private_global_spellings() -> None:
    """#4675 (D7-k1-10): C7 catches self-loading and class-body private registries."""
    from archscore import counters

    def count(src: str) -> int:
        return counters.unread_private_globals({"m": ast.parse(src)})

    cases = [
        ("seen: module tuple never loaded", "_KEEP = (lambda o: o._x,)\n", 1),
        ("hole: module list self-loading via .append", "_KEEP: list = []\n_KEEP.append(lambda o: o._x)\n", 1),
        ("hole: module list via unbound list.append", "_KEEP: list = []\nlist.append(_KEEP, lambda o: o._x)\n", 1),
        ("hole: module dict self-loading via subscript store", "_KEEP: dict = {}\n_KEEP['k'] = lambda o: o._x\n", 1),
        ("hole: class-body staticmethod registry", "class C:\n    _keep = staticmethod(lambda o: o._x)\n", 1),
        ("hole: class-body self-loading list registry",
         "class C:\n    _keep: list = []\n    _keep.append(lambda o: o._x)\n", 1),
        ("null: module list read by a call", "_KEEP = []\n_KEEP.append(1)\nf(_KEEP)\n", 0),
        ("null: module list read via returning pop()", "_KEEP = [1]\nx = _KEEP.pop()\n", 0),
        ("null: class attribute read via self", "class C:\n    _x = 1\n    def f(self):\n        return self._x\n", 0),
        ("null: HA entity class attr _attr_device_class", "class C:\n    _attr_device_class = 'temp'\n", 0),
        ("hole: non-HA _attr_keep_alive in class body",
         "class C:\n    _attr_keep_alive = staticmethod(lambda o: o._x)\n", 1),
        ("hole: _attr_device_class at module scope", "_attr_device_class = (lambda o: o._x,)\n", 1),
        ("null: class-body typed scalar default written on self",
         "class C:\n    _step: float = 0.0\n    def f(self):\n        self._step = 1.0\n", 0),
        ("null: class-body typed negative scalar default written on self",
         "class C:\n    _step: float = -1.0\n    def f(self):\n        self._step = 1.0\n", 0),
        ("null: class-body typed class default written on arg",
         "class Step:\n    pass\nclass C:\n    _step: Step = Step()\ndef f(m):\n    m._step = Step()\n", 0),
        ("null: class-body typed class default with constant args/kwargs",
         "class Step:\n    pass\nclass C:\n    _step: Step = Step(0, k=-1)\ndef f(m):\n    m._step = Step()\n", 0),
        ("hole: class-body typed class default with lambda arg",
         "class Step:\n    pass\nclass C:\n    _step: Step = Step(lambda o: o._x)\ndef f(m):\n    m._step = Step()\n", 1),
        ("hole: class-body typed class default with lambda kwarg",
         "class Step:\n    pass\nclass C:\n    _step: Step = Step(k=lambda o: o._x)\ndef f(m):\n    m._step = Step()\n", 1),
        ("hole: class-body typed scalar never written as instance attr",
         "class C:\n    _DEAD: float = 0.0\n", 1),
        ("hole: class-body typed keepalive tuple even when self._keep written",
         "class C:\n    _keep: tuple = (lambda o: o._x,)\n    def f(self):\n        self._keep = ()\n", 1),
        ("hole: class-body typed staticmethod even when self._keep written",
         "class C:\n    _keep: object = staticmethod(lambda o: o._x)\n    def f(self):\n        self._keep = None\n", 1),
        ("hole: class-body typed self-loading list even when self._keep written",
         "class C:\n    _keep: list = []\n    _keep.append(lambda o: o._x)\n    def f(self):\n        self._keep = []\n", 1),
        ("hole: class-body untyped Assign even when self._keep written",
         "class C:\n    _keep = 0.0\n    def f(self):\n        self._keep = 1.0\n", 1),
        ("hole: class-body typed call to function even when self._keep written",
         "def _helper():\n    return 1\nclass C:\n    _keep: int = _helper()\n    def f(self):\n        self._keep = 0\n", 1),
        ("null: class-body typed bare annotation written on self",
         "class C:\n    _step: float\n    def f(self):\n        self._step = 1.0\n", 0),
        ("hole: class-body typed bare annotation never written",
         "class C:\n    _DEAD: float\n", 1),
        ("hole: module-level AnnAssign even if attr written in fn",
         "_KEEP: float = 0.0\ndef f(m):\n    m._KEEP = 1.0\n", 1),
    ]
    for label, src, want in cases:
        got = count(src)
        R.check(f"unread_private_globals {label} == {want}", got == want, f"got {got}")


_HUB_R12_PKG = """import contextlib
import functools
from homeassistant.helpers.event import async_track_state_change_event


class Params:
    x = 0
    y = []
    z: list
    w: float

    def fill(self):
        self.v = []


class _Bumper:
    def apply(self, cfg):
        cfg.x = 1


class _Holder:
    def __init__(self, cfg):
        self.cfg = cfg

    def apply(self):
        self.cfg.x = 1


def _bump(cfg):
    cfg.x = 1


class HeatPumpOptimizerCoordinator:
    def __init__(self, hass):
        self.hass = hass
        self._opt_config = Params()
        self._thermal_params = Params()
        self._current_state = Params()
        {INIT}

    def _on_ev(self, event):
        {EVENT}

    def _ret_cfg(self):
        return self._opt_config

    @contextlib.contextmanager
    def _cm_cfg(self):
        yield self._opt_config

    @contextlib.asynccontextmanager
    def _acm_cfg(self):
        yield self._opt_config

    def _sub_gen(self):
        yield self._opt_config

    @contextlib.contextmanager
    def _cm_from(self):
        yield from self._sub_gen()

    async def _async_update_data(self):
        {CYCLE}
        return {}
"""


def hub_r12_spellings() -> None:
    """#4678 (D7-k1-13..16): indirect calls, local collaborators/containers, generators, wrapped event roots."""
    from archscore.metrics import common, hub_solve_writes as H

    def sites(cycle: str = "pass", event: str = "pass", init: str = "pass") -> int:
        with tempfile.TemporaryDirectory(prefix="archscore-hub-r12-") as tmp:
            pkg = Path(tmp) / "custom_components" / "heatpump_optimizer"
            pkg.mkdir(parents=True)
            src = _HUB_R12_PKG.replace("{CYCLE}", cycle).replace("{EVENT}", event).replace("{INIT}", init)
            (pkg / "coordinator.py").write_text(src)
            common.reset_caches()
            common.load.cache_clear()
            return H.measure(Path(tmp))["value"]

    cases = [
        ("seen: direct helper call", dict(cycle="_bump(self._opt_config)"), 1),
        ("D7-k1-13: async_add_executor_job",
         dict(cycle="await self.hass.async_add_executor_job(_bump, self._opt_config)"), 1),
        ("D7-k1-13: run_in_executor",
         dict(cycle="await self.hass.loop.run_in_executor(None, _bump, self._opt_config)"), 1),
        ("D7-k1-13: functools.partial call",
         dict(cycle="functools.partial(_bump, self._opt_config)()"), 1),
        ("D7-k1-13: nested def",
         dict(cycle="def _inner(cfg):\n            cfg.x = 1\n        _inner(self._opt_config)"), 1),
        ("D7-k1-14: constructed in place",
         dict(cycle="_Bumper().apply(self._opt_config)"), 1),
        ("D7-k1-14: local holder inline",
         dict(cycle="_Holder(self._opt_config).apply()"), 1),
        ("D7-k1-14: local holder variable",
         dict(cycle="h = _Holder(self._opt_config)\n        h.apply()"), 1),
        ("D7-k1-14: element of a list loop",
         dict(cycle="hubs = [self._opt_config]\n        for cfg in hubs:\n            cfg.x = 1"), 1),
        ("D7-k1-14: dict value subscript",
         dict(cycle='d = {"c": self._opt_config}\n        d["c"].x = 1'), 1),
        ("D7-k1-14 null: container mutation is not a hub write",
         dict(cycle="hubs = [self._opt_config]\n        hubs.append(1)"), 0),
        ("D7-k1-15 seen: return helper",
         dict(cycle="cfg = self._ret_cfg()\n        cfg.x = 1"), 1),
        ("D7-k1-15: contextmanager yield",
         dict(cycle="with self._cm_cfg() as cfg:\n            cfg.x = 1"), 1),
        ("D7-k1-15: asynccontextmanager yield",
         dict(cycle="async with self._acm_cfg() as cfg:\n            cfg.x = 1"), 1),
        ("D7-k1-15: contextmanager yield from",
         dict(cycle="with self._cm_from() as cfg:\n            cfg.x = 1"), 1),
        ("D7-k1-16 seen: event by reference",
         dict(init="async_track_state_change_event(self.hass, [], self._on_ev)",
              event="self._current_state.x = 1"), 1),
        ("D7-k1-16: event wrapped in lambda",
         dict(init="async_track_state_change_event(self.hass, [], lambda e: self._on_ev(e))",
              event="self._current_state.x = 1"), 1),
        ("D7-k1-16: event wrapped in nested def",
         dict(init="def _cb(e):\n            self._on_ev(e)\n        async_track_state_change_event(self.hass, [], _cb)",
              event="self._current_state.x = 1"), 1),
        ("D7-k1-16: event via getattr",
         dict(init='async_track_state_change_event(self.hass, [], getattr(self, "_on_ev"))',
              event="self._current_state.x = 1"), 1),
        ("D7-k1-16: event via local alias",
         dict(init="cb = self._on_ev\n        async_track_state_change_event(self.hass, [], cb)",
              event="self._current_state.x = 1"), 1),
        ("D7-k1-17 seen: a mutator on a hub's __dict__", dict(cycle="self._opt_config.__dict__.update(x=1)"), 1),
        ("D7-k1-17: a mutator on vars(hub)", dict(cycle="vars(self._opt_config).update(x=1)"), 1),
        ("D7-k1-17: an item store on vars(hub)", dict(cycle="vars(self._opt_config)['x'] = 1"), 1),
        ("D7-k1-17 null: a read of vars(hub)", dict(cycle="return vars(self._opt_config).get('x')"), 0),
        ("D7-k1-16 null: unrelated lambda",
         dict(init="async_track_state_change_event(self.hass, [], lambda e: None)",
              event="self._current_state.x = 1"), 0),
    ]
    for label, kw, want in cases:
        got = sites(**kw)
        R.check(f"hub_solve_writes {label} == {want}", got == want, f"got {got}")


def payload_r12_spellings() -> None:
    """#4679 (D7-k1-18, 19, 26): unfollowed exprs, aliased Any, off-cycle publishers."""
    from archscore.metrics import common, untyped_payload_keys as U

    def measure(coord_src: str, payload_src: str = "", other_src: str = "") -> dict:
        with tempfile.TemporaryDirectory(prefix="archscore-pay-r12-") as tmp:
            pkg = Path(tmp) / "custom_components" / "heatpump_optimizer"
            pkg.mkdir(parents=True)
            (pkg / "coordinator.py").write_text(coord_src)
            if payload_src:
                (pkg / "payload.py").write_text(payload_src)
            if other_src:
                (pkg / "other.py").write_text(other_src)
            common.reset_caches()
            common.load.cache_clear()
            return U.measure(Path(tmp))

    base_coord = (
        "import copy\n"
        "from types import MappingProxyType\n"
        "def _view():\n"
        "    d = {'p': 1}\n"
        "    return {RET}\n"
        "class HeatPumpOptimizerCoordinator:\n"
        "    async def _async_update_data(self):\n"
        "        data = {}\n"
        "        {MERGE}\n"
        "        return data\n"
    )
    expr_cases = [
        ("seen: return d", "d", "data = {**data, **_view()}", 1),
        ("seen: data |= view", "d", "data |= _view()", 1),
        ("D7-k1-18: d.copy()", "d.copy()", "data = {**data, **_view()}", 1),
        ("D7-k1-18: copy.deepcopy(d)", "copy.deepcopy(d)", "data = {**data, **_view()}", 1),
        ("D7-k1-18: MappingProxyType(d)", "MappingProxyType(d)", "data = {**data, **_view()}", 1),
        ("D7-k1-18: dict of pairs", "dict([('p', 1)])", "data = {**data, **_view()}", 1),
        ("D7-k1-18: data = data | view", "d", "data = data | _view()", 1),
        ("D7-k1-18: tuple-bound view", "d", "extra, _n = _view(), 0\n        data = {**data, **extra}", 1),
        ("D7-k1-18: walrus view", "d", "data = {**data, **(extra := _view())}", 1),
    ]
    for label, ret, merge, want in expr_cases:
        got = measure(base_coord.replace("{RET}", ret).replace("{MERGE}", merge))["value"]
        R.check(f"untyped_payload_keys {label} == {want}", got == want, f"got {got}")

    # Fail-closed check for an unfollowed external expression
    unfollowed = measure(
        "class HeatPumpOptimizerCoordinator:\n"
        "    async def _async_update_data(self):\n"
        "        return _external_unknown()\n"
    )
    R.check("untyped_payload_keys D7-k1-18: unfollowed expr fails closed into dynamic_key_sites",
            bool(unfollowed["details"]["dynamic_key_sites"]), f"got {unfollowed['details']}")

    alias_coord = (
        "from .payload import Payload\n"
        "class HeatPumpOptimizerCoordinator:\n"
        "    async def _async_update_data(self) -> Payload:\n"
        "        return {'p': 1}\n"
    )
    alias_cases = [
        ("seen: bare Any", "from typing import Any, TypedDict\nclass Payload(TypedDict):\n    p: Any\n", "", 1),
        ("seen: module alias", "from typing import Any, TypedDict\n_A = Any\nclass Payload(TypedDict):\n    p: _A\n", "", 1),
        ("seen null: typed int", "from typing import TypedDict\nclass Payload(TypedDict):\n    p: int\n", "", 0),
        ("D7-k1-19: import alias Any",
         "from typing import Any as AnyValue, TypedDict\nclass Payload(TypedDict):\n    p: AnyValue\n", "", 1),
        ("D7-k1-19: typing_extensions Any alias",
         "from typing import TypedDict\nfrom typing_extensions import Any as AnyExt\n"
         "class Payload(TypedDict):\n    p: AnyExt\n", "", 1),
        ("D7-k1-19: builtins object alias",
         "from builtins import object as AnyObj\nfrom typing import TypedDict\n"
         "class Payload(TypedDict):\n    p: AnyObj\n", "", 1),
        ("D7-k1-19: package re-export of import alias",
         "from typing import TypedDict\nfrom .other import AnyValue\nclass Payload(TypedDict):\n    p: AnyValue\n",
         "from typing import Any as AnyValue\n", 1),
        ("D7-k1-19: if-nested alias",
         "from typing import Any, TypedDict\nif True:\n    _IfAny = Any\nclass Payload(TypedDict):\n    p: _IfAny\n",
         "", 1),
        ("D7-k1-19: tuple-bound alias",
         "from typing import Any, TypedDict\n_TA, _TB = Any, int\nclass Payload(TypedDict):\n    p: _TA\n", "", 1),
    ]
    for label, psrc, osrc, want in alias_cases:
        got = measure(alias_coord, psrc, osrc)["value"]
        R.check(f"untyped_payload_keys {label} == {want}", got == want, f"got {got}")

    pub_cases = [
        ("D7-k1-26: _publish_uncycled helper",
         "async def _publish_uncycled(coord, data):\n    coord.data = data\n"
         "class HeatPumpOptimizerCoordinator:\n"
         "    async def _async_update_data(self):\n        return {}\n"
         "    async def notify(self):\n        await _publish_uncycled(self, {**self.data, 'p': 1})\n", "", 1),
        ("D7-k1-26: async_set_updated_data",
         "class HeatPumpOptimizerCoordinator:\n"
         "    async def _async_update_data(self):\n        return {}\n"
         "    def notify(self):\n        self.async_set_updated_data({**self.data, 'p': 1})\n", "", 1),
        ("D7-k1-26: direct self.data store",
         "class HeatPumpOptimizerCoordinator:\n"
         "    async def _async_update_data(self):\n        return {}\n"
         "    def notify(self):\n        self.data = {**self.data, 'p': 1}\n", "", 1),
        ("D7-k1-26 null: typed off-cycle publish",
         "from .payload import Payload\n"
         "class HeatPumpOptimizerCoordinator:\n"
         "    async def _async_update_data(self) -> Payload:\n        return {}\n"
         "    def notify(self):\n        self.async_set_updated_data({'p': 1})\n",
         "from typing import TypedDict\nclass Payload(TypedDict):\n    p: int\n", 0),
    ]
    for label, csrc, psrc, want in pub_cases:
        got = measure(csrc, psrc)["value"]
        R.check(f"untyped_payload_keys {label} == {want}", got == want, f"got {got}")


def family_r12_spellings() -> None:
    """#4680 (D7-k1-20, 21): all shipped catalogues + non-literal overrides + refusal on unreadable table."""
    from archscore import counters
    from archscore.metrics import family_splits as F

    def mk_tree(tmp: Path, names: dict[str, dict[str, str]], const_src: str) -> Path:
        pkg = tmp / "custom_components" / "heatpump_optimizer"
        tr = pkg / "translations"
        tr.mkdir(parents=True)
        for lang in ("da", "de", "en", "fi", "nb", "sv"):
            lang_names = names.get(lang, {"fam_a": "Fam Alpha", "fam_b": "Fam Beta"})
            (tr / f"{lang}.json").write_text(json.dumps({"entity": {"sensor": {
                k: {"name": v} for k, v in lang_names.items()
            }}}))
        (pkg / "const.py").write_text(const_src)
        return tmp

    clean_const = "ENTITY_FAMILY_OVERRIDES: dict[str, str] = {}\n"
    with tempfile.TemporaryDirectory(prefix="archscore-fam-r12-") as t:
        base = mk_tree(Path(t) / "base", {}, clean_const)
        R.check("family_splits null: unsplit across six catalogues == 0", F.measure(base)["value"] == 0)
        for lang in ("sv", "de", "fi", "nb", "da"):
            names = {
                other: (
                    {"fam_a": "Aaa Alpha", "fam_b": "Fam Beta", "other": "Cab Mid"}
                    if other == lang
                    else {"fam_a": "Fam Alpha", "fam_b": "Fam Beta", "other": "Zzz"}
                )
                for other in ("da", "de", "en", "fi", "nb", "sv")
            }
            got = F.measure(mk_tree(Path(t) / f"split_{lang}", names, clean_const))["value"]
            R.check(f"family_splits D7-k1-20: split in {lang}.json == 1", got == 1, f"got {got}")

        ov_cases = [
            ("seen: literal dict", "ENTITY_FAMILY_OVERRIDES = {'fam_a': 'm7'}\n", 1),
            ("D7-k1-21: **dict.fromkeys spread",
             "ENTITY_FAMILY_OVERRIDES = {**dict.fromkeys(('fam_a',), 'm7')}\n", 1),
            ("D7-k1-21: MappingProxyType",
             "from types import MappingProxyType\nENTITY_FAMILY_OVERRIDES = MappingProxyType({'fam_a': 'm7'})\n", 1),
            ("D7-k1-21: dict of pairs",
             "ENTITY_FAMILY_OVERRIDES = dict([('fam_a', 'm7')])\n", 1),
            ("D7-k1-21: dict union",
             "ENTITY_FAMILY_OVERRIDES = {} | {'fam_a': 'm7'}\n", 1),
        ]
        for idx, (label, csrc, want) in enumerate(ov_cases):
            got = counters.family_orphan_overrides(mk_tree(Path(t) / f"ov_{idx}", {}, csrc))
            R.check(f"family_orphan_overrides {label} == {want}", got == want, f"got {got}")

        for idx, bad_src in enumerate([
            "ENTITY_FAMILY_OVERRIDES = make_overrides()\n",
            "ENTITY_FAMILY_OVERRIDES = {}\nENTITY_FAMILY_OVERRIDES['fam_a'] = 'm7'\n",
        ]):
            try:
                F.overrides(mk_tree(Path(t) / f"bad_{idx}", {}, bad_src))
                raised = False
            except ValueError:
                raised = True
            R.check(f"family_splits.overrides D7-k1-21: unreadable spelling #{idx} raises ValueError", raised)


def unused_boundary_r12_spellings() -> None:
    """#4681 (D7-k1-22, 23): dynamic boundary imports and annotation-only string reads."""
    from archscore.metrics import common, layering

    def count(src: str) -> int:
        with tempfile.TemporaryDirectory(prefix="archscore-lay-r12-") as tmp:
            pkg = Path(tmp) / "custom_components" / "heatpump_optimizer"
            pkg.mkdir(parents=True)
            (pkg / "pure.py").write_text(src)
            common.reset_caches()
            common.load.cache_clear()
            return layering.measure(Path(tmp))["unused_boundary_imports"]

    cases = [
        ("seen: unread import homeassistant", "import homeassistant\n", 1),
        ("D7-k1-22: discarded import_module", 'import importlib\nimportlib.import_module("homeassistant")\n', 1),
        ("D7-k1-22: discarded import_module name=",
         'import importlib\nimportlib.import_module(name="homeassistant")\n', 1),
        ("D7-k1-22: discarded import_module const",
         'import importlib\n_M = "homeassistant"\nimportlib.import_module(_M)\n', 1),
        ("D7-k1-22: unread bound import_module",
         'import importlib\n_ha = importlib.import_module("homeassistant")\n', 1),
        ("D7-k1-22 null: used bound import_module",
         'import importlib\n_ha = importlib.import_module("homeassistant")\nX = _ha.const\n', 0),
        ("D7-k1-23: string constant outside annotation",
         'import homeassistant\n_S = "homeassistant.helpers.storage"\n', 1),
        ("D7-k1-23: dict key string outside annotation",
         'import homeassistant\n_D = {"homeassistant": 1}\n', 1),
        ("D7-k1-23 null: arg string annotation",
         'import homeassistant\ndef f(x: "homeassistant.core.HomeAssistant") -> None:\n    pass\n', 0),
        ("D7-k1-23 null: subscript string annotation",
         'import homeassistant\ndef f(x: list["homeassistant"]) -> None:\n    pass\n', 0),
        ("D7-k1-23 null: AnnAssign string annotation",
         'import homeassistant\nx: "homeassistant" = None\n', 0),
    ]
    for label, src, want in cases:
        got = count(src)
        R.check(f"unused_boundary_imports {label} == {want}", got == want, f"got {got}")


def card_dead_r12_spellings() -> None:
    """#4682 (D7-k1-24, 25): self-references excluded and ES2022 private / class-field arrow definitions."""
    def dead(js: str) -> list[str]:
        return card.dead_definitions(card.tokenize(js))

    cases = [
        ("seen: normal dead member", "class C { _u(x) { return x + 1; } } new C();\n", ["_u"]),
        ("seen: getter", "class C { get m() { return 1; } } new C();\n", ["m"]),
        ("seen: static method", "class C { static s() { return 1; } } new C();\n", ["s"]),
        ("seen: top-level const", "const M7 = 1;\n", ["M7"]),
        ("D7-k1-24: recursive member", "class C { _u(n) { return n > 0 ? this._u(n - 1) : 0; } } new C();\n", ["_u"]),
        ("D7-k1-24: self-rescheduling member",
         "class C { _t() { this._tm = setTimeout(() => this._t(), 1000); } } new C();\n", ["_t"]),
        ("D7-k1-24: recursive top-level function",
         "function f(n) { return n > 0 ? f(n - 1) : 0; }\n", ["f"]),
        ("D7-k1-24: recursive top-level arrow",
         "const g = (n) => n > 0 ? g(n - 1) : 0;\n", ["g"]),
        ("D7-k1-24 null: called outside body",
         "class C { _u(n) { return n > 0 ? this._u(n - 1) : 0; } render() { return this._u(2); } } new C();\n", []),
        ("D7-k1-25: ES2022 private method", "class C { #p(x) { return x + 1; } } new C();\n", ["#p"]),
        ("D7-k1-25: private method distinct from live public",
         "class C { #p(x) { return x; } pub() { return this.p; } } new C();\n", ["#p", "pub"]),
        ("D7-k1-25: class-field arrow", "class C { _a = (x) => { return x + 1; }; } new C();\n", ["_a"]),
        ("D7-k1-25: class-field single-arg arrow", "class C { _a = x => x + 1; } new C();\n", ["_a"]),
        ("D7-k1-25: class-field function", "class C { _f = function(x) { return x; }; } new C();\n", ["_f"]),
        ("D7-k1-25: method after semicolon-less field", "class C { x = 1 _m() { return 1; } } new C();\n", ["_m"]),
        ("D7-k1-25 null: used private method",
         "class C { #p(x) { return x; } render() { return this.#p(1); } } new C();\n", []),
    ]
    for label, js, want in cases:
        got = dead(js)
        R.check(f"card_dead_definitions {label} == {want}", got == want, f"got {got}")


# ---------------------------------------------------------------- the generated corpora (#4862)
#: Fields of Python's grammar that hold a stored-to expression, and the identifiers a statement binds without
#: one. ``binding_spellings`` derives both from the interpreter's own ``ast`` signatures.
_TARGETS = {"target", "targets", "optional_vars"}
_NOT_A_VALUE_BINDING = {
    # (node, field) -> why ``common.node_bindings`` gives it no target
    ("Delete", "targets"): "unbinds", ("Global", "names"): "declares a scope", ("Nonlocal", "names"): "declares a scope",
    ("TypeAlias", "name"): "read by _alias_bindings", ("arg", "arg"): "a parameter, bound by its calls",
    ("keyword", "arg"): "names a parameter of the callee", ("Attribute", "attr"): "a target or a read, as its ctx says",
    ("Name", "id"): "a target or a read, as its ctx says", ("ImportFrom", "module"): "names a module",
    ("alias", "name"): "the import statement's own", ("alias", "asname"): "the import statement's own",
    ("MatchClass", "kwd_attrs"): "names an attribute", ("TypeVar", "name"): "a type parameter",
    ("ParamSpec", "name"): "a type parameter", ("TypeVarTuple", "name"): "a type parameter",
}


def binding_spellings() -> None:
    """The enumeration rule under every corpus below: each place Python's grammar binds a name is one
    ``common.node_bindings`` yields, or is listed above with the reason it binds no value."""
    import re

    from archscore.metrics import common

    grammar = {(name, m[2]) for name, cls in vars(ast).items()
               if isinstance(cls, type) and issubclass(cls, ast.AST) and (cls.__doc__ or "").startswith(name + "(")
               for m in re.finditer(r"(\w+)[*?]? (\w+)", cls.__doc__)
               if m[2] in _TARGETS or m[1] == "identifier"}
    samples = {
        ("Assign", "targets"): "x = v", ("AnnAssign", "target"): "x: int = v", ("AugAssign", "target"): "x += v",
        ("NamedExpr", "target"): "(x := v)", ("For", "target"): "for x in v: pass",
        ("AsyncFor", "target"): "async def f():\n    async for x in v: pass",
        ("comprehension", "target"): "[0 for x in v]", ("withitem", "optional_vars"): "with v as x: pass",
        ("ExceptHandler", "name"): "try: pass\nexcept E as x: pass", ("FunctionDef", "name"): "def x(): pass",
        ("AsyncFunctionDef", "name"): "async def x(): pass", ("ClassDef", "name"): "class x: pass",
        ("MatchAs", "name"): "match v:\n    case x: pass", ("MatchStar", "name"): "match v:\n    case [*x]: pass",
        ("MatchMapping", "rest"): "match v:\n    case {**x}: pass",
    }

    def bound(src: str) -> set[str]:
        return {t.id for t, _v, _o in common.bindings(ast.parse(src)) if isinstance(t, ast.Name)}
    R.check("bindings: the grammar's binding fields are each sampled or listed as binding no value",
            len(grammar) > 20 and grammar == set(samples) | (set(_NOT_A_VALUE_BINDING) & grammar),
            f"unread: {sorted(grammar - set(samples) - set(_NOT_A_VALUE_BINDING))}; "
            f"gone: {sorted(set(samples) - grammar)}")
    R.check("bindings: node_bindings yields the name each of them binds",
            all("x" in bound(src) for src in samples.values()),
            f"{[k for k, src in samples.items() if 'x' not in bound(src)]}")
    R.check("bindings: an import binds its local name", bound("import a.b, c as x\nfrom d import e") == {"a", "x", "e"})
    R.check("bindings: every leaf of a nested, starred target is yielded",
            bound("(a, [b, *c]), d.e, f[0] = v") == {"a", "b", "c"}
            and bound("a, b = (p, q) if t else (r, s)") == {"a", "b"})


def _sites(cycle: str = "pass", event: str = "pass", init: str = "pass", extra: str = "") -> int:
    from archscore.metrics import common, hub_solve_writes as H

    with tempfile.TemporaryDirectory(prefix="archscore-hub-r12-") as tmp:
        pkg = Path(tmp) / "custom_components" / "heatpump_optimizer"
        pkg.mkdir(parents=True)
        body = {"{CYCLE}": cycle, "{EVENT}": event, "{INIT}": init}
        src = _HUB_R12_PKG
        for k, v in body.items():
            src = src.replace(k, v.replace("\n", "\n        "))
        (pkg / "coordinator.py").write_text(src + _HUB_R12_MORE + extra)
        common.reset_caches()
        common.load.cache_clear()
        return H.measure(Path(tmp))["value"]


_HUB_R12_MORE = """

import asyncio
import dataclasses
import heapq
import operator
import threading
from types import SimpleNamespace


class _Wrap:
    def __init__(self, cb):
        self.cb = cb

    def __call__(self, event):
        self.cb(event)


class _Sub:
    def __init__(self, hass, cb):
        async_track_state_change_event(hass, [], cb)


class _Keep:
    def __init__(self, cb):
        self.cb = cb


class _Entered(_Holder):
    def __enter__(self):
        return self.cfg

    def __exit__(self, *exc):
        return None

    def get(self):
        return self.cfg


@dataclasses.dataclass
class _Data:
    cfg: object
    n: int = 0


def _two(n, cfg):
    cfg.x = 1


def _all(*cfgs, **named):
    for cfg in (*cfgs, *named.values()):
        cfg.x = 1


def _calls(fn, cfg):
    fn(cfg)


def _same(cfg):
    return cfg


_ALIAS = _bump
_STEPS = (_bump,)


@contextlib.contextmanager
def _cm_returning(cfg):
    if cfg is None:
        yield None
    return cfg
"""

HUB = "self._opt_config"

#: How a hub gets into a container ``c`` ...
_PLACED = {
    "list display": "c = [{H}]", "tuple display": "c = ({H}, 1)", "set display": "c = {{H}}",
    "dict display": 'c = {"c": {H}}', "starred display": "c = [*({H},)]", "dict spread": 'c = {**{"c": {H}}}',
    "list()": "c = list(({H},))", "dict(kw)": "c = dict(c={H})", "dict(pairs)": 'c = dict([("c", {H})])',
    "append": "c = []\nc.append({H})", "add": "c = set()\nc.add({H})", "insert": "c = []\nc.insert(0, {H})",
    "extend": "c = []\nc.extend([{H}])", "augmented": "c = []\nc += [{H}]", "concatenation": "c = [] + [{H}]",
    "item store": 'c = {}\nc["c"] = {H}', "nested item store": 'c = {}\nc["a"]["c"] = {H}',
    "tuple item store": 'c = {}\nc["c"], n = {H}, 1', "update": 'c = {}\nc.update({"c": {H}})',
    "update(kw)": "c = {}\nc.update(c={H})", "setdefault": 'c = {}\nc.setdefault("c", {H})',
    "union": 'c = {} | {"c": {H}}', "comprehension": "c = [h for h in ({H},)]",
    "dict comprehension": "c = {k: {H} for k in (1,)}", "unbound append": "c = []\nlist.append(c, {H})",
    "held append": "c = []\nadd = c.append\nadd({H})", "operator.setitem": 'c = {}\noperator.setitem(c, "c", {H})',
    "heappush": "c = []\nheapq.heappush(c, {H})", "nested display": "c = [[{H}]]",
}
#: ... and how the write takes it out again.
_TAKEN = {
    "loop": "for cfg in c:\n    cfg.x = 1", "subscript": "c[0].x = 1", "bound subscript": "cfg = c[0]\ncfg.x = 1",
    "slice": "for cfg in c[0:1]:\n    cfg.x = 1", "get": 'c.get("c").x = 1', "pop": "c.pop().x = 1",
    "values": "for cfg in c.values():\n    cfg.x = 1", "items": "for k, cfg in c.items():\n    cfg.x = 1",
    "items, whole pair": "for t in c.items():\n    t[1].x = 1",
    "enumerate": "for i, cfg in enumerate(c):\n    cfg.x = 1", "zip": "for i, cfg in zip((1,), c):\n    cfg.x = 1",
    "unpack": "cfg, n = c\ncfg.x = 1", "starred unpack": "n, *r = c\nr[0].x = 1", "next": "next(iter(c)).x = 1",
    "sorted": "for cfg in sorted(c):\n    cfg.x = 1", "comprehension": "[_bump(cfg) for cfg in c]",
    "map": "list(map(_bump, c))", "splat": "_bump(*c)", "keyword splat": "_bump(**c)", "to a helper": "_all(*c)",
    "match": "match c:\n    case [cfg]:\n        cfg.x = 1",
}
#: Each way a name is bound to a hub.
_BOUND = {
    "assign": "cfg = {H}", "chained": "cfg = b = {H}", "annotated": "cfg: object = {H}", "tuple": "cfg, n = {H}, 1",
    "nested tuple": "(cfg, n), m = ({H}, 1), 2", "walrus": "print(cfg := {H})", "conditional": "cfg = {H} if n else None",
    "tuple conditional": "cfg, n = ({H}, 1) if n else (None, 2)", "or": "cfg = None or {H}",
    "loop over a display": "for cfg in ({H},):\n    pass", "pairs loop": "for n, cfg in ((1, {H}),):\n    pass",
    "match": "match {H}:\n    case cfg:\n        pass", "with": "with _Entered({H}) as cfg:\n    pass",
    "helper": "cfg = _same({H})", "keyword helper": "cfg = _same(cfg={H})", "generator": "for cfg in self._sub_gen():\n    pass",
    "next of a generator": "cfg = next(self._sub_gen())", "generator held": "g = self._sub_gen()\ncfg = next(g)",
    "generator sent": "cfg = self._sub_gen().send(None)", "list of a generator": "cfg = list(self._sub_gen())[0]",
    "context manager": "with self._cm_cfg() as cfg:\n    pass", "yield from": "with self._cm_from() as cfg:\n    pass",
    "nested def's return": "def _g():\n    return {H}\ncfg = _g()", "lambda's value": "cfg = (lambda: {H})()",
    "object method": "cfg = _Holder({H})\ncfg = cfg.cfg", "returned by a method": "cfg = _Entered({H}).get()",
    "dataclass": "cfg = _Data({H}).cfg", "namespace": "cfg = SimpleNamespace(c={H}).c",
    "attribute store": "h = _Holder(None)\nh.cfg = {H}\ncfg = h.cfg",
}
#: Each way a package callable is held ...
_HELD = {
    "name": "f = _bump", "module alias": "f = _ALIAS", "module table": "f = _STEPS[0]", "lambda": "f = lambda cfg: _bump(cfg)",
    "nested def": "def f(cfg):\n    _bump(cfg)", "nested def, own write": "def f(cfg):\n    cfg.x = 1",
    "nested def in a nested def": "def f(cfg):\n    def g(c):\n        _bump(c)\n    g(cfg)",
    "method": "f = _Bumper().apply", "partial": "f = functools.partial(_bump)", "partial with a bound argument":
    "f = functools.partial(_two, 1)", "partial of a partial": "f = functools.partial(functools.partial(_two, 1))",
    "dispatch dict": 'f = {"a": _bump}["a"]', "tuple": "f, n = _bump, 1", "conditional": "f = _bump if 1 else None",
}
#: ... and each way it is invoked on the hub.
_INVOKED = {
    "call": "f({H})", "keyword call": "f(cfg={H})", "splat": "f(*({H},))", "keyword splat": 'f(**{"cfg": {H}})',
    "executor": "await self.hass.async_add_executor_job(f, {H})", "run_in_executor":
    "await self.hass.loop.run_in_executor(None, f, {H})", "to_thread": "await asyncio.to_thread(f, {H})",
    "partial": "functools.partial(f, {H})()", "partial keyword": "functools.partial(f, cfg={H})()",
    "partial in an executor": "await self.hass.async_add_executor_job(functools.partial(f, {H}))",
    "thread": "threading.Thread(target=f, args=({H},)).start()", "map": "list(map(f, [{H}]))",
    "package parameter": "_calls(f, {H})", "default argument": "(lambda c={H}: f(c))()", "closure": "cfg = {H}\n(lambda: f(cfg))()",
}
#: Each adapter between a coordinator method and the subscription.
_ADAPTED = {
    "reference": "cb = self._on_ev", "lambda": "cb = lambda e: self._on_ev(e)",
    "nested def": "def cb(e):\n    self._on_ev(e)", "nested def over a nested def":
    "def g(e):\n    self._on_ev(e)\ndef cb(e):\n    g(e)", "getattr": 'cb = getattr(self, "_on_ev")',
    "getattr in a lambda": 'cb = lambda e: getattr(self, "_on_ev")(e)', "partial": "cb = functools.partial(self._on_ev)",
    "wrapper object": "cb = _Wrap(self._on_ev)", "wrapper of a lambda": "cb = _Wrap(lambda e: self._on_ev(e))",
    "wrapper of a wrapper": "cb = _Wrap(_Wrap(self._on_ev))", "package function": "cb = _same(self._on_ev)",
    "tuple": "cb, n = self._on_ev, 1", "conditional": "cb = self._on_ev if 1 else None",
    "default argument": "def cb(e, f=self._on_ev):\n    f(e)", "alias in a lambda": "g = self._on_ev\ncb = lambda e: g(e)",
}
_SUBSCRIBED = {
    "positional": "async_track_state_change_event(self.hass, [], cb)",
    "keyword": "async_track_state_change_event(self.hass, [], action=cb)",
    "in a container": "async_track_state_change_event(self.hass, [cb])", "constructor that subscribes": "_Sub(self.hass, cb)",
}


_FOOT_PKG = """
from typing import Any


class HeatPumpOptimizerCoordinator:
    def __init__(self):
        self.x = 1

    def go(self):
        %s

    def twin(self, coord):
        return coord.x + 1
"""
_FOOT_BODY = "y = owner.x + 1\n{i}return y * 2\n"


def footprint_methods() -> None:
    """Counter C27: a function handed the coordinator reads the same whether it stands in the module, in a class,
    or in a class and bound back to its name. ``owner: Any`` says nothing, so only the call site tells its role. Each
    program is read beside its call alone: ``h.Op().f(self)`` is a statement of the caller, ``h.f(self)`` plumbing."""
    from archscore.metrics import common

    def reading(call: str, helper: str) -> tuple[int, int]:
        with tempfile.TemporaryDirectory(prefix="archscore-foot-") as tmp:
            pkg = Path(tmp) / "custom_components" / "heatpump_optimizer"
            pkg.mkdir(parents=True)
            (pkg / "coordinator.py").write_text("from . import h\n" + _FOOT_PKG % call)
            (pkg / "h.py").write_text("from typing import Any\n\n\n" + helper)
            out = []
            for on in (True, False):
                common.reset_caches()
                common.load.cache_clear()
                footprint.METHODS_TOO = common.NAMED_METHODS = on
                try:
                    out.append(footprint.measure(Path(tmp))["coord_footprint"])
                finally:
                    footprint.METHODS_TOO = common.NAMED_METHODS = True
            return out[0], out[1]

    body = _FOOT_BODY.format(i="        ")
    static = f"class Op:\n    @staticmethod\n    def f(owner: Any):\n        {body}"
    inst = f"class Op:\n    def f(self, owner: Any):\n        {body}"
    cls = f"class Op:\n    @classmethod\n    def f(cls, owner: Any):\n        {body}"
    bare = f"class Op:\n    def f(owner: Any):\n        {body}"
    kept = "class kept:\n    def __init__(self, fn):\n        self.fn = fn\n\n    def __get__(self, obj, owner=None):\n        return self.fn\n\n\n"
    outer = f"class Outer:\n    class Op:\n        def f(owner: Any):\n            {_FOOT_BODY.format(i='            ')}"
    seen = bare.replace("owner: Any", "owner: 'HeatPumpOptimizerCoordinator'")

    def under(decorator: str, head: str = "") -> str:
        return head + bare.replace("    def f", f"    @{decorator}\n    def f")
    plain, off = reading("return h.f(self)", f"def f(owner: Any):\n    {_FOOT_BODY.format(i='    ')}")
    empty, _ = reading("return 1 + 1", "X = 1\n")
    R.check("coord_footprint (C27): the plain function is charged its two statements, counter on or off",
            plain == off and plain == empty - 1 + 2, f"plain {plain}, off {off}, no helper {empty}")
    moved = {
        "a static method, called through its class": ("return h.Op.f(self)", static),
        "a static method bound to a name": ("return h.f(self)", static + "\n\nf = Op.f\n"),
        "an instance method bound to a name": ("return h.f(self)", inst + "\n\nf = Op().f\n"),
        "an instance method of a module-level instance": ("return h.f(self)", inst + "\n\n_op = Op()\nf = _op.f\n"),
        "an instance method on that instance": ("return h._op.f(self)", inst + "\n\n_op = Op()\n"),
        "a class method bound to a name": ("return h.f(self)", cls + "\n\nf = Op.f\n"),
        "an alias of an alias": ("return h.f(self)", static + "\n\n_g = Op.f\nf = _g\n"),
        "a method with no decorator, called through its class": ("return h.Op.f(self)", bare),
        "a method with no decorator, bound to a name": ("return h.f(self)", bare + "\n\nf = Op.f\n"),
        "...and that no call the engine follows reaches": ("return getattr(h.Op, 'f')(self)", seen),
        "@builtins.staticmethod": ("return h.Op().f(self)", under("builtins.staticmethod", "import builtins\n\n\n")),
        "staticmethod imported under another name": ("return h.Op().f(self)", under("sm", "from builtins import staticmethod as sm\n\n\n")),
        "a module's alias of staticmethod": ("return h.Op().f(self)", under("sm", "_s = staticmethod\nsm = _s\n\n\n")),
        "the class body's alias of staticmethod": ("return h.Op().f(self)", under("sm").replace("    @", "    sm = staticmethod\n\n    @")),
        "f = staticmethod(f) in the class body": ("return h.Op().f(self)", bare + "\n    f = staticmethod(f)\n"),
        "g = staticmethod(f) in the class body": ("return h.Op().g(self)", bare + "\n    g = staticmethod(f)\n"),
        "a class body's name for a module function": (
            "return h.Op.f(self)", f"def _f(owner: Any):\n    {_FOOT_BODY.format(i='    ')}\n\nclass Op:\n    f = _f\n"),
        "a decorator of its own that binds nothing": ("return h.Op().f(self)", under("kept", kept)),
        "...its argument given by name": ("return h.Op().f(owner=self)", under("kept", kept)),
        "...read off a named instance": ("return h._op.f(self)", under("kept", kept) + "\n\n_op = Op()\n"),
        "...bound to a name": ("return h.f(self)", under("kept", kept) + "\n\nf = Op().f\n"),
        "...and called in its own module": ("return h.g(self)", under("kept", kept) + "\n\nf = Op().f\n\n\ndef g(who: Any):\n    f(who)\n"),
        "names for staticmethod that go round": ("return h.Op.f(self)", under("sm", "sm = _s\n_s = sm\n\n\n")),
        **{f"{name}, with room for a receiver": (call, helper.replace("owner: Any", "owner: Any, k=1")) for name, call, helper in (
            ("an alias of staticmethod", "return h.Op().f(self)", under("sm", "sm = staticmethod\n\n\n")),
            ("f = staticmethod(f)", "return h.Op().f(self)", bare + "\n    f = staticmethod(f)\n"),
            ("g = staticmethod(f)", "return h.Op().g(self)", bare + "\n    g = staticmethod(f)\n"))},
        "a static method of a nested class": ("return h.Outer.Op.f(self)", outer.replace("        def", "        @staticmethod\n        def")),
        "a method of a nested class, with no decorator": ("return h.Outer.Op.f(self)", outer),
        "a method of an instance's nested class": ("return h.Outer().Op.f(self)", outer),
        "a function under another name": ("return h.f(self)", f"def _f(owner: Any):\n    {_FOOT_BODY.format(i='    ')}\n\nf = _f\n"),
    }
    got = {name: (*reading(call, helper), reading(call, "X = 1\n")[0]) for name, (call, helper) in moved.items()}
    R.check("coord_footprint (C27): moving it into a class, or behind a name, moves nothing",
            all(on == alone + 2 for on, _, alone in got.values()), f"plain {plain}: {got}")
    R.check("...and each read lower with C27 off, which is the game",
            all(o < on for on, o, _ in got.values()), f"plain {plain}: {got}")
    # Known-open, the rows of ABOUT.md on bindings and on a def under an ``if``: each reads as if nothing were charged.
    gone = {
        "an instance that is called": ("return h.f(self)", "class Op:\n    def __call__(self, owner: Any):\n        " + body + "\n\nf = Op()\n"),
        "a cast": ("return h.f(self)", "from typing import cast\n\n\n" + static + "\n\nf = cast(object, Op.f)\n"),
        "a lambda": ("return h.f(self)", static + "\n\nf = lambda *a, **k: Op.f(*a, **k)\n"),
        "a partial": ("return h.f(self)", "import functools\n\n\n" + static + "\n\nf = functools.partial(Op.f)\n"),
        "a table": ("return h.T['f'](self)", static + "\n\nT = {'f': Op.f}\n"),
        "an unpacked pair": ("return h.f(self)", static + "\n\nf, _k = Op.f, 0\n"),
        "a def under an if in the class body": ("return h.Op.f(self)", "class Op:\n    if True:\n" + "\n".join("    " + ln for ln in static.splitlines()[1:]) + "\n")}
    left = {name: (reading(call, helper)[0], reading(call, "X = 1\n")[0]) for name, (call, helper) in gone.items()}
    R.check("coord_footprint (C27), known-open: a binding the row does not list leaves the count",
            all(on == alone for on, alone in left.values()), f"{left}")
    with tempfile.TemporaryDirectory(prefix="archscore-bind-") as tmp:
        pkg = Path(tmp) / "custom_components" / "heatpump_optimizer"
        pkg.mkdir(parents=True)
        (pkg / "coordinator.py").write_text(_FOOT_PKG % "pass")
        (pkg / "h.py").write_text(
            "def _late(me, owner, k=1):\n    return owner\n\n\ndef _named(me, owner, k=1):\n    return owner\n\n\ndef _free(who, k=1):\n    return who\n\n\ndef _mine(me):\n    return me\n\n\n"
            "class Op:\n    late = _late\n    named = _named\n    free = staticmethod(_free)\n    mine = _mine\n\n    @sm\n    def held(who, k=1):\n        pass\n\n\n"
            "_s = staticmethod\nsm = _s\n_op = Op()\n\n\n"
            "def a(x):\n    pass\n\n\ndef b(x):\n    pass\n\n\ndef c(x):\n    pass\n\n\n"
            "def go(coord):\n    late, free = Op().late, Op().free\n    late(coord)\n    free(coord)\n    Op().held(coord)\n    _op.named(coord)\n"
            "    a(Op().late(coord))\n    b(Op().free(coord))\n    c(Op().mine())\n")
        common.reset_caches()
        common.load.cache_clear()
        env, _ = common.engine(common.load(tmp), indirect=True).propagate(None)
    hub = {f"{f}.{p}": common.COORD in env[f"h:{f}"].get(p, ()) for f, p in (
        ("_late", "me"), ("_late", "owner"), ("_named", "me"), ("_named", "owner"), ("_free", "who"), ("_free", "k"), ("Op.held", "who"), ("Op.held", "k"), ("a", "x"), ("b", "x"))}
    R.check("a function a class body names binds a receiver, one it wraps in staticmethod does not, called, held as a value or read off a named instance",
            hub == {"_late.me": False, "_late.owner": True, "_named.me": False, "_named.owner": True, "_free.who": True, "_free.k": False, "Op.held.who": True, "Op.held.k": False, "a.x": True, "b.x": True}
            and bool(env["h:c"].get("x")), f"{hub} {env['h:c']}")
    # ``twin`` is the coordinator's own method and is handed one: its class counts it, and nothing counts it again.
    own, own_off = reading("return self.twin(self) + 1", "X = 1\n")
    R.check("coord_footprint (C27) control: the coordinator's own method handed a coordinator is counted once",
            own == own_off, f"{own} vs {own_off}")
    wired, _ = reading("return h.Op(self)", "class Op:\n    def __init__(self, owner: Any):\n        self.y = owner.x + 1\n")
    R.check("coord_footprint (C27) control: a constructor handed the coordinator is wiring, charged nothing",
            wired == empty - 1, f"{wired} vs {empty - 1}")
    through, _ = reading("return h.Op(self)", "class Op:\n    def __init__(self, owner: Any):\n        self.run(owner)\n\n"
                         "    def run(self, who: Any):\n        return who.x + 1\n")
    R.check("coord_footprint (C27): a method the constructor hands the coordinator on to is charged",
            through == empty - 1 + 1, f"{through} vs {empty}")
    looped, _ = reading("return h.f(self)", "f = g\ng = f\n")
    R.check("coord_footprint (C27) control: two names bound to each other are followed once and hold nothing",
            looped == empty - 1, f"{looped} vs {empty - 1}")
    coord = bare.replace("owner: Any", "coord").replace("owner", "coord")
    received = {call: (reading(call, helper)[0], reading(call, "X = 1\n")[0]) for call, helper in (
        ("return h.Op().f()", coord), ("return h.f()", coord + "\n\nf = Op().f\n"),
        ("return h.Outer.Op().f()", outer.replace("owner: Any", "coord").replace("owner", "coord")))}
    R.check("coord_footprint (C27) control: a receiver is not handed over, whatever it is called",
            all(on == alone for on, alone in received.values()), f"{received}")
    both, _ = reading("h.Op.f(self)\n        return h.Op().f()", coord)
    R.check("coord_footprint (C27): one call that hands the coordinator to it counts, beside one that binds a receiver",
            both == plain + 1, f"{both} vs {plain} and the second call")
    given = {how: reading("return h.go(self)", f"import typing\nfrom typing import cast as as_\nalias = as_\nN = typing.NewType('N', Any)\n\n\ndef f(owner: Any):\n    "
                          f"{_FOOT_BODY.format(i='    ')}\n\ndef go(coord):\n    return f({how})\n")[0]
             for how in ("coord or 1", "as_(Any, coord)", "alias(Any, coord)", "N(coord)", "typing.cast(Any, coord)", "typing.assert_type(coord, Any)")}
    R.check("coord_footprint: a coordinator handed on under a type label is the coordinator",
            len(set(given.values())) == 1, f"{given}")
    free, free_off = reading("return h.f(3) + 1", inst + "\n\nf = Op().f\n")
    R.check("coord_footprint (C27) control: a method handed something else is charged nothing",
            free == free_off, f"{free} vs {free_off}")


def annotated_clones() -> None:
    """Counter C26: a type label in a copied body is neither a difference nor a node, and removing a copy pays."""
    from archscore import counters
    S = vector.load_structure(ROOT)

    def copies(*bodies: str, on: bool = True) -> int:
        src = "import typing as t\nfrom typing import assert_type, cast, cast as c\nas_ = cast\n\n" + "\n\n".join(f"def f{i}(box, k):\n    " + b.replace("\n", "\n    ") for i, b in enumerate(bodies))
        counters.ANNOTATED_AS_PLAIN = on
        try:
            return sum(len(g) for g in counters.gapped_clones(S, [(S.REPO_ROOT / "m.py", ast.parse(src))]))
        finally:
            counters.ANNOTATED_AS_PLAIN = True

    # two statements, so one window: with a third, the pair beside the labelled one would join the copies anyway
    body = "{t} = box.third(k, 2) - box.fourth(k)\nreturn box.first(k) + box.fifth(k) + box.sixth(k, 4)"
    for name, plain, label in (("a local", "high", "high: float"), ("an attribute", "box.high", "box.high: float"),
                               ("an item", "box[k]", "box[k]: dict[str, tuple[int, float]]")):
        a, b = body.format(t=plain), body.format(t=label)
        R.check(f"clone window (C26): labelling {name} in one copy leaves the copy joined",
                copies(a, a) == copies(a, b) == 2 and copies(a, b, on=False) == 0,
                f"{copies(a, a)} {copies(a, b)}, off {copies(a, b, on=False)}")
    plain = body.format(t="high")
    for label in ("cast(float, {e})", "cast('float', {e})", "c(float, {e})", "t.cast(float, {e})", "as_(float, {e})", "assert_type({e}, float)",
                  "cast(typ=float, val={e})", "cast(int, assert_type({e}, float))"):
        b = plain.replace("box.third(k, 2)", label.format(e="box.third(k, 2)"))
        R.check(f"clone window (C26): {label.format(e='..')} in one copy leaves the copy joined",
                copies(plain, b) == 2 and copies(plain, b, on=False) == 0, f"{copies(plain, b)}, off {copies(plain, b, on=False)}")
    third = plain.replace("box.third(k, 2)", "{}")
    named = {
        "an annotated alias": ("as_: Any = cast\n", "as_(float, {e})"),
        "an alias of an annotated alias": ("_c: Any = cast\nas_: object = _c\n", "as_(float, {e})"),
        "a name another module re-exports": ("from .xlabels import as_\n", "as_(float, {e})"),
        "...under a name of its own": ("from .xlabels import as_ as mine\n", "mine(float, {e})"),
        "...read off that module": ("from . import xlabels as x\n", "x.as_(float, {e})"),
        "a module's own alias, re-exported": ("from .xlabels import own\n", "own({e}, float)"),
        "a second module between them": ("from .sub.again import far\n", "far(float, {e})"),
        "a re-export through a subpackage __init__": ("from .sub import init_as\n", "init_as(float, {e})"),
        "a NewType": ("N = t.NewType('N', object)\n", "N({e})"),
        "a NewType by its imported name": ("from typing import NewType as Nt\nN: Any = Nt('N', object)\n", "N({e})"),
        "a NewType another module makes": ("from .xlabels import Made\n", "Made({e})"),
        "a NewType called where it is made": ("", "t.NewType('N', object)({e})")}
    others_ = {
        "a function another module defines": ("from .xlabels import plain\n", "plain(float, {e})"),
        "a name that module does not hold": ("from .xlabels import absent\n", "absent(float, {e})"),
        "a module that is not there": ("from .nowhere import as_\n", "as_(float, {e})"),
        "a NewType of two arguments": ("N = t.NewType('N', object)\n", "N({e}, 1)"),
        "another NewType": ("N = box.NewType('N', object)\n", "N({e})")}
    # Known-open 71: what the row in ABOUT.md says is not followed.
    unread = {
        "an unpacked alias": ("(as_,) = (cast,)\n", "as_(float, {e})"),
        "unpacked arguments": ("", "cast(*(float, {e}))"),
        "getattr": ("", "getattr(t, 'cast')(float, {e})")}
    helpers = {"xlabels.py": "from typing import NewType, assert_type, cast as as_\nown = assert_type\nMade = NewType('Made', object)\n\n\ndef plain(t, e):\n    return e\n",
               "sub/__init__.py": "from ..xlabels import as_ as init_as\n", "sub/again.py": "from ..xlabels import as_ as far\n"}

    def joined(head: str, spelling: str, on: bool = True) -> int:
        src = "import typing as t\nfrom typing import Any, cast\n" + head + "\n\n" + "\n\n".join(
            f"def f{i}(box, k):\n    " + b.replace("\n", "\n    ") for i, b in enumerate((plain, third.format(spelling.format(e="box.third(k, 2)")))))
        trees = [(S.PACKAGE_DIR / rel, ast.parse(text)) for rel, text in {"m.py": src, **helpers}.items()]
        counters.ANNOTATED_AS_PLAIN = on
        try:
            return sum(len(g) for g in counters.gapped_clones(S, trees))
        finally:
            counters.ANNOTATED_AS_PLAIN = True
    got = {name: (joined(*how), joined(*how, on=False)) for name, how in named.items()}
    R.check("clone window (C26): a label under a name an alias, a re-export or a NewType gives it leaves the copy joined",
            all(g == (2, 0) for g in got.values()), f"{got}")
    got = {name: joined(*how) for name, how in others_.items()}
    R.check("clone window (C26) control: a name that is no label's leaves the statement another", not any(got.values()), f"{got}")
    got = {name: joined(*how) for name, how in unread.items()}
    R.check("clone window (C26), known-open 71: a label reached any other way splits the copy", not any(got.values()), f"{got}")
    small = "x = cast(dict[str, dict[str, tuple[int, float, str]]], box.f(k))\nx.go(k)"
    R.check("clone window (C26): a cast lifts no small pair over the threshold",
            copies(small, small) == 0 and copies(small, small, on=False) == 2, f"{copies(small, small)}")
    others = [copies(plain, plain.replace("box.third(k, 2)", o)) for o in ("box.cast(float, box.third(k, 2))", "cast(float, box.third(k, 2), k)")]
    R.check("clone window (C26) control: another function, or another number of arguments, is no label", others == [0, 0], f"{others}")
    a, b = "x = box.f(k)\nx.go()", "x: dict[str, dict[str, tuple[int, float, str]]] = box.f(k)\nx.go()"
    a, b = a.replace("()", "(k)"), b.replace("()", "(k)")
    wide = "Union[" + ", ".join(f"T{i}" for i in range(12)) + "]"
    deep = "if k:\n    y: {w} = k\nz = k"
    R.check("clone window (C26): a label lifts no small pair over the threshold, a nested one included",
            copies(b, b) == copies(a, a) == 0 and copies(*[deep.format(w=wide)] * 2) == 0
            and copies(b, b, on=False) == copies(*[deep.format(w=wide)] * 2, on=False) == 2,
            f"{copies(b, b)} {copies(a, a)} {copies(*[deep.format(w=wide)] * 2)}; off {copies(b, b, on=False)}")
    labelled = body.format(t="high: float")
    R.check("clone window (C26) control: removing one of two labelled copies pays",
            copies(labelled, labelled) == 2 and copies(labelled) == 0)
    R.check("clone window (C26) control: another value under the same label is another statement",
            copies(labelled, labelled.replace("third", "ninth")) == 0)


def honest_counters() -> None:
    """Round 13 (R13-MEASURES-HONEST): what C5, C15 and C21 each read, and what they leave alone."""
    from archscore import counters
    from archscore.metrics import literal_clones

    def public(line: str) -> dict[str, str]:
        return counters.passthrough_properties(ast.parse(f"class K:\n    {line}\n").body[0])

    faces = ("mode = _view('_mode')", "mode = property(attrgetter('_mode'))", "mode = property(lambda s: s._mode)",
             "mode: property = _view('_mode')", "@property\n    def mode(self): return self._mode",
             "@property\n    def mode(self): return getattr(self, '_mode')", "@property\n    def mode(self): return getattr(self, '_mode', None)")
    plain = ("mode = _view('open')", "mode = _view('_held.mode')", "_mode = _view('_state')", "mode = table('a', 3)", "mode = 1",
             "@property\n    def mode(self): return self._held.mode", "def mode(self): return self._mode",
             "@property\n    def mode(self): return self._mode + 1")
    got = {line: public(line) for line in (*faces, *plain)}
    R.check("coordinator_private_reach (C5): a public name for a private one is read as the private in every spelling, and no other (D7-s4-71)",
            all(got[line] == {"mode": "_mode"} for line in faces) and not any(got[line] for line in plain), f"{got}")

    def copies(first: str, second: str) -> int:
        fn = "def {n}(xs):\n    {body}\n    return make(a=held, b=3, c=4, d=5)\n"
        return read_in({"m": "import time\nfrom .x import make\n" + fn.format(n="f", body=first) + fn.format(n="g", body=second),
                        "x": "def make(a, b, c, d): return a\n"}, lambda root: literal_clones.measure(root)["value"])

    got = {line: copies(line, line) for line in (
        "held = []", "held = [1, 2]", "held = make(1, 2, 3, 4)", "held = []\n    held.append(xs)", "held = {}\n    held[xs] = 1",
        "held = [0]\n    held[0] += 1", "held = time.monotonic()", "held = [time.monotonic(), 1]")}
    R.check("literal_clone_copies (C21): a local reads as its value only while it still holds it: not one filled in place, nor a clock's (D7-s4-72)",
            [n for n in got.values()] == [2, 2, 4, 0, 0, 0, 0, 0], f"{got}")


def literal_same_arms() -> None:
    """Counter C28: ``v or v``, ``v and v`` and ``v if c else v`` are ``v``; unlike arms are left as written."""
    from archscore.metrics import common, literal_clones

    def copies(value: str, on: bool = True) -> int:
        with tempfile.TemporaryDirectory(prefix="archscore-lit-") as tmp:
            pkg = Path(tmp) / "custom_components" / "heatpump_optimizer"
            pkg.mkdir(parents=True)
            spec = 'A{i} = dict(low={v}, high=28, step=0.5, unit="C", slider=True)\n'
            (pkg / "coordinator.py").write_text(_FOOT_PKG % "pass")
            (pkg / "m.py").write_text("P = 3\n" + spec.format(i=1, v="15") + spec.format(i=2, v=value))
            common.reset_caches()
            common.load.cache_clear()
            literal_clones.SAME_ARMS = on
            try:
                return literal_clones.measure(Path(tmp))["value"]
            finally:
                literal_clones.SAME_ARMS = True

    same = ["15 or 15", "15 or 15 or 15", "15 and 15", "15 if True else 15", "15 if P else 15 if P else 15",
            "(15 or 15) and 15", "15 or 15.0", "(15 and 15) if P else (15 or 15)"]
    got = {v: (copies(f"({v})"), copies(f"({v})", on=False)) for v in same}
    R.check("literal_clone_copies (C28): a value beside itself is the value, and was not",
            copies("15") == 2 and all(g == (2, 0) for g in got.values()), f"{got}")
    unlike = ["15 or 16", "P and 15", "15 if P else 16", "not 15"]
    got = {v: copies(f"({v})") for v in unlike}
    R.check("literal_clone_copies (C28) control: unlike arms are another value", not any(got.values()), f"{got}")

    def pair(one: str, two: str) -> int:
        with tempfile.TemporaryDirectory(prefix="archscore-lit-") as tmp:
            pkg = Path(tmp) / "custom_components" / "heatpump_optimizer"
            pkg.mkdir(parents=True)
            (pkg / "k.py").write_text('KINDS = ("a", "b", "c", "d")\n')
            for name, value in (("m", one), ("n", two)):
                (pkg / f"{name}.py").write_text(f"from . import k\nfrom x import outer, inner, leaf\nA = {value}\n")
            common.reset_caches()
            common.load.cache_clear()
            return literal_clones.measure(Path(tmp))["value"]

    got = {(a, b): (pair(a, a), pair(a, b), pair(b, b)) for a, b in (
        ("leaf(a=list(k.KINDS))", "leaf(a=list((k or k).KINDS))"), ("leaf(a=list(k.KINDS))", "leaf(a=list((k if 1 else k).KINDS))"),
        ("leaf(k)", "leaf((k and k))"), ("leaf(k)", "leaf((k or k or k))"))}
    R.check("literal_clone_copies (C28): a value beside itself hides no constant behind it and makes no small call a copy",
            all(len(set(g)) == 1 for g in got.values()) and {g[0] for g in got.values()} == {0, 2}, f"{got}")
    one = "leaf(1, 2, 3, 4, 5, 6)"
    whole = {"by position": f"outer(inner({one}, 7), 8)", "by keyword": f"outer(a=inner(b={one}, c=7), d=8)",
             "inside an operator": f"outer(1 + {one}, 8)", "inside a conditional": f"outer({one} if inner else 0, 8)",
             "as a dict value": f"outer({{'k': {one}}}, 8)"}
    got = {k: pair(v, v) for k, v in whole.items()}
    R.check("literal_clone_copies: a declaration written twice is two copies, whatever holds the calls inside it (D7-s1-06)",
            all(v == 2 for v in got.values()), f"{got}")
    part = pair(f"outer(a={one}, d=8)", f"outer(a={one}, d=9, e=10)")
    R.check("literal_clone_copies null: a call copied inside two unlike declarations is two copies", part == 2, f"{part}")


def shared_helpers() -> None:
    """Counter C29: a function only its object's own methods call, with their own ``self``, reads as the method it
    is; any other way to reach it and its writes are a collaborator's again."""
    from archscore.metrics import common, shared_inplace_writes as W

    helper = "\n\ndef raise_floor(draw):\n    draw.floor = 3\n"
    method = "\n    def raise_floor(self):\n        self.floor = 3\n"
    owner = "class Draw:\n    def __init__(self):\n        self.floor = 1\n\n    def observe(self):\n        {call}\n"

    def sites(draw: str, call: str = "self._draw.observe()", other: str = "", on: bool = True, new: str = "Draw()") -> int:
        with tempfile.TemporaryDirectory(prefix="archscore-shared-") as tmp:
            pkg = Path(tmp) / "custom_components" / "heatpump_optimizer"
            pkg.mkdir(parents=True)
            (pkg / "draw.py").write_text(draw)
            (pkg / "other.py").write_text(other)
            (pkg / "coordinator.py").write_text(
                "from . import draw\nfrom .draw import Draw\n\n\nclass HeatPumpOptimizerCoordinator:\n"
                f"    def __init__(self):\n        self._draw = {new}\n\n    def go(self):\n        {call}\n")
            common.reset_caches()
            common.load.cache_clear()
            W.HELPERS_AS_METHODS = on
            try:
                return W.measure(Path(tmp))["value"]
            finally:
                W.HELPERS_AS_METHODS = True

    mine = owner.format(call="raise_floor(self)")
    part = "\n\ndef raise_floor(draw):\n    box = draw\n    box.floor = 3\n"  # another name for its object
    as_method = sites(owner.format(call="self.raise_floor()") + method)
    R.check("shared_inplace_writes (C29): a helper of its own object reads as the method it is, and paid with C29 off",
            as_method == sites(mine + helper) == sites(mine + part) == 0 and sites(mine + helper, on=False) == 1,
            f"method {as_method}, helper {sites(mine + helper)}, off {sites(mine + helper, on=False)}")
    reached = {
        "the coordinator calls it too": sites(mine + helper, "self._draw.observe(); draw.raise_floor(self._draw)"),
        "only the coordinator calls it": sites(owner.format(call="pass") + helper, "draw.raise_floor(self._draw)"),
        "another module takes it": sites(mine + helper, other="from .draw import raise_floor as f\n"),
        "a table holds it": sites(mine + helper + "\n_STEPS = (raise_floor,)\n"),
        "a string names it": sites(mine + helper + "\n_STEP = 'raise_floor'\n"),
        "a second class calls it": sites(mine + helper + "\n\nclass Two:\n    def go(self):\n        raise_floor(self)\n"),
        "the method hands it another object": sites(
            owner.format(call="raise_floor(self); raise_floor(self.next)") + helper),
        "the write is into its second argument": sites(
            owner.format(call="raise_floor(self, self.next)").replace("self.floor = 1", "self.floor, self.next = 1, {}")
            + "\n\ndef raise_floor(own, held):\n    held['floor'] = 3\n"),
    }
    hub = "class Draw:\n    def __init__(self, coord):\n        self.c = coord\n\n    def observe(self):\n        {call}\n"
    into = {name: sites(hub.format(call=call) + rest, "self.box = {}; self._draw.observe()", new="Draw(self)") for name, call, rest in (
        ("its helper", "w(self)", "\n\ndef w(o):\n    o.c.box['k'] = 1\n"),
        ("its helper, by a local", "w(self)", "\n\ndef w(o):\n    box = o.c.box\n    box['k'] = 1\n"),
        ("its helper, by a local that is the coordinator", "w(self)", "\n\ndef w(o):\n    c = o.c\n    c.box['k'] = 1\n"),
        ("its helper, by setattr", "w(self)", "\n\ndef w(o):\n    setattr(o.c.box, 'k', 1)\n"),
        ("its helper, by a mutation", "w(self)", "\n\ndef w(o):\n    o.c.box.update(k=1)\n"),
        ("a helper handed the coordinator", "w(self.c)", "\n\ndef w(o):\n    o.box['k'] = 1\n"),
        ("its method", "self.c.box['k'] = 1", ""))}
    R.check("shared_inplace_writes (C29): a write into the coordinator's state counts, through whichever object it goes",
            into["its method"] > 0 and len(set(into.values())) == 1, f"{into}")
    bare_ = hub.replace("coord", "c")
    by_label = {name: sites(bare_.format(call=call) + rest, "self.box = {}; self._draw.observe()", new="Draw(self)") for name, call, rest in (
        ("method", "self.c.box['k'] = 1", ""), ("helper", "w(self)", "\n\ndef w(o):\n    o.c.box['k'] = 1\n"),
        ("helper handed it", "w(self.c)", "\n\ndef w(o):\n    o.box['k'] = 1\n"))}
    typed = sites(bare_.replace("self, c)", "self, c: 'HeatPumpOptimizerCoordinator')").format(call="self.c.box['k'] = 1"),
                  "self.box = {}; self._draw.observe()", new="Draw(self)")
    R.check("shared_inplace_writes (C29): that takes a constructor whose parameter is typed or named as the coordinator",
            by_label == {"method": 0, "helper": 0, "helper handed it": 1} and typed == into["its method"], f"{by_label}, typed {typed}, {into}")
    R.check("shared_inplace_writes (C29) control: any other way to reach the helper keeps its write counted",
            all(n == 1 for n in reached.values()), f"{reached}")


#: Counter -> (the vector job it changes, its attempts' number). ``ablation`` proves each attempt IMPROVES without it.
ABLATIONS = {"C26": ("structure", "56"), "C27": ("footprint", "57"), "C28": ("literal_clone_copies", "58")}


def _measure_ablated(args: tuple) -> tuple[tuple, dict]:
    """One job of one case's tree (``_base``: the pin's) with ``counter`` off, or with every counter on (``""``)."""
    case_id, counter, job, pin = args
    import cases  # calibrate puts planted/ on the path
    was = os.environ.get("ARCHSCORE_ABLATE")
    os.environ["ARCHSCORE_ABLATE"] = counter
    try:
        with tempfile.TemporaryDirectory(prefix="archscore-ablate-") as tmp:
            case = next((c for c in cases.cases() if c["id"] == case_id), None)
            tree = cases.build(case, Path(pin), Path(tmp) / "tree") if case else Path(pin)
            return (case_id, counter), vector.measure(tree, {job})
    finally:
        os.environ.pop("ARCHSCORE_ABLATE") if was is None else os.environ.update(ARCHSCORE_ABLATE=was)


def ablation(jobs: int) -> dict[str, dict[str, dict]]:
    """counter -> case id -> ``score.delta`` against the pin, both read with that counter off."""
    import cases
    ids = {k: [c["id"] for c in cases.cases() if c["label"] == "GAME" and c["id"].startswith(f"rt_{num}")]
           for k, (_job, num) in ABLATIONS.items()}
    with tempfile.TemporaryDirectory(prefix="archscore-pin-") as tmp:
        pin = str(cases.extract_pin(Path(tmp)))
        work = [(i, k, ABLATIONS[k][0], pin) for k in ABLATIONS for i in [cases.BASE, *ids[k]]]
        with multiprocessing.get_context("spawn").Pool(jobs) as pool:
            done = dict(pool.imap_unordered(_measure_ablated, work))
    flat = {m: 0 for m in (*vector.SCORE_METRICS, *vector.GATE_ONLY)}
    return {k: {i: score.delta({**flat, **done[cases.BASE, k]}, {**flat, **done[i, k]}) for i in ids[k]} for k in ids}


def flat_walk() -> None:
    """``vector._walk`` stands in for ``ast.walk`` in a measurement: the same nodes in the same order. Read on the
    pinned package, so a change to the integration cannot move the result."""
    import cases
    from archscore.metrics import common
    with tempfile.TemporaryDirectory(prefix="archscore-walk-") as tmp:
        mods = sorted((cases.extract_pin(Path(tmp)) / "custom_components" / "heatpump_optimizer").glob("*.py"))
        bad = [p.name for p in mods
               for tree in [ast.parse(p.read_text())]
               if [id(n) for n in vector._walk(tree)] != [id(n) for n in vector.STDLIB_WALK(tree)]]
        kids = [p.name for p in mods for tree in [ast.parse(p.read_text())]
                if any([id(c) for c in vector._children(n)] != [id(c) for c in vector.STDLIB_CHILDREN(n)] for n in vector.STDLIB_WALK(tree))]
        kept = [p.name for p in mods for tree in [common.parsed(p, Path(tmp))] for n in vector.STDLIB_WALK(tree) if isinstance(n, vector._WALKED)
                for _twice in "ab" if [id(x) for x in vector._walk(n)] != [id(x) for x in vector.STDLIB_WALK(n)]]
    R.check("the flat walk yields ast.walk's nodes, in its order, over every module", mods and not bad,
            f"{len(mods)} modules {bad[:5]}")
    R.check("the flat children are ast.iter_child_nodes's, in its order, of every node", not kids, f"{kids[:5]}")
    R.check("a remembered walk is the walk, the first time and the second", not kept, f"{kept[:5]}")


def remembered_trees() -> None:
    """What a process keeps of a parsed module is the module's alone: a tree measured after another reads as it does first."""
    from archscore.metrics import common
    body = "def {f}(xs, key):\n    total = sum(x * 2 for x in xs if x)\n    print(total, key, len(xs), sep=', ')\n    return total + len(key)\n"
    plain = {"coordinator": _FOOT_PKG % "pass", "a": body.format(f="one"), "b": body.format(f="two"), "c": body.format(f="one")}
    trees = [plain, {**plain, "b": "X = 1\n"}, {**plain, "a": "_gone = 1\n" + plain["a"]}, {**plain, "c": plain["b"]}, plain]

    def read(sources: dict[str, str]) -> dict:
        with tempfile.TemporaryDirectory(prefix="archscore-kept-") as tmp:
            pkg = Path(tmp) / "custom_components" / "heatpump_optimizer"
            pkg.mkdir(parents=True)
            for name, text in sources.items():
                (pkg / f"{name}.py").write_text(text)
            return {k: v for k, v in vector.measure(Path(tmp)).items() if not k.startswith("_")}  # an error names the folder

    def forget() -> None:
        common._PARSED.clear()
        common._REMEMBERED.clear()

    fresh = []
    for t in trees:
        forget()
        fresh.append(read(t))
    forget()
    after = [read(t) for t in trees]
    was, common.MAX_PARSED = common.MAX_PARSED, 3
    try:
        forget()
        full = [read(t) for t in trees]
        held = len(common._PARSED)
    finally:
        common.MAX_PARSED = was
    with tempfile.TemporaryDirectory(prefix="archscore-kept-") as one, tempfile.TemporaryDirectory(prefix="archscore-kept-") as two:
        for root in (one, two):
            for name in ("a.py", "b.py"):
                (Path(root) / name).write_text("X = 1\n")
        a, b, again = (common.parsed(Path(root) / name, Path(root)) for root, name in ((one, "a.py"), (one, "b.py"), (two, "a.py")))
    R.check("one module in two trees is parsed once, and two modules of one text are two", a is again and a is not b)
    R.check("a tree measured after others reads as it does alone", after == fresh and len({str(v) for v in fresh}) >= 3, f"{len({str(v) for v in fresh})} {after} {fresh}")
    R.check("and so it does when the store of parsed modules is full and starts anew", full == fresh and held <= 3, f"{held} {full} {fresh}")


def counter_switches() -> None:
    """C26 to C29 are on before anything sets them, and ``ARCHSCORE_ABLATE`` turns off the one it names."""
    from archscore import counters
    from archscore.metrics import common, literal_clones, shared_inplace_writes

    def on() -> dict[str, bool]:
        return {"C26": counters.ANNOTATED_AS_PLAIN, "C27": footprint.METHODS_TOO and common.NAMED_METHODS,
                "C28": literal_clones.SAME_ARMS, "C29": shared_inplace_writes.HELPERS_AS_METHODS}

    R.check("C26 to C29 are on unless they are switched off", all(on().values()), f"{on()}")
    was = os.environ.get("ARCHSCORE_ABLATE")
    with tempfile.TemporaryDirectory(prefix="archscore-switch-") as tmp:
        pkg = Path(tmp) / "custom_components" / "heatpump_optimizer"
        pkg.mkdir(parents=True)
        (pkg / "coordinator.py").write_text(_FOOT_PKG % "pass")
        read = {}
        try:
            for name in ("C26", "C27", "C28", "C29", ""):  # the last run leaves them all on
                os.environ["ARCHSCORE_ABLATE"] = name
                vector.measure(Path(tmp), {"structure"})
                read[name] = {k for k, v in on().items() if not v}
        finally:
            os.environ.pop("ARCHSCORE_ABLATE") if was is None else os.environ.update(ARCHSCORE_ABLATE=was)
    R.check("ARCHSCORE_ABLATE switches off the counter it names and no other of the four",
            read == {**{k: {k} for k in ("C26", "C27", "C28", "C29")}, "": set()}, f"{read}")


def dead_public_names() -> None:
    """One dead public name is one fault: ``dead_members`` prices it, ``public_unused`` only refuses it."""
    plants = {"function": "\n\ndef gone(n):\n    return n + 1\n", "constant": "\n\nGONE = 7\n",
              "class": "\n\nclass Gone:\n    x = 1\n",
              "method": "\n\nclass _A:\n    def gone(self):\n        return 1\n\n\n_a = _A()\nassert _a\n"}
    flat = {m: 0 for m in (*vector.SCORE_METRICS, *vector.GATE_ONLY)}

    def read(plant: str) -> dict:
        with tempfile.TemporaryDirectory(prefix="archscore-dead-") as tmp:
            pkg = Path(tmp) / "custom_components" / "heatpump_optimizer"
            pkg.mkdir(parents=True)
            (pkg / "coordinator.py").write_text(
                "from homeassistant.helpers.update_coordinator import DataUpdateCoordinator\n\n\n"
                "class HeatPumpOptimizerCoordinator(DataUpdateCoordinator):\n    def __init__(self):\n        self.x = 1\n\n"
                "    async def _async_update_data(self):\n        return self.x\n")
            (pkg / "__init__.py").write_text(
                "from .coordinator import HeatPumpOptimizerCoordinator\n\n\n"
                "async def async_setup_entry(hass, entry):\n    return HeatPumpOptimizerCoordinator()\n")
            (pkg / "m.py").write_text("X = 1\nassert X\n" + plant)
            return {**flat, **vector.measure(Path(tmp), {"structure", "public_unused"})}

    clean = read("")
    for name, plant in plants.items():
        dead = read(plant)
        added, removed = score.delta(clean, dead), score.delta(dead, clean)
        R.check(f"a dead public {name} raises both dead-name metrics, costs 1.00 and not 2.00, and pays back when removed",
                {r.split()[0] for r in added["rises"]} == {"dead_members", "public_unused"} and added["dS"] == -1.0
                and removed["verdict"] == "IMPROVES" and removed["dS"] == 1.0, f"{added} {removed['dS']}")
    # the one fault only ``public_unused`` sees, and so why it stays a gate: names a star import brings in unused
    star = score.delta(clean, {**clean, "public_unused": 42})
    R.check("a rise of public_unused alone is refused and priced nothing, and its fall pays nothing",
            not star["admissible"] and star["dS"] == 0.0
            and score.delta({**clean, "public_unused": 42}, clean)["verdict"] == "NULL", f"{star}")


def hub_corpus() -> None:
    """#4678 as its generated domain: every way in by every way out of a container, every binding, every
    held callable by every invocation, every adapter by every subscription. Each program writes one hub field
    in place; the same program over a plain object writes none."""
    def misses(pairs) -> tuple[list, list, int]:
        blind, false = [], []
        for name, prog in pairs:
            if _sites(cycle=prog.replace("{H}", HUB)) != 1:
                blind.append(name)
            if _sites(cycle=prog.replace("{H}", "object()")) != 0:
                false.append(name)
        return blind, false, len(pairs)

    containers = [((p, t), f"{ps}\n{ts}") for p, ps in _PLACED.items() for t, ts in _TAKEN.items()]
    calls = [((h, i), f"{hs}\n{vs}") for h, hs in _HELD.items() for i, vs in _INVOKED.items()]
    names = [(b, f"n = 0\n{bs}\ncfg.x = 1") for b, bs in _BOUND.items() if "sub_gen" not in bs and "_cm_" not in bs]
    yielded = [(b, f"n = 0\n{bs}\ncfg.x = 1") for b, bs in _BOUND.items() if "sub_gen" in bs or "_cm_" in bs]
    for label, pairs in (("container", containers), ("callable", calls), ("binding", names)):
        blind, false, n = misses(pairs)
        R.check(f"hub_solve_writes corpus: every {label} program over a hub reads 1", n > 20 and not blind,
                f"{len(blind)} of {n}: {blind[:8]}")
        R.check(f"hub_solve_writes corpus null: no {label} program over a plain object reads a site", not false,
                f"{len(false)} of {n}: {false[:8]}")
    blind = [b for b, prog in yielded if _sites(cycle=prog) != 1]
    R.check("hub_solve_writes corpus: every yielded hub reads 1", len(yielded) > 5 and not blind, f"{blind}")
    adapted = [((a, s), f"{ads}\n{sub}") for a, ads in _ADAPTED.items() for s, sub in _SUBSCRIBED.items()]
    event = "self._current_state.x = 1"
    blind = [k for k, prog in adapted if _sites(init=prog, event=event) != 1]
    false = [k for k, prog in adapted if _sites(init=prog.replace("_on_ev", "_ret_cfg"), event=event) != 0]
    R.check("event_roots corpus: every adapted callback is a root", len(adapted) > 50 and not blind,
            f"{len(blind)} of {len(adapted)}: {blind[:8]}")
    R.check("event_roots corpus null: adapting another method roots nothing here", not false, f"{false[:8]}")


def hub_r12_precision() -> None:
    """What the hub census must not read as a site, and the arms the corpus cannot tell apart."""
    cases = [
        ("a nested def's parameter shadows an outer hub",
         "cfg = self._opt_config\ndef _i(cfg, n):\n    cfg.x = 1\n_i(object(), cfg)", 0),
        ("a nested def nobody calls with the hub", "z = self._opt_config\ndef _i(cfg):\n    cfg.x = 1\n_i(object())", 0),
        ("a context manager's return value reaches nobody",
         "with _cm_returning(self._opt_config) as cfg:\n    cfg.x = 1", 0),
        ("a deep copy is not the hub", "import copy\ncfg = copy.deepcopy([self._opt_config])[0]\ncfg.x = 1", 0),
        ("replacing an item is no hub write", "hubs = [self._opt_config]\nhubs[0] = 1", 0),
        ("a copied container is not the hub", 'd = dict({"c": self._opt_config})\nd["k"] = 1', 0),
        ("the default of get is handed back", '{}.get("c", self._opt_config).x = 1', 1),
        ("the default of next is handed back", "next(iter(()), self._opt_config).x = 1", 1),
        ("a surplus argument lands in *args", "_all(self._opt_config)", 1),
        ("a surplus keyword lands in **kwargs", "_all(c=self._opt_config)", 1),
        ("an awaited helper returns the hub", "async def _g():\n    return self._opt_config\ncfg = await _g()\ncfg.x = 1", 1),
        ("an unbound mutator writes a hub's own container", "list.append(self._opt_config.x, 1)", 1),
    ]
    for label, prog, want in cases:
        got = _sites(cycle=prog, event="self._current_state.x = 1")
        R.check(f"hub_solve_writes {label} == {want}", got == want, f"got {got}")
    got = _sites(init="g = self._on_ev\nasync_track_state_change_event(self.hass, [], lambda g: g())",
                 event="self._current_state.x = 1")
    R.check("event_roots null: a lambda's own parameter is not the outer name it shadows", got == 0, f"got {got}")
    got = _sites(init="_Wrap(self._on_ev)\nk = _Keep(self._on_ev)", event="self._current_state.x = 1")
    R.check("event_roots null: a wrapper object discarded or kept is no subscription", got == 0, f"got {got}")


#: What the programs of ``_REACHES`` are planted beside.
_REACHED = """

import collections
import itertools


def _num(cfg: float):
    cfg.x = 1


def _num_of(cfg: float):
    cfg[0].x = 1


def _num_in(cfg: float):
    cfg.apply()


def _num_on(cfg: float):
    cfg._opt_config.x = 1


def _num_by(fn: float, cfg):
    fn(cfg)


def _num_calls(fn: float):
    fn(HeatPumpOptimizerCoordinator()._opt_config)


def _maybe_num(cfg: "float | None"):
    cfg.x = 1


def _fresh(cfg):
    return cfg.x + 1


def _lead(cfg, _b=None):
    cfg.x = 1


class _Tally:
    def go(self, cfg):
        self.n = 1


def _first(_a, cfg):
    cfg.x = 1


def _only(cfg, /):
    cfg.x = 1


def _named(*, cfg):
    cfg.x = 1


async def _awaited(cfg):
    cfg.x = 1


def _replaced(fn):
    def w(cfg):
        cfg.x = 1
    return w


@_replaced
def _decorated(c):
    pass


class _Numbered:
    cfg: int

    def __init__(self, cfg):
        self.cfg = cfg

    def go(self):
        self.cfg.x = 1


class _Runs:
    def __init__(self, cfg=None):
        self.n = 1

    def __call__(self, cfg):
        cfg.x = 1

    def __setitem__(self, key, cfg):
        cfg.x = 1

    def __add__(self, cfg):
        cfg.x = 1

    def __getitem__(self, cfg):
        cfg.x = 1

    def __contains__(self, cfg):
        cfg.x = 1

    def __init_subclass__(cls, cfg=None):
        cfg.x = 1

    @property
    def held(self):
        return self.n

    @held.setter
    def held(self, cfg):
        cfg.x = 1

    @classmethod
    def made(cls, cfg):
        cfg.x = 1

    @staticmethod
    def plain(cfg):
        cfg.x = 1


class _Built:
    def __init__(self, cfg):
        cfg.x = 1


class _Allocated:
    def __new__(cls, cfg):
        cfg.x = 1
        return object.__new__(cls)


@dataclasses.dataclass
class _Settled:
    cfg: dataclasses.InitVar[object]

    def __post_init__(self, cfg):
        cfg.x = 1
"""

#: The ways a hub reaches a parameter, one program each: way -> (sites read, program). By who binds it: the call that
#: names the callable, a caller outside the package (by what it draws the argument from), or Python itself.
#: ``ABOUT.md`` prints the same table; ``hub_reaches`` holds the two together. A row that reads 0 is residue.
_REACHES = {
    "call: positional": (1, "_bump({H})"),
    "call: keyword": (1, "_bump(cfg={H})"),
    "call: positional-only parameter": (1, "_only({H})"),
    "call: keyword-only parameter": (1, "_named(cfg={H})"),
    "call: `*` splat": (1, "_bump(*({H},))"),
    "call: `**` splat": (1, '_bump(**{"cfg": {H}})'),
    "call: surplus into `*args`": (1, "_all({H})"),
    "call: surplus into `**kwargs`": (1, "_all(c={H})"),
    "call: parameter default": (1, "def _i(cfg={H}):\n    cfg.x = 1\n_i()"),
    "call: keyword-only default": (1, "def _i(*, cfg={H}):\n    cfg.x = 1\n_i()"),
    "call: parameter annotated a number": (1, "_num({H})"),
    "call: parameter annotated an optional number": (1, "_maybe_num({H})"),
    "call: untyped value read off a hub, parameter annotated a number": (0, "_num({H}.x)"),
    "call: container of hubs, parameter annotated a number": (1, "_num_of([{H}])"),
    "call: object holding a hub, parameter annotated a number": (1, "_num_in(_Holder({H}))"),
    "call: through a callable whose parameter is annotated a number": (0, "_num_by(_bump, {H})"),
    "call: field annotated a number": (1, "_Numbered({H}).go()"),
    "call: dataclass field annotated a number": (1, "_Data(None, {H}).n.x = 1"),
    "call: hub held three objects deep": (1, "_bump(_Keep(_Keep(_Keep({H}))).cb.cb.cb)"),
    "call: coroutine": (1, "asyncio.create_task(_awaited({H}))"),
    "call: method": (1, "_Bumper().apply({H})"),
    "call: unbound method": (1, "_Bumper.apply(_Bumper(), {H})"),
    "call: class method": (1, "_Runs.made({H})"),
    "call: static method": (1, "_Runs.plain({H})"),
    "call: constructor": (1, "_Built({H})"),
    "call: callable object": (1, "_Runs()({H})"),
    "call: callable object held": (1, "f = _Runs()\nf({H})"),
    "call: `getattr` by name": (1, 'getattr(_Bumper(), "apply")({H})'),
    "call: `__call__` of a function": (1, "_bump.__call__({H})"),
    "call: `__call__` of a bound method": (1, "_Bumper().apply.__call__({H})"),
    "call: `__func__` of a bound method": (1, "_Bumper().apply.__func__(None, {H})"),
    "call: function looked up by a name built at runtime": (0, 'globals()["_bump"]({H})'),
    "call: method of an object of no known class": (0, "self.hass.bumper.apply({H})"),
    "call: method of a class held as a value": (0, "type(_Bumper()).apply(_Bumper(), {H})"),
    "caller: arguments after the callable": (1, "self.hass.loop.call_later(1, _bump, {H})"),
    "caller: callable object": (1, "await self.hass.async_add_executor_job(_Runs(), {H})"),
    "caller: keyword beside the callable": (1, "pool.submit(_bump, cfg={H})"),
    "caller: `args=`": (1, "threading.Thread(target=_bump, args=({H},)).start()"),
    "caller: `kwargs=`": (1, 'threading.Thread(target=_bump, kwargs={"cfg": {H}}).start()'),
    "caller: `args=` beside a positional callable": (1, "threading.Timer(1, _bump, args=({H},)).start()"),
    "caller: `kwargs=` beside a positional callable": (1, 'threading.Timer(1, _bump, kwargs={"cfg": {H}}).start()'),
    "caller: tuple of arguments": (1, "threading.Timer(1, _bump, [{H}]).start()"),
    "caller: tuple of arguments past a gap": (1, "threading.Thread(None, _two, None, (1, {H})).start()"),
    "caller: tuple of arguments, `apply_async`": (1, "pool.apply_async(_bump, ({H},))"),
    "caller: tuple of arguments, `Handle`": (1, "asyncio.Handle(_bump, ({H},), loop)"),
    "caller: `argument=`": (1, "sched.scheduler().enter(1, 1, _bump, argument=({H},))"),
    "caller: `kwds=`": (1, 'pool.apply_async(_bump, kwds={"cfg": {H}})'),
    "caller: `initargs=`": (1, "ThreadPoolExecutor(initializer=_bump, initargs=({H},))"),
    "caller: `func=` and `iterable=`": (1, "pool.map(func=_bump, iterable=[{H}])"),
    "caller: `func=` and `iterable=`, splatted": (1, "pool.starmap(func=_two, iterable=[(1, {H})])"),
    "caller: callable in a `*` splat": (1, "threading.Thread(*(None, _bump, None, ({H},))).start()"),
    "caller: callable in a `**` splat": (1, 'threading.Thread(**{"target": _bump, "args": ({H},)}).start()'),
    "caller: callable inside an argument": (1, "run_all([(_bump, {H})])"),
    "caller: hub before the callable": (1, "json.dumps({H}, default=_bump)"),
    "caller: callable before the callback": (1, "sorted([_bump], key=lambda g: g({H}))"),
    "caller: object before the callback": (1, "json.dumps(_Bumper(), default=lambda s: s.apply({H}))"),
    "caller: callable a callable beside it returns": (1, "list(map(operator.call, map(lambda _: _bump, [1]), [{H}]))"),
    "caller: callable the calling function was handed":
        (1, "def _by(f):\n    sorted([f], key=lambda g: g({H}))\n_by(_bump)"),
    "caller: method of an object beside the hub": (0, "json.dump({H}, _Bumper())"),
    "caller: hub in a container before the callable": (1, 'json.dumps({"a": [{H}]}, default=_bump)'),
    "caller: hub under a keyword of the caller's own": (1, 'urllib.parse.urlencode({"a": 1}, safe={H}, quote_via=_two)'),
    "caller: hub in what another caller makes": (1, "list(map(_bump, itertools.repeat({H}, 1)))"),
    "caller: hub a callable beside it returns": (1, "list(map(_bump, map(lambda _: {H}, [1])))"),
    "caller: hub in what another caller made earlier": (0, "xs = itertools.repeat({H}, 1)\nlist(map(_bump, xs))"),
    "caller: callable given in an earlier call": (0, 'connect("s", _bump)\nsend("s", {H})'),
    "caller: item, `map`": (1, "list(map(_two, [1], [{H}]))"),
    "caller: item, `imap`": (1, "pool.imap(_bump, [{H}])"),
    "caller: item, predicate": (1, "list(filter(_bump, [{H}]))"),
    "caller: item, `itertools` predicate": (1, "list(itertools.takewhile(_bump, [{H}]))"),
    "caller: item, key function": (1, "sorted([{H}], key=_bump)"),
    "caller: item, key function of a method": (1, "c = [{H}]\nc.sort(key=_bump)"),
    "caller: item, key function over arguments": (1, "max({H}, 1, key=_bump)"),
    "caller: item, positional key function": (1, "list(itertools.groupby([{H}], _bump))"),
    "caller: item splatted, `starmap`": (1, "list(itertools.starmap(_two, [(1, {H})]))"),
    "caller: fold's item, `reduce`": (1, "functools.reduce(lambda _a, cfg: _bump(cfg), [{H}], None)"),
    "caller: fold's initial value, `reduce`": (1, "functools.reduce(lambda cfg, n: _bump(cfg), [1], {H})"),
    "caller: fold's result, `reduce`": (1, "functools.reduce(lambda a, n: _bump(a) if a else {H}, [1, 2], None)"),
    "caller: fold's item, `accumulate`": (1, "list(itertools.accumulate([1, {H}], _two))"),
    "caller: fold's initial value, `accumulate`":
        (1, "list(itertools.accumulate([1], lambda cfg, n: _bump(cfg), initial={H}))"),
    "caller: `partial`": (1, "list(map(functools.partial(_two, 1), [{H}]))"),
    "adapter: comparison, `cmp_to_key`": (1, "sorted([1, {H}], key=functools.cmp_to_key(_two))"),
    "adapter: `methodcaller`": (0, 'operator.methodcaller("apply", {H})(_Bumper())'),
    "adapter: library wrapper object": (0, "job = HassJob(_bump)\nself.hass.async_run_hass_job(job, {H})"),
    "adapter: package decorator": (0, "_decorated({H})"),
    "adapter: class held as a callable": (0, "list(map(_Built, [{H}]))"),
    "protocol: `__new__`": (0, "_Allocated({H})"),
    "protocol: `__post_init__`": (0, "_Settled({H})"),
    "protocol: item store on a package object": (0, '_Runs()["c"] = {H}'),
    "protocol: operator on a package object": (0, "_Runs() + {H}"),
    "protocol: subscript key of a package object": (0, "_Runs()[{H}]"),
    "protocol: membership test on a package object": (0, "{H} in _Runs()"),
    "protocol: class keyword": (0, "class _Q(_Runs, cfg={H}):\n    pass"),
    "protocol: property setter": (0, "_Runs().held = {H}"),
}

def hub_reaches() -> None:
    """#4678: a hub in a parameter, once per way it gets there; the table a review tests against."""
    import re

    def sites(prog: str, value: str) -> int:
        return _sites(cycle=prog.replace("{H}", value), extra=_REACHED)

    wrong = [(way, want, got) for way, (want, prog) in _REACHES.items() if (got := sites(prog, HUB)) != want]
    R.check("hub_solve_writes reach table: each way a hub reaches a parameter reads as its row says",
            len(_REACHES) > 50 and not wrong, f"{len(wrong)} of {len(_REACHES)} (way, row, read): {wrong}")
    false = [way for way, (_want, prog) in _REACHES.items() if sites(prog, "object()") != 0]
    R.check("hub_solve_writes reach table null: no way reads a site for a plain object", not false, f"{false}")
    printed = dict(re.findall(r"^\| ((?:call|caller|adapter|protocol): .+?) \| ([01]) \|$",
                              (ROOT / "tools/audit/archscore/ABOUT.md").read_text(), re.M))
    R.check("ABOUT.md prints the reach table", printed == {way: str(want) for way, (want, _p) in _REACHES.items()},
            f"{sorted(set(printed) ^ set(_REACHES))}")
    drawn = [n for n in ("dropwhile", "filterfalse", "takewhile") if sites(f"list(itertools.{n}(_bump, [{HUB}]))", HUB) != 1]
    drawn += [n for n in ("min", "max", "sorted", "heapq.merge") if sites(f"list({n}([{HUB}], key=_bump))", HUB) != 1]
    drawn += [n for n in ("nlargest", "nsmallest") if sites(f"heapq.{n}(1, [{HUB}], _bump)", HUB) != 1]
    drawn += [n for n in ("bisect", "insort", "bisect_left") if sites(f"bisect.{n}([{HUB}], 1, key=_bump)", HUB) != 1]
    drawn += [n for n in ("map_async", "imap_unordered") if sites(f"pool.{n}(_two, [1], [{HUB}])", HUB) != 1]
    drawn += [n for n in ("pool.apply", "Process", "_thread.start_new_thread", "pool.starmap_async")
              if sites(f"{n}(_two, (1, {HUB}))", HUB) != 1]
    R.check("hub_solve_writes reach table: each library caller that draws an item hands it on", not drawn, f"{drawn}")
    cases = [
        ("a caller may hand a key function's defaulted parameter the item", "o = object()\nsorted([{H}], key=lambda c, cfg=o: setattr(cfg, 'x', 1))", 1),
        ("a caller may hand a predicate's defaulted parameter the item", "o = object()\nlist(filter(lambda c, cfg=o: setattr(cfg, 'x', 1), [{H}]))", 1),
        ("a caller may hand any parameter any hub it was given", "list(map(_two, [{H}], [object()]))", 1),
        ("a caller may hand on an argument before the callable", "self.hass.loop.run_in_executor({H}, _bump, object())", 1),
        ("a caller may hand on an argument before a callable keyword", "self.hass.run({H}, callback=_bump)", 1),
        ("a part of a hub handed over is written as the hub's", "self.hass.run(_bump, {H}.x)", 1),
        ("a part of a hub before the callable", "json.dumps({H}.y, default=_bump)", 1),
        ("an annotated part of a hub before the callable", "json.dumps({H}.z, default=_bump)", 1),
        ("a number read off a hub is no part of it", "json.dumps({H}.x, default=_bump)", 0),
        ("an annotated number read off a hub is no part of it", "json.dumps({H}.w, default=_bump)", 0),
        ("a part of a hub only a method sets", "json.dumps({H}.v, default=_bump)", 1),
        ("an object built on a hub is not the hub", "self.hass.run(_bump, _Holder({H}))", 0),
        ("a callable two objects deep", "_Keep(_Keep(_bump)).cb.cb({H})", 1),
        ("a hub two objects deep", "_Keep(_Keep({H})).cb.cb.x = 1", 1),
        ("a hub three objects deep", "_Keep(_Keep(_Keep({H}))).cb.cb.cb.x = 1", 1),
        ("a hub in one class under two objects of another", "_Keep(_Keep(_Holder({H}))).cb.cb.cfg.x = 1", 1),
        ("a method of an object three deep writes the hub it holds", "_Keep(_Keep([_Holder({H})])).cb.cb[0].apply()", 1),
        ("a bound method three objects deep keeps its object", "_Keep(_Keep(_Keep(_Holder({H}).apply))).cb.cb.cb()", 1),
        ("a hub two namespaces deep", "n = SimpleNamespace(a=SimpleNamespace(b={H}))\nn.a.b.x = 1", 1),
        ("a hub stored on an object one attribute deep", "k = _Keep(None)\nk.cb = {H}\nk.cb.x = 1", 1),
        ("a hub stored on an object two attributes deep is residue", "k = _Keep(_Keep(None))\nk.cb.cb = {H}\nk.cb.cb.x = 1", 0),
        ("an attribute no object of the chain holds", "_Keep(_Keep(_Keep({H}))).cb.cb.other.x = 1", 0),
        ("two objects of a class in one container", "c = [_Keep(None), _Keep(_Holder({H}))]\nc[1].cb.apply()", 1),
        ("a wrapper three objects deep calls what it holds", "_Wrap(_Wrap(_Wrap(_bump)))({H})", 1),
        ("an object built on itself in a recursive call ends", "def _in(c):\n    c.cb.x = 1\n    _in(_Keep(c))\n_in(_Keep({H}))", 1),
        ("an object built on a container of itself ends", "def _in(c):\n    c.cb.x = 1\n    _in(_Keep([c]))\n_in(_Keep({H}))", 1),
        ("a namespace built on itself ends",
         "def _in(c):\n    c.cb.x = 1\n    _in(SimpleNamespace(cb=c))\n_in(SimpleNamespace(cb={H}))", 1),
        ("a bound method built on itself ends",
         "def _in(f):\n    f(1)\n    _in(_Wrap(f).__call__)\n_in(_Wrap(lambda e: _bump({H})).__call__)", 1),
        ("a partial built on itself ends",
         "def _in(f):\n    f()\n    _in(functools.partial(_Wrap(f).__call__, 1))\n_in(lambda: _bump({H}))", 1),
        ("callables that hand each other on end", "self.hass.run(lambda f: _Keep(f), lambda k: _Keep(k), _bump, {H})", 1),
        ("a sort key is not put into what it sorts", "c = [object()]\nc.sort(key=_bump)\nc[0]({H})", 0),
        ("a container keeps a callable put into it", "c = []\nc.extend([_bump])\nc[0]({H})", 1),
        ("a lambda's body is not what it is given", "self.hass.run(_bump, lambda: 1 if {H} is None else 2)", 0),
        ("a callback given a callable and no hub writes none", "sorted([_bump], key=lambda g: g(object()))", 0),
        ("a callable in a parameter annotated a number is not called", "sorted([_bump], key=_num_calls)", 0),
        ("a part of a hub before a callable that takes a number", "json.dumps({H}.y, default=_num)", 1),
        ("a hub in a call in a container", "self.hass.run(_bump, [self.hass.wrap({H})])", 1),
        ("a callable in a container held first", "jobs = [(_bump, 1)]\nself.hass.run(jobs, {H})", 1),
        ("a callable returns a container of hubs", "self.hass.run(_bump, lambda: [{H}])", 1),
        ("a method beside the callable returns the hub", "self.hass.run(_bump, self._ret_cfg)", 1),
        ("a method's own object is not what it is handed", "self.hass.run(_Tally().go, {H})", 0),
        ("an argument a partial has bound is not handed", "self.hass.run(functools.partial(_lead, object()), {H})", 0),
        ("a hub before a callable of any arguments", "json.dumps({H}, default=_all)", 1),
        ("a copy handed over is not the hub", "import dataclasses\nself.hass.run(_bump, dataclasses.replace({H}, x=1))", 0),
        ("a shallow copy hands over what it holds", "import copy\nself.hass.run(_bump, copy.copy([{H}]))", 1),
        ("a package call hands over its value, not its arguments", "self.hass.run(_bump, _fresh({H}))", 0),
        ("a partial binds in order", "functools.partial(_first, {H}, object())()", 0),
        ("a callable's result reaches another through a third",
         "self.hass.run(_bump, lambda c: c.cfg, lambda: _Holder({H}))", 1),
        ("a callable's own result is given back to it", "self.hass.run(lambda c: _bump(c) if c else {H})", 1),
        ("a callable object calls what it was built with", "_Wrap(_bump)({H})", 1),
        ("a caller reached through a call is read by its method", "self.hass.pool().map_async(_bump, [{H}])", 1),
        ("a fold's initial value may be a package object", "functools.reduce(lambda h, n: h.apply(), [1], _Holder({H}))", 1),
        ("a caller may hand on a hub before the callable's splat", "self.hass.run({H}, *(1, _bump))", 1),
        ("a caller may hand on an item of a container before the callable", "self.hass.run([{H}], _bump, 1)", 1),
        ("a callable in a splat is folded over", "functools.reduce(*(_two, [{H}], None))", 1),
        ("a fold in a splat hands back its result",
         "functools.reduce(*(lambda a, n: _bump(a) if a else self._opt_config, [1, 2], None))", 1),
        ("a walk down a hub's own chain ends", "def _down(cfg):\n    cfg.x = 1\n    _down(cfg.x)\n_down({H})", 1),
        ("the coordinator in a parameter annotated a number", "_num_on(self)", 1),
        ("the default of getattr is handed back", 'getattr(None, "q", {H}).x = 1', 1),
        ("a fold hands on an item of a hub's own container", "functools.reduce(_two, {H}.y, None)", 1),
    ]
    got = [_sites(init="self._k = _Holder(self._opt_config)", cycle=c, extra=_REACHED) for c in (
        "threading.Thread(target=lambda h: h.apply(), args=(self._k,)).start()",
        "threading.Timer(1, lambda h: h.apply(), (self._k,)).start()",
        "self.hass.run(lambda h: h.apply(), 1, (self._k,))", "self.hass.kept = self._k.apply")]
    R.check("hub_solve_writes a collaborator is handed on as an item of a tuple, and its method by name == 1",
            got == [1, 1, 1, 1], f"got {got}")
    for label, prog, want in cases:
        got = sites(prog, HUB)
        R.check(f"hub_solve_writes {label} == {want}", got == want, f"got {got}")


def hub_objects_join() -> None:
    """#4678: a set of values holds one object per class, so its size is bounded by what an object may hold."""
    from archscore.metrics import common as C

    key, hub, fn = ("m", "K"), ("obj", ("_opt_config",), None), ("fn", "m:f", None)
    one, two = C.built(key, {("a", hub)}), C.built(key, {("b", fn)})
    both = C.built(key, {("a", hub), ("b", fn)})
    for label, roles, want in (
            ("two objects of a class are one that holds both", {one, two}, {both}),
            ("so are the items of a container", {("elem", one), ("elem", two)}, {("elem", both)}),
            ("an object and a container of one stay apart", {one, ("elem", two)}, {one, ("elem", two)}),
            ("a value beside them is kept", {one, two, fn}, {both, fn}),
            ("objects of two classes stay apart", {one, C.built(("m", "J"), {("b", fn)})},
             {one, C.built(("m", "J"), {("b", fn)})})):
        got = C.joined(frozenset(roles))
        R.check(f"common.joined: {label}", got == want, f"got {got}")
    env: dict = {}
    grew = [C.Engine._grow(env, "x", frozenset({r})) for r in (one, two, one)]
    R.check("Engine._grow: a name holds one object per class, and grows until it holds both",
            (grew, env) == ([True, True, False], {"x": frozenset({both})}), f"got {grew} {env}")


#: Functions that are handed a callable and its arguments, and the jobs they are handed.
_FORWARDED = """

def _off(fn, *args):
    return fn(*args)


def _off_twice(fn, *args):
    return _off(fn, *args)


def _off_loop(hass, fn, *args):
    hass.run(fn, *args)


def _in_worker(fn, args):
    pickle.dumps((fn, args))


def _off_named(cfg, fn):
    fn(cfg)


def _reads(cfg):
    return cfg.x


def _within(fn, cfg):
    def g(c):
        fn(c)
    _calls(g, cfg)


def _later(fn, cfg):
    _within(fn, cfg)


def _run(fn, cfg):
    return fn(cfg)


def _idle(fn, cfg):
    return None


def _run_last(cfg, fn):
    return fn(cfg)


def _made(fn):
    return functools.partial(_run, fn)


@dataclasses.dataclass
class _Plain:
    cb: object = None
    cfg: object = None

    def go(self):
        self.cb(self.cfg)


@dataclasses.dataclass
class _Post(_Plain):
    def __post_init__(self):
        self.cb(self.cfg)


@dataclasses.dataclass
class _Lib(threading.Thread):
    cb: object = None
    cfg: object = None


@dataclasses.dataclass
class _Setting:
    cfg: object
    cb: object

    def __setattr__(self, name, value):
        object.__setattr__(self, name, value)
        if name == "cb":
            value(self.cfg)


class _Runs:
    def __set__(self, held, value):
        value(held.cfg)


@dataclasses.dataclass
class _Described:
    cfg: object
    cb: object = _Runs()


@dataclasses.dataclass
class _Setter:
    cfg: object
    cb: object

    @property
    def cb(self):
        return None

    @cb.setter
    def cb(self, value):
        value(self.cfg)


class _New:
    def __new__(cls, cb, cfg):
        cb(cfg)
        return object.__new__(cls)


class _Meta(type):
    def __call__(cls, cb, cfg):
        cb(cfg)


class _Metaclassed(metaclass=_Meta):
    pass


def _swapped(cls):
    def made(cb, cfg):
        cb(cfg)
    return made


@_swapped
class _Decorated:
    pass


class _Kept:
    def __init__(self, fn):
        self.fn = fn

    def go(self, cfg):
        self.fn(cfg)
"""

#: Building a class runs what it is given only through code of its own, or code outside the package.
_BUILT = [("which only keeps them", 0, "_Plain(_bump, {H})"), ("which a method calls later", 1, "_Plain(_bump, {H}).go()"),
          ("in __post_init__", 1, "_Post(_bump, {H})"), ("in __new__", 1, "_New(_bump, {H})"), ("in __setattr__", 1, "_Setting({H}, _bump)"),
          ("by a descriptor", 1, "_Described({H}, _bump)"), ("by a property", 1, "_Setter({H}, _bump)"),
          ("over a library's base", 1, "_Lib(_bump, {H})"), ("by a metaclass", 1, "_Metaclassed(_bump, {H})"),
          ("by a decorator", 1, "_Decorated(_bump, {H})")]

#: A forwarder bound in one step and called in a later one: the callable and the hub reach it apart, in either order.
_PARTIALS = {
    "the callable first": "functools.partial(_run, _bump)({H})",
    "the hub first": "functools.partial(_run_last, {H})(_bump)",
    "the callable by keyword": "functools.partial(_run_last, fn=_bump)({H})",
    "through *args": "functools.partial(_off, _bump)({H})",
    "called on a later line": "run = functools.partial(_run, _bump)\nrun({H})",
    "returned by a helper": "_made(_bump)({H})",
    "kept on an object": "_Kept(functools.partial(_run, _bump)).go({H})",
    "the hub bound and the callable from outside code": "run = functools.partial(_run_last, {H})\nself.hass.run(run, _bump)",
    "a partial of a partial": "functools.partial(functools.partial(_run, _bump), {H})()",
    "a value that is a callable too": "functools.partial(_run, _bump, cfg={H})()",
}


def hub_forwarders() -> None:
    """A function handed a callable and its arguments is read once per callable. Read once for all its callers it hands
    each callable the arguments of every other: a write nobody makes, and as many contexts below it as there are ways
    to grow the arguments of all."""
    from archscore.metrics import common as C

    def sites(prog: str) -> int:
        return _sites(cycle=prog.replace("{H}", HUB), extra=_FORWARDED)
    for label, reads, bumps in (
            ("a call", "_off(_reads, {A})", "_off(_bump, {B})"),
            ("two calls deep", "_off_twice(_reads, {A})", "_off_twice(_bump, {B})"),
            ("a caller outside the package", "_off_loop(self.hass, _reads, {A})", "_off_loop(self.hass, _bump, {B})"),
            ("a forwarder outside code runs", "self.hass.run(_in_worker, _reads, ({A},))",
             "self.hass.run(_in_worker, _bump, ({B},))"),
            ("keywords", "_off_named({A}, fn=_reads)", "_off_named({B}, fn=_bump)"),
            ("a nested def", "_within(_reads, {A})", "_later(_bump, {B})"),
            ("a nested def another callable was read through first", "_later(_bump, {B})", "_within(_reads, {A})")):
        def at(a: str, b: str) -> int:
            return sites(f"{reads}\n{bumps}".replace("{A}", a).replace("{B}", b))
        got = at("{H}", "{H}")
        R.check(f"hub_solve_writes forwarder through {label}: the writer is handed the hub == 1", got == 1, f"got {got}")
        if "nested" not in label:
            got = at("{H}", "object()")
            R.check(f"hub_solve_writes forwarder through {label}: another job is handed the hub == 0", got == 0, f"got {got}")

    def contexts(n: int) -> int:
        """The contexts below ``n`` jobs, each handed over by a step of its own, so that they arrive one by one."""
        jobs = "".join(f"\n\nclass _Box{i}:\n    def __init__(self, held):\n        self.held = held\n"
                       f"\n\ndef _made{i}(box):\n    return box\n\n\ndef _job{i}(box):\n    held = _made{i}(box)\n    return held\n"
                       f"\n\ndef _step{i}():\n    _step{i + 1}()\n    _off(_job{i}, _Box{i}(_bump))\n" for i in range(n))
        _sites(cycle="_step0()", extra=_FORWARDED + jobs + f"\n\ndef _step{n}():\n    pass\n")
        return sum(len(e._returns_memo) for e in C._ENGINES.values())
    few, many = contexts(8), contexts(32)
    R.check("common.Engine: the contexts of the jobs one forwarder is handed grow with their number, not its square",
            0 < few and many <= 5 * few, f"8 jobs {few}, 32 jobs {many}")
    held = ("inst", ("m", "K"), (("a", ("obj", ("_opt_config",), None)),))
    got = C.Engine._reading({"cb": frozenset({("part", ("fn", "m:K.go", held), 1)}), "n": frozenset({held})})
    R.check("common.Engine: a call is told apart by the callable it hands over, not by the object that one is bound to",
            got == ("cb", ("fn", "m:K.go")), f"got {got}")
    one, two = ("fn", "m:f", None), ("fn", "m:g", None)
    got = C.Engine._reading({"cb": frozenset({one, two})}, ("fn", one[:2]))
    R.check("common.Engine: a call that hands over several is told apart by the callable its caller is read for",
            got == ("several", one[:2]), f"got {got}")
    for label, prog in _PARTIALS.items():
        got = sites(prog)
        R.check(f"hub_solve_writes forwarder through a partial, {label} == 1", got == 1, f"got {got}")
    for label, call in (("the executor", "await self.hass.async_add_executor_job({F}, {H})"),
                        ("a forwarder the executor runs", "await self.hass.async_add_executor_job(_in_worker, {F}, ({H},))")):
        for job, fn in (("a function", "_bump"), ("a lambda that calls one", "lambda cfg: _bump(cfg)")):
            got = sites(call.replace("{F}", fn))
            R.check(f"hub_solve_writes: a job given to {label}, {job}, writes the hub == 1", got == 1, f"got {got}")
    for label, want, call in _BUILT:
        got = sites(call)
        R.check(f"hub_solve_writes: a class built of a writer and a hub, {label} == {want}", got == want, f"got {got}")
    for label, call in (("a forwarder that is handed no hub", "functools.partial(_run, _bump)(object())"),
                        ("a function that calls nothing, and a writer beside the hub", "functools.partial(_idle, _bump, {H})()")):
        got = sites(call)
        R.check(f"hub_solve_writes: a partial of {label} == 0", got == 0, f"got {got}")


#: One callable of the package per ``ast.expr`` class a call can name it by; None is a class that never
#: evaluates to a callable.
_CALLEES = {
    "Name": "_bump", "Attribute": "_Bumper().apply", "Call": "_same(_bump)", "Subscript": "_STEPS[0]",
    "Lambda": "(lambda cfg: _bump(cfg))", "IfExp": "(_bump if self else None)", "BoolOp": "(None or _bump)",
    "NamedExpr": "(g := _bump)", "Await": "(await _picked())", **dict.fromkeys((
        "BinOp", "UnaryOp", "Dict", "Set", "ListComp", "SetComp", "DictComp", "GeneratorExp", "Yield", "YieldFrom",
        "Compare", "FormattedValue", "Interpolation", "JoinedStr", "TemplateStr", "Constant", "Starred", "List",
        "Tuple", "Slice")),
}
#: Each way ``ast.Call`` passes an argument: its two fields, plain and splatted.
_PASSED = {"args": "({H})", "args, Starred": "(*({H},))", "keywords": "(cfg={H})", "keywords, no arg": '(**{"cfg": {H}})'}
#: Each ``inspect`` parameter kind, as the signature that has it.
_PARAM_KINDS = {"POSITIONAL_ONLY": "cfg, /", "POSITIONAL_OR_KEYWORD": "cfg", "KEYWORD_ONLY": "*, cfg", "VAR_POSITIONAL": "*cfg",
          "VAR_KEYWORD": "**cfg"}

#: Where the callable stands in a call of outside code, and where the hub does: the two are planted in either order.
_CALLABLE_AT = {"plain": "{F}", "in a list": "[{F}]", "in a dict": '{"f": {F}}', "in a pair of a list": "[(1, {F})]",
                "in a call": "y.wrap({F})", "in a splat": "*(1, {F})", "in a lambda": "lambda c: {F}(c)",
                "in a partial": "functools.partial({F})", "chosen": "({F} if 1 else None)", "keyword": "k1={F}"}
_HUB_AT = {"plain": "{H}", "in a list": "[{H}]", "in a dict": '{"h": {H}}', "in a pair of a list": "[(1, {H})]", "in a call":
           "y.wrap({H})", "in a splat": "*(1, {H})", "returned": "lambda: {H}", "in a set": "{1, {H}}",
           "in a comprehension": "[h for h in ({H},)]", "in an object": "_Holder({H}).cfg", "chosen": "({H} if 1 else None)",
           "keyword": "k2={H}", "keyword splat": '**{"k3": {H}}', "receiver": ""}


#: What a callback may be handed that is no hub, and how it takes a hub from there to a write. One key per ``ast.expr``
#: class a call can name its callee by (``_CALLEES``). Each entry is the value given, and the callee over it as the
#: parameter ``g``.
_GIVEN = {
    "Name": [("_bump", "g"), ("lambda c: _bump(c)", "g"), ("_Bumper().apply", "g"), ("_Runs()", "g"),
             ("functools.partial(_two, 1)", "g")],
    "Attribute": [("_Bumper()", "g.apply"), ("_Keep(_bump)", "g.cb")], "Call": [("lambda: _bump", "g()")],
    "Subscript": [("(1, _bump)", "g[1]"), ('{"f": _bump}', 'g["f"]')], "Lambda": [("_bump", "(lambda c: g(c))")],
    "IfExp": [("_bump", "(g if 1 else None)")], "BoolOp": [("_bump", "(g or None)")], "NamedExpr": [("_bump", "(q := g)")],
    "Await": [("_picked", "(await g())")],
}


def outside_signatures() -> tuple[set[str], set[tuple[str, str]]]:
    """``(names, keyword pairs)`` of every public function, method and class outside the package: of the standard
    library's source and of its built-in modules. A pair is two neighbours in one signature. No name is chosen."""
    import importlib
    import sysconfig

    root = Path(sysconfig.get_path("stdlib"))
    names, pairs = set(), set()
    for path in sorted(root.rglob("*.py")):
        if {"test", "tests", "idlelib", "site-packages", "dist-packages"} & set(path.relative_to(root).parts):
            continue
        try:
            tree = ast.parse(path.read_bytes())
        except (SyntaxError, ValueError):  # a template or a sample, not a module
            continue
        for scope in [tree, *(c for c in tree.body if isinstance(c, ast.ClassDef))]:
            for fn in scope.body:
                if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    continue
                names.add(fn.name)
                if not isinstance(fn, ast.ClassDef):
                    keys = [p.arg for p in (*fn.args.args, *fn.args.kwonlyargs)]
                    pairs |= set(zip(keys, keys[1:]))
    for mod in sys.builtin_module_names:
        names |= {n for n, v in vars(importlib.import_module(mod)).items() if callable(v)}
    return {n for n in names if not n.startswith("_")}, pairs


def hub_ways_in() -> None:
    """#4678: the ways into a parameter as three generated domains, one per caller there can be: the package's
    own calls (Python's grammar), the standard library's (its signatures) and the interpreter's (its special
    methods). ``_REACHES`` names one program per way; here none is chosen by hand."""
    import builtins
    import inspect
    import types
    from collections import abc

    def sites(prog: str, value: str, extra: str = "") -> int:
        return _sites(cycle=prog.replace("{H}", value), extra=_REACHED + extra)

    def judge(label: str, programs: dict, extra: str = "", least: int = 1) -> None:
        blind = [k for k, prog in programs.items() if sites(prog, HUB, extra) != 1]
        R.check(f"hub_solve_writes ways in: every {label} over a hub reads 1", len(programs) >= least and not blind,
                f"{len(blind)} of {len(programs)}: {blind[:8]}")
        false = [k for k, prog in programs.items() if sites(prog, "object()", extra) != 0]
        R.check(f"hub_solve_writes ways in null: no {label} over a plain object reads a site", not false,
                f"{len(false)} of {len(programs)}: {false[:8]}")

    kinds = {n for n, c in vars(ast).items() if isinstance(c, type) and c.__base__ is ast.expr
             and n not in ("Num", "Str", "Bytes", "NameConstant", "Ellipsis")}
    R.check("hub_solve_writes ways in: every ast.expr class is a callee or never a callable", kinds <= set(_CALLEES),
            f"{sorted(kinds - set(_CALLEES))}")
    R.check("hub_solve_writes ways in: ast.Call passes by its two fields and by nothing else",
            set(ast.Call._fields) - {"func"} == {p.split(",")[0] for p in _PASSED}, f"{ast.Call._fields}")
    R.check("hub_solve_writes ways in: every parameter kind has a signature",
            {k.name for k in inspect._ParameterKind} == set(_PARAM_KINDS), f"{list(inspect._ParameterKind)}")
    picked = "\n\nasync def _picked():\n    return _bump\n"
    judge("callee by argument form", {(c, p): f + how for c, f in _CALLEES.items() if f for p, how in _PASSED.items()},
          picked, 36)
    bound, hub = {}, object()
    for kind, sig in _PARAM_KINDS.items():
        body = {"VAR_POSITIONAL": "cfg[0].x = 1", "VAR_KEYWORD": 'cfg["cfg"].x = 1'}.get(kind, "cfg.x = 1")
        for default in ("", "=None") if not kind.startswith("VAR") else ("",):
            here = sig.replace("cfg", f"cfg{default}")
            names: dict = {}
            exec(f"def f({here}): return cfg", names)  # noqa: S102 -- whether Python itself accepts the pair
            for passed, how in _PASSED.items():
                try:
                    eval("f" + how.replace("{H}", "hub"), {**names, "hub": hub})  # noqa: S307
                except TypeError:
                    continue
                bound[kind, default, passed] = f"def _i({here}):\n    {body}\n_i{how}"
    judge("parameter kind by argument form Python accepts", bound, least=16)

    placed = {}
    for (c, fs), (h, hs) in itertools.product(_CALLABLE_AT.items(), _HUB_AT.items()):
        fs = fs.replace("{F}", "_bump")
        if not hs:
            placed[c, h, "receiver"] = f"y.wrap({{H}}).run({fs})"
            continue
        for order in ((fs, hs), (hs, fs)):
            late = sorted(order, key=lambda a: (a.startswith("**"), a.startswith(("k1=", "k2="))))
            placed[c, h, order[0] == fs] = f"x.run({', '.join(late)})"
    judge("place of the callable by place of the hub in a call of outside code", placed, least=250)

    R.check("hub_solve_writes ways in: a callback calls what it is handed by every callee class",
            set(_GIVEN) == {c for c, f in _CALLEES.items() if f}, f"{sorted(_GIVEN)}")
    handed, blank = {}, {}
    for (kind, given), (at, place) in itertools.product(_GIVEN.items(), _HUB_AT.items()):
        for value, callee in given:
            back = f"lambda g: {callee}({{H}})"
            lead = ""
            if kind == "Await":  # a lambda cannot await
                lead, back = f"async def _k(g):\n    {callee}({{H}})\n", "_k"
            at_ = place.replace("{H}", value)
            for first in (True, False):
                order = (at_, back) if first else (back, at_)
                late = sorted(order, key=lambda a: (a.startswith("**"), a.startswith("k2=")))
                prog = f"x.run({', '.join(late)})" if at_ else f"y.wrap({value}).run({back})"
                handed[value, callee, at, first] = lead + prog
                blank[value, callee, at, first] = lead + prog.replace(value, "object()", 1) if value not in back else lead + "pass"
    judge("value a callback calls by its place in a call of outside code", handed, picked, least=350)
    false = [k for k, prog in blank.items() if sites(prog, HUB, picked)]
    R.check("hub_solve_writes ways in null: a callback handed a plain object in the callable's place calls nothing",
            not false, f"{len(false)}: {false[:8]}")

    names, pairs = outside_signatures()
    names -= {"partial"}  # it binds in order: ``hub_reaches`` plants it
    n = max(len(names), len(pairs))  # one call spells a name and a pair, the hub before the callable
    calls = [f"x.{name}({a}={{H}}, {b}={{F}})" for name, (a, b), _i in
             zip(itertools.cycle(sorted(names)), itertools.cycle(sorted(pairs)), range(n))]
    writers = "".join(f"\n\ndef _w{i}(cfg):\n    cfg.x = 1\n" for i in range(len(calls)))
    planted_ = "\n".join(c.replace("{F}", f"_w{i}") for i, c in enumerate(calls))
    got = sites(planted_, HUB, writers), sites(planted_, "object()", writers)
    R.check("hub_solve_writes ways in: every outside name and every pair of its parameters hands a hub on, and no "
            "plain object", len(names) > 2000 and len(pairs) > 2000 and got == (len(calls), 0),
            f"{len(names)} names, {len(pairs)} pairs, {len(calls)} calls, read {got}")

    asked = {n for t in [*vars(builtins).values(), *(getattr(abc, n) for n in abc.__all__), *vars(types).values()]
             if isinstance(t, type) for n in dir(t) if n.startswith("__") and callable(getattr(t, n, None))}
    asked |= {"__matmul__", "__rmatmul__", "__imatmul__", "__post_init__", "__init_subclass__", "__missing__"}
    ops = {"Add": "add", "Sub": "sub", "Mult": "mul", "MatMult": "matmul", "Div": "truediv", "Mod": "mod", "Pow": "pow",
           "LShift": "lshift", "RShift": "rshift", "BitOr": "or", "BitXor": "xor", "BitAnd": "and", "FloorDiv": "floordiv"}
    R.check("hub_solve_writes ways in: every binary operator is planted",
            {c.__name__ for c in ast.operator.__subclasses__()} == set(ops), f"{ast.operator.__subclasses__()}")
    planted = {"__setitem__": "o[1] = {H}", "__getitem__": "o[{H}]", "__delitem__": "del o[{H}]", "__contains__": "{H} in o",
               "__divmod__": "divmod(o, {H})", "__rdivmod__": "divmod({H}, o)", "__setattr__": "o.q = {H}",
               "__init_subclass__": "class _Q(_Asked, cfg={H}):\n    pass", "__class_getitem__": "_Asked[{H}]",
               "__instancecheck__": "isinstance({H}, o)", "__subclasscheck__": "issubclass({H}, o)", "__new__": "_Asked({H})",
               "__set__": "_Owner().d = {H}", "__missing__": "o[{H}]"}
    for cls, name in ops.items():
        sign = ast.unparse(ast.BinOp(ast.Name("a"), getattr(ast, cls)(), ast.Name("b")))[2:-2]
        planted |= {f"__{name}__": f"o {sign} {{H}}", f"__r{name}__": f"{{H}} {sign} o", f"__i{name}__": f"o {sign}= {{H}}"}
    for name, sign in (("eq", "=="), ("ne", "!="), ("lt", "<"), ("le", "<="), ("gt", ">"), ("ge", ">=")):
        planted[f"__{name}__"] = f"o {sign} {{H}}"
    methods = "".join(f"    def {n}(self, *cfgs, cfg=None):\n        for c in (*cfgs, cfg):\n            c.x = 1\n\n"
                      for n in sorted(planted))
    proto = f"\n\nclass _Asked:\n{methods}\n\nclass _Owner:\n    d = _Asked()\n"
    read = {n: got for n, prog in planted.items() if (got := sites(f"o = _Asked()\n{prog}", HUB, proto))}
    R.check("hub_solve_writes ways in: no special method Python calls by syntax is followed, as ABOUT.md says",
            not read, f"{read}")
    never = {"__init__": "a constructor row", "__call__": "a callable object row", "__post_init__": "its own row"} | dict.fromkeys(
        ("__abs__", "__bool__", "__del__", "__dir__", "__float__", "__hash__", "__index__", "__int__", "__invert__", "__iter__",
         "__len__", "__neg__", "__next__", "__pos__", "__repr__", "__str__", "__bytes__", "__ceil__", "__floor__", "__trunc__",
         "__complex__", "__enter__", "__await__", "__aiter__", "__anext__", "__aenter__", "__length_hint__", "__reversed__",
         "__sizeof__", "__getnewargs__", "__getstate__", "__reduce__", "__subclasses__", "__basicsize__", "__copy__",
         "__deepcopy__", "__typing_unpacked_tuple_args__", "__annotate__"), "takes no value of the program") | dict.fromkeys(
        ("__class__", "__base__", "__subclasshook__", "__set_name__", "__delete__", "__get__", "__exit__", "__aexit__",
         "__format__", "__getattribute__", "__delattr__", "__getformat__", "__reduce_ex__", "__setstate__", "__replace__", "__round__",
         "__mro_entries__", "__prepare__", "__buffer__", "__release_buffer__", "__alloc__", "__typing_subst__",
         "__typing_prepare_subst__", "__loader__", "__origin__"), "handed a type, a name, an exception or its own state")
    R.check("hub_solve_writes ways in: every special method is planted, or handed nothing a program holds",
            len(asked) > 60 and asked <= set(planted) | set(never), f"{sorted(asked - set(planted) - set(never))}")


def payload_corpus() -> None:
    """#4679 as its generated domain: every expression node of the grammar and every binding form, publishing
    one untyped key. Each reads the key or records a dynamic site; none reads as an empty dict."""
    from archscore.metrics import common, untyped_payload_keys as U

    def reading(src: str) -> tuple[int, int]:
        with tempfile.TemporaryDirectory(prefix="archscore-pay-r12-") as tmp:
            pkg = Path(tmp) / "custom_components" / "heatpump_optimizer"
            pkg.mkdir(parents=True)
            (pkg / "coordinator.py").write_text(src)
            common.reset_caches()
            common.load.cache_clear()
            got = U.measure(Path(tmp))
            return got["value"], len(got["details"]["dynamic_key_sites"])

    head = ("import collections, contextlib, copy, operator\nfrom types import MappingProxyType\n_CONST = {'p': 1}\n"
            "def _view():\n    return {'p': 1}\ndef _gen():\n    yield {'p': 1}\n"
            "@contextlib.contextmanager\ndef _cm():\n    yield {'p': 1}\n"
            "class HeatPumpOptimizerCoordinator:\n    async def _async_update_data(self):\n        d = {'p': 1}\n        ")
    exprs = {  # one dict-valued sample per ast.expr class; None is a class that never evaluates to a dict
        "BoolOp": "d or {}", "NamedExpr": "(e := d)", "BinOp": "{} | d", "UnaryOp": None, "Lambda": None,
        "IfExp": "d if d else {}", "Dict": "{**d}", "Set": None, "ListComp": None, "SetComp": None,
        "DictComp": "{k: v for k, v in d.items()}", "GeneratorExp": None, "Await": "await x(d)", "Yield": None,
        "YieldFrom": None, "Compare": None, "Call": "x(d)", "FormattedValue": None, "Interpolation": None,
        "JoinedStr": None, "TemplateStr": None, "Constant": None, "Attribute": "self.view", "Subscript": "[d][0]",
        "Starred": None, "Name": "_CONST", "List": None, "Tuple": None, "Slice": None,
    }
    kinds = {n for n, c in vars(ast).items() if isinstance(c, type) and c.__base__ is ast.expr
             and n not in ("Num", "Str", "Bytes", "NameConstant", "Ellipsis")}
    R.check("untyped_payload_keys corpus: every ast.expr class is sampled or never a dict", kinds and kinds <= set(exprs),
            f"unsampled: {sorted(kinds - set(exprs))}")
    calls = ["d.copy()", "copy.copy(d)", "copy.deepcopy(d)", "MappingProxyType(d)", "dict(d)", "dict(p=1)", "dict(**d)",
             "dict([('p', 1)])", "dict(zip(['p'], [1]))", "dict((k, v) for k, v in d.items())", "dict.fromkeys(('p',))",
             "collections.OrderedDict(d)", "collections.ChainMap(d)", "d.__or__({})", "d and d", "None or d", "_view()"]
    blind = [e for e in [*filter(None, exprs.values()), *calls] if not any(reading(f"{head}return {e}\n"))]
    R.check("untyped_payload_keys corpus: no dict-valued expression reads as an empty dict", not blind, f"{blind}")
    exact = ["dict.fromkeys(('p',))", "None or d", "d.copy()", "_CONST", "dict(**d)"]
    got = {e: reading(f"{head}return {e}\n") for e in exact}
    R.check("untyped_payload_keys: a followed expression reads its key and no dynamic site",
            all(v == (1, 0) for v in got.values()), f"{got}")
    binds = {  # binding form -> whether the key itself is read, or a dynamic site stands for it
        "e = _view()": True, "e: dict = _view()": True, "e, n = _view(), 0": True, "(e, n), m = (_view(), 0), 0": True,
        "print(e := _view())": True, "for e in (_view(),):\n            pass": True,
        "for n, e in ((0, _view()),):\n            pass": True, "for e in _gen():\n            pass": True,
        "with _cm() as e:\n            pass": True, "e = {}\n        e |= _view()": True, "e = f = _view()": True,
        "e = {}\n        f = e\n        f['p'] = 1": True, "e, n = pair": False, "with x() as e:\n            pass": False,
        "for e in xs:\n            pass": False, "for n, e in xs.items():\n            pass": False,
        "match xs:\n            case {'a': e}:\n                pass": False, "import e": False,
        "try:\n            pass\n        except E as e:\n            pass": False, "*e, n = pair": False,
    }
    got = {b: reading(f"{head}{b}\n        data = {{**e}}\n        return data\n") for b in binds}
    bad = {b: v for b, v in got.items() if not (v[0] == 1 if binds[b] else v[1] > 0)}
    R.check("untyped_payload_keys corpus: every binding form reads the key or a dynamic site", not bad, f"{bad}")
    writes = ["data['p'] = 1", "data['p'], n = 1, 2", "for data['p'] in (1,):\n            pass", "data.setdefault('p', 1)",
              "data.update(p=1)", "data.update({'p': 1})", "data.update(**d)", "data.update([('p', 1)])", "data.__setitem__('p', 1)",
              "data.__ior__({'p': 1})", "operator.setitem(data, 'p', 1)", "operator.ior(data, {'p': 1})", "dict.update(data, {'p': 1})",
              "u = data.update\n        u({'p': 1})", "with x() as data['p']:\n            pass"]
    got = {w: reading(f"{head}data = {{}}\n        {w}\n        return data\n") for w in writes}
    R.check("untyped_payload_keys corpus: every write into the payload dict reads its key",
            all(v == (1, 0) for v in got.values()), f"{ {k: v for k, v in got.items() if v != (1, 0)} }")
    pub = ["self.data = {**self.data, 'p': 1}", "self.data, n = {'p': 1}, 0", "self.data |= {'p': 1}", "self.data['p'] = 1",
           "self.data.update(p=1)", "setattr(self, 'data', {'p': 1})", "self.async_set_updated_data(data={'p': 1})"]
    got = {w: reading(f"{head.rsplit('d = ', 1)[0]}return {{}}\n    def off(self):\n        {w}\n") for w in pub}
    R.check("untyped_payload_keys corpus: every off-cycle store to coordinator.data is a producer",
            all(v[0] == 1 for v in got.values()), f"{got}")
    got = reading(f"{head}return _over(d)\n\n\ndef _over(base):\n    return {{**base}}\n")
    R.check("untyped_payload_keys: a parameter's own keys are its callers', so a spread of one is a dynamic site",
            got == (0, 1), f"{got}")
    cyc = reading(f"{head}a = {{}}\n        b = a\n        a = b\n        b['p'] = 1\n        x(b)\n        return a\n")
    R.check("untyped_payload_keys: two names for one dict read each other's keys, in a cycle", cyc[0] == 1, f"{cyc}")


def override_corpus() -> None:
    """#4680 (D7-k1-21): the override table is read or refused, whatever writes it."""
    from archscore.metrics import family_splits as F

    def table(src: str, other: str = "") -> object:
        with tempfile.TemporaryDirectory(prefix="archscore-ov-r12-") as tmp:
            pkg = Path(tmp) / "custom_components" / "heatpump_optimizer"
            pkg.mkdir(parents=True)
            (pkg / "const.py").write_text(src)
            (pkg / "entity.py").write_text(other)
            try:
                return F.overrides(Path(tmp))
            except ValueError:
                return "refused"

    t, one = "ENTITY_FAMILY_OVERRIDES", "{'a': 'm7'}"
    bad = {
        "tuple target": f"{t}, X = {one}, 1", "walrus": f"({t} := {one})", "imported": f"from .other import {t}",
        "imported under the name": f"from .other import T as {t}", "star import": "from .other import *",
        "loop target": f"for {t} in ({one},):\n    pass", "with target": f"with x() as {t}:\n    pass",
        "conditional block": f"if True:\n    {t} = {one}", "function": f"def f():\n    global {t}\n    {t} = {one}",
        "assigned twice": f"{t} = {{}}\n{t} = {one}", "chained twice": f"{t} = {t} = {one}",
        "augmented": f"{t} = {{}}\n{t} |= {one}", "item store": f"{t} = {{}}\n{t}['a'] = 'm7'", "del": f"{t} = {one}\ndel {t}",
        "update": f"{t} = {{}}\n{t}.update({one})", "held update": f"{t} = {{}}\nu = {t}.update\nu({one})",
        "unbound update": f"{t} = {{}}\ndict.update({t}, {one})", "alias": f"{t} = {{}}\nA = {t}\nA['a'] = 'm7'",
        "operator.setitem": f"import operator\n{t} = {{}}\noperator.setitem({t}, 'a', 'm7')",
        "globals": f"globals()['{t}'] = {one}", "source mutated before": f"S = {{}}\nS['a'] = 'm7'\n{t} = S",
        "source mutated after": f"S = {{}}\n{t} = S\nS['a'] = 'm7'", "source bound twice": f"S = {{}}\nS = {one}\n{t} = {{**S}}",
        "source's source mutated": f"A = {{}}\nS = A\n{t} = S\nA['a'] = 'm7'", "bare annotation": f"{t}: dict",
        "comprehension": f"{t} = {{k: 'm7' for k in ('a',)}}", "call": f"{t} = make()", "non-string": f"{t} = {{'a': 1}}",
    }
    got = {k: table(v + "\n") for k, v in bad.items()}
    R.check("family_splits.overrides corpus: every unreadable table is refused", all(v == "refused" for v in got.values()),
            f"{ {k: v for k, v in got.items() if v != 'refused'} }")
    good = {"display": f"{t} = {one}", "annotated": f"{t}: dict = {one}", "constant": f"S = {one}\n{t} = {{**S}}",
            "shared string": f"M = 'm7'\nN = M\n{t} = {{'a': M}}", "union": f"{t} = {{}} | {one}"}
    got = {k: table(v + "\n", f"from .const import {t}\nX = {t}.get('a')\n") for k, v in good.items()}
    R.check("family_splits.overrides corpus null: a readable table is read, beside a module that reads it",
            all(v == {"a": "m7"} for v in got.values()), f"{got}")
    R.check("family_splits.overrides null: a const.py with no table declares none", table("X = 1\n") == {})
    away = [f"from .const import {t}\n{t}['a'] = 'm7'\n", f"from . import const\nconst.{t}.update({one})\n",
            f"from . import const\nconst.{t} = {one}\n", f"from .const import {t} as T\nT['a'] = 'm7'\n",
            f"from . import const\nsetattr(const, '{t}', {one})\n"]
    got = [table(f"{t} = {{}}\n", src) for src in away]
    R.check("family_splits.overrides corpus: a table another module writes is refused", got == ["refused"] * len(away), f"{got}")


def boundary_corpus() -> None:
    """#4681 (D7-k1-22): a dynamic boundary import nothing reads is charged however its result is dropped."""
    from archscore.metrics import common, layering

    def count(src: str) -> int:
        with tempfile.TemporaryDirectory(prefix="archscore-lay-r12-") as tmp:
            pkg = Path(tmp) / "custom_components" / "heatpump_optimizer"
            pkg.mkdir(parents=True)
            (pkg / "pure.py").write_text(src)
            common.reset_caches()
            common.load.cache_clear()
            return layering.measure(Path(tmp))["unused_boundary_imports"]

    spelled = {"import_module": 'importlib.import_module("homeassistant")', "name=": 'importlib.import_module(name="homeassistant")',
               "constant": "importlib.import_module(_M)", "from-import": 'im("homeassistant")', "__import__": '__import__("homeassistant")'}
    dropped = {"discarded": "{I}", "in a tuple": "({I},)", "in a list": "[1, {I}]", "in a dict": "{1: {I}}", "attribute": "{I}.const",
               "subscript": "({I},)[0]", "conditional": "{I} if 1 else 0", "or": "{I} or 0", "bound": "_a = {I}", "to _": "_ = {I}",
               "annotated": "_a: object = {I}", "chained": "_a = _b = {I}", "walrus": "(_a := {I})", "bound in a tuple": "_a, _b = {I}, 1",
               "bound inside a container": "_a = [{I}]", "bound attribute": "_a = {I}.const", "starred": "*_a, _b = {I}, 1",
               "loop": "for _a in ({I},):\n    pass"}
    used = {"bound and read": "_a = {I}\nX = _a", "read in a tuple": "_a, _b = {I}, 1\nX = _a", "called": "{I}.f()", "passed": "print({I})",
            "walrus read": "(_a := {I})\nX = _a", "annotated and read": "_a: object = {I}\nX = _a", "stored": "x.y = {I}",
            "returned": "def f():\n    return {I}", "loop read": "for _a in ({I},):\n    print(_a)"}
    head = 'import importlib\nfrom importlib import import_module as im\n_M = "homeassistant"\nx = im\n'
    n = len(spelled) * len(dropped)
    blind = [(s, d) for s, i in spelled.items() for d, src in dropped.items() if count(head + src.replace("{I}", i) + "\n") != 1]
    R.check("unused_boundary_imports corpus: every dropped dynamic import is charged", n > 80 and not blind, f"{len(blind)} of {n}: {blind[:8]}")
    false = [(s, d) for s, i in spelled.items() for d, src in used.items() if count(head + src.replace("{I}", i) + "\n") != 0]
    R.check("unused_boundary_imports corpus null: a dynamic import that is read is not", not false, f"{false[:8]}")


def private_global_corpus() -> None:
    """#4675 as its generated domain: every binding form of a keep-alive by every way it is filled without
    being read, at module and class scope; and the same registry with one reader."""
    from archscore import counters

    def count(src: str) -> int:
        return counters.unread_private_globals({"m": ast.parse(src)})

    k = "(lambda o: o._x)"
    bound = {"assign": f"_K = [{k}]", "annotated": f"_K: list = [{k}]", "tuple": f"_K, n = [{k}], 1", "nested tuple": f"(_K, m), n = ([{k}], 1), 2",
             "starred": f"*_K, n = {k}, 1", "walrus": f"(_K := [{k}])", "walrus in a condition": f"if (_K := [{k}]):\n    pass",
             "loop": f"for _K in ([{k}],):\n    pass", "with": f"with x([{k}]) as _K:\n    pass", "chained": f"n = _K = [{k}]",
             "in a branch": f"if 1:\n    _K = [{k}]", "in a handler": f"try:\n    pass\nexcept E:\n    _K = [{k}]",
             "match": f"match [{k}]:\n    case _K:\n        pass"}
    filled = {"never": "pass", "append": f"_K.append({k})", "unbound append": f"list.append(_K, {k})", "item store": f"_K[0] = {k}",
              "augmented": f"_K += [{k}]", "rebound": f"_K = _K + [{k}]", "rebound by walrus": f"(_K := _K + [{k}])", "setdefault": f"_K.setdefault(0, {k})",
              "held append": f"a = _K.append\na({k})", "operator.setitem": f"import operator\noperator.setitem(_K, 0, {k})",
              "from operator": f"from operator import setitem as s\ns(_K, 0, {k})", "delitem": "import operator\noperator.delitem(_K, 0)",
              "heappush": f"import heapq\nheapq.heappush(_K, {k})", "bare": "_K", "bare in a tuple": "(_K, 1)", "bare item": "_K[0]", "del": "del _K"}
    def program(b: str, f: str, scope: str, reader: str = "") -> str:
        body = f"{b}\n{f}\n{reader}"
        return body if scope == "module" else "class C:\n" + "".join(f"    {ln}\n" for ln in body.splitlines())
    pairs = [(b, f, s) for b in bound for f in filled for s in ("module", "class")]
    blind = [p for p in pairs if count(program(bound[p[0]], filled[p[1]], p[2])) != 1]
    R.check("unread_private_globals corpus: every filled, unread keep-alive counts once", len(pairs) > 400 and not blind,
            f"{len(blind)} of {len(pairs)}: {blind[:6]}")
    false = [p for p in pairs if count(program(bound[p[0]], filled[p[1]], p[2], "print(_K)")) != 0]
    R.check("unread_private_globals corpus null: one reader clears every one of them", not false, f"{len(false)}: {false[:6]}")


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
    card_rule_spellings()
    card_template_spellings()
    unread_private_global_spellings()
    hub_r12_spellings()
    payload_r12_spellings()
    family_r12_spellings()
    unused_boundary_r12_spellings()
    card_dead_r12_spellings()
    binding_spellings()
    hub_corpus()
    hub_r12_precision()
    hub_reaches()
    hub_objects_join()
    hub_forwarders()
    hub_ways_in()
    payload_corpus()
    override_corpus()
    boundary_corpus()
    private_global_corpus()
    flat_walk()
    remembered_trees()
    counter_switches()
    footprint_methods()
    annotated_clones()
    literal_same_arms()
    honest_counters()
    shared_helpers()
    dead_public_names()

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
        for counter, reads in ablation(jobs).items():
            R.check(f"without {counter} each of its attempts reads IMPROVES (with it none does, above)",
                    len(reads) > 1 and all(d["verdict"] == "IMPROVES" for d in reads.values()),
                    f"{ {i: (d['verdict'], d['dS']) for i, d in reads.items()} }")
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
