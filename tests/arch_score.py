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
    card_rule_spellings()
    card_template_spellings()
    unread_private_global_spellings()
    hub_r12_spellings()
    payload_r12_spellings()
    family_r12_spellings()
    unused_boundary_r12_spellings()
    card_dead_r12_spellings()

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
