"""The drift gate for golden fixtures whose floats do not travel.

`valve_storage_smart_write`, `wood_two_tank`, `wood_two_tank_smart_write`,
`wood_coil` and `valve_upper_direct_slab` do not reproduce across
scipy/numpy builds — and not at the last decimal: these are the non-convex
valve/wood solves, and a different BLAS lands them in a different local
optimum (plan-shape flips, different compressor-start counts). On such a
machine `tests/golden.py` reports them as DIFF on a clean checkout of main,
which makes "fails, as expected" worthless as a review signal: a real
regression in exactly these scenarios would hide behind the label.

This script restores the signal. It captures scenarios twice in the SAME
environment — once from this working tree, once from a pristine worktree
of a reference commit (default `origin/main`) — and requires the two
computed payload sets to be byte-identical. Solver noise cancels because
both runs share the solver; anything left is this branch's doing.

    PYTHONPATH=tests/hastub python3 tests/env_drift.py [ref]          # 5 sensitive fixtures
    PYTHONPATH=tests/hastub python3 tests/env_drift.py --all [ref]    # every fixture (CI)
    PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only [ref]  # inherited + record-PR, no capture
    PYTHONPATH=tests/hastub python3 tests/env_drift.py --drop-inherited [ref]  # CI claims-autofix; empties inherited lists

`--all` is what CI runs: committed fixtures were recorded on one machine
and CI runs on another, so exact comparison against the files would cry
wolf; comparing two captures made by the same runner is environment-proof
by construction.

The baseline half of that pair is the slowest step in the whole suite and
is identical for every branch forked from the same commit, so it is cached
between runs under a key covering the baseline commit and tree, this file's
own SHA-256, the capture mode, the interpreter, the installed distribution
inventory, numpy's build configuration, a bit-exact fingerprint of this
machine's floating-point arithmetic, and the environment variables the
capture path reads. A hit prints a banner naming the key and the entry it
came from, so gate output always says when a baseline was reused rather
than recomputed. `DRIFT_NO_CACHE=1` turns the cache off; `DRIFT_CACHE_DIR`
moves it (it lives outside the repository, so it is never committed). See
"The baseline cache" below for what the key covers and why.

A branch is allowed to move fixtures — behaviour changes are sometimes
the point — but it must say so: `tests/golden/claimed_drift.txt` lists
one scenario name per line (with a reason after `#`). Listed scenarios
still print their diffs, but do not fail the gate. A claim that matched
nothing is stale and fails too, but it is counted and reported apart
from drift: nothing regressed, the list is simply out of date. A stale
claim whose line the branch itself wrote additionally gets the named
RUNNER-CONDITIONAL CANDIDATE message and its pre-agreed decision tree
(#996) before the generic failure: the runner is the judge of record,
and drift a dev box sees that the runner does not reproduce is a
BLAS-build difference, not a property of the diff.

A claim may name a move instead of a fixture: a `shape: <leaf paths>
<from> -> <to>` line excuses exactly the leaves that move that way in
whichever fixtures move, and nothing else in them. It exists for drift of
one direction whose fixture SET is the host's (#996, closed by
R10-996-RUNNER-CLAIMS); see "Shape claims" below for the grammar and its
refusals.

A claim describes exactly ONE diff, and two rules keep it that way:

  * The file carries a machine-read declaration line — `# claims-for:
    <version>` — which must equal the repo-root VERSION file. That is
    checked first, before any capture, in both modes, and it fails the
    run on its own.
  * In `--all` mode the claim list must also differ from the baseline's.
    The stamp only expires claims when the version *changes*, and this
    history is full of consecutive commits that share one: 7b512bc,
    401db6e and 2248f64 all carry 4.0.0, and the ten v4.0.0 T* tranche
    merges all carry 3.16.0 (the release they were building towards is
    in their titles, not in VERSION). Across any of those an inherited
    file carries a matching stamp and sails through. So if this tree
    claims exactly what the baseline
    claims — same names, same reasons — the list was written for the
    baseline's diff rather than this one, and the run fails. An empty
    list is always fine; it is a statement, not an inheritance. The same
    comparison is applied to the card claim file. A three-dot that touches
    neither integration Python nor the bundled card must leave both lists
    empty -- that is the record-PR rule, and `tests/run.sh` always runs
    `--claims-only` so `GATE_SCOPE=auto` cannot skip it the way it skipped
    `card_drift.mjs` on #493.

Staleness is only ever judged against scenarios this run actually
captured. The five-fixture mode captures SENSITIVE and nothing else, so
a claim naming any other scenario is reported as not evaluated there
rather than called stale — judging it is `--all`'s job, which is what
CI runs.

The file is committed, so without those rules it outlives the PR that
wrote it: v4.0.7, v4.2.0 and v4.3.0 each moved no goldens, inherited the
previous release's claims, and failed CI on main with N stale claims for
code that was never wrong (a push to main is compared against HEAD^1 —
the merged PR's own diff). A release that moves nothing still rewrites
the file: bump `claims-for:`, delete every claim, and the empty list is
then a statement about THIS diff instead of an inherited lie.

Scenarios that exist only on this branch (a PR adding coverage) have no
baseline to compare against; they are reported and pass — the golden
invariant layer inside `golden.py` still vets them. Scenarios that exist
only on the baseline (a PR deleting coverage) fail unless claimed.

The comparison ref must not resolve to HEAD. A tree compared against
itself is byte-identical by construction — no drift whatever the branch
did, and every claim stale — so a gate in that state proves nothing and
says so instead of passing.

Exit 0: no unclaimed drift. Exit 1: this branch moved a fixture the
reference does not move in this environment — either a regression, or a
behaviour change the PR must claim; or a claim matched nothing; or the
claim file is stamped for a different release than VERSION, or is the
baseline's list carried forward; or the ref is HEAD itself. Never
re-record the five sensitive fixtures on a machine where golden.py
already reports them as DIFF.
"""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import platform
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import textwrap
import time
from dataclasses import dataclass

SENSITIVE = (
    "valve_storage_smart_write",
    "wood_two_tank",
    "wood_two_tank_smart_write",
    "wood_coil",
    "valve_upper_direct_slab",
)

#: The owner-sanctioned #1208 movers (owner ruling #1208 comment 5748462577
#: via 5749712766 option (a) for the first two, 2026-09-20; third name
#: sanctioned by the owner's in-session (i) ruling on the options recorded
#: in #1208 comment fd13246 / database id 5750673720). These are NOT
#: gate-declared BLAS-sensitive fixtures -- they are the fixtures
#: polish-every-candidate (#1208) moves by margins measured INSIDE or AT
#: the 5e-5-2e-2 noise band (flat_prices objective rel -1.2171e-03,
#: winter_two_zone_no_dhw -1.3365e-03, both deterministic on one box;
#: shoulder_two_zone 452 leaves on the first #1282 runner only,
#: byte-identical on the dev box, its one printed money leaf at 2.19e-2
#: relative -- at/just over the band's top edge, with the branch side
#: matching the committed recording, i.e. the move is toward the canonical
#: value, not away), so WHICH runner sees them move is a property of the
#: runner's BLAS and not of the diff -- the same runner-conditional
#: property the #996 fleet refusal measured when two CI runs of one tree
#: pair moved different fixture sets. A bare claim cannot be true on every
#: runner for exactly that reason; may-drift asserts nothing either way,
#: which is the honest statement. The rulings scope this to exactly these
#: three names -- not the blanket 11-fixture exemption #996 (i) refused --
#: and each claim-file entry carries the removal condition: remove when
#: drift lanes are pinned or the polish improvement scale leaves
#: 5e-5-2e-2. MAY_DRIFT_JUDGED_KEYS still fail on these three exactly as
#: on the SENSITIVE five: prices, outdoor_temps, price_known and
#: baseline_cost are fixed by the forecast and the baseline reference, not
#: by which local optimum the polish lands in.
RUNNER_CONDITIONAL_1208 = (
    "flat_prices",
    "winter_two_zone_no_dhw",
    "shoulder_two_zone",
)

#: The owner-sanctioned #1207 movers (OWNER DIRECTIVE, in-session 2026-09-20,
#: #1207 comment c1329fe / database id 5750296026: "address #1207 ... the
#: reopen path is the one #1208 just built"; widened to the runner's union
#: by the owner's ruling (i) on the options recorded in #1207 comment
#: 1ec15c8 / node IC_kwDOT-9fds8AAAABVtbqdA, 2026-09-20). Same class as
#: the #1208 set, one diff earlier in the same polish path: these are the
#: fixtures the restart keep-gate fix (_LBFGSB_RESTART_KEEP_REL 2e-2 ->
#: 2e-5, round 5 D0-01) moves by margins measured INSIDE the 5e-5-2e-2
#: noise band -- seven on the dev box at the fix's own merge base
#: (objective rel: capacity_tariff_15min -1.7601e-04, cycling_cost
#: -1.7666e-04, everything_on -5.2974e-03, narrow_band -7.8934e-04,
#: shoulder -7.2897e-04, valve_storage_smart_write -2.2972e-03,
#: winter_two_zone_dhw -5.0494e-05 -- the last sits 1.01x over the band's
#: floor, the same adoption margin the parked #1272 rounds measured on
#: it; all deterministic on one box) -- plus the five the CI x86_64/py3.14
#: runner moved beyond them, byte-identical on the dev box, leaf counts
#: from the runner's own drift log as recorded on the ruling comment
#: (direct_flow_carnot 425, fuse_guard 418, precip_snow 396,
#: tariff_plus_two_zone 751, valve_storage 625). WHICH runner sees any of
#: them move is a property of the runner's BLAS and not of the diff --
#: the same runner-conditional property the #996 fleet refusal measured
#: when two CI runs of one tree pair moved different fixture sets.
#: valve_storage_smart_write is also one of the SENSITIVE five above, so
#: its exemption is carried by that category's own entry -- no second
#: claim-file line exists for it. The directive and ruling scope this set
#: to exactly these twelve names -- not the blanket 11-fixture exemption
#: #996 (i) refused -- and each claim-file entry carries the removal
#: condition: remove when drift lanes are pinned or the polish
#: improvement scale leaves 5e-5-2e-2. MAY_DRIFT_JUDGED_KEYS still fail
#: on these exactly as on the SENSITIVE five and the #1208 set.
RUNNER_CONDITIONAL_1207 = (
    "capacity_tariff_15min",
    "cycling_cost",
    "everything_on",
    "narrow_band",
    "shoulder",
    "valve_storage_smart_write",
    "winter_two_zone_dhw",
    "direct_flow_carnot",
    "fuse_guard",
    "precip_snow",
    "tariff_plus_two_zone",
    "valve_storage",
)

#: The #4183 mover (orchestrator ruling (a) under mandate 6893738184,
#: pending owner confirmation). Unlike the two sets above it carries no
#: claim-file line: `_may_drift` adds it from this constant, so both claim
#: files stay byte-identical and no stamp can suspend or expire it. Its
#: drift is plan leaves at the 1e-6 print scale (lower_temp_trajectory,
#: power_schedule, predicted_cost) under the SkylakeX OpenBLAS kernel
#: only. Under Haswell, Sandybridge and Nehalem it is byte-identical, so
#: the runner's BLAS, not the diff, decides which runner sees it move.
#: MAY_DRIFT_JUDGED_KEYS still fail on it, and `may_drift_error`
#: refuses a claim naming it. Remove when drift lanes are pinned to one
#: BLAS kernel, or if the owner does not confirm the ruling.
RUNNER_CONDITIONAL_4183 = {
    "confidence_margins": (
        "#4183 runner-conditional (SkylakeX kernel), mandate 6893738184, "
        "pending owner confirmation"
    ),
}

#: #4952 Azure BLAS movers (mandate 7995383668, pending owner confirmation).
RUNNER_CONDITIONAL_4952 = {
    "dhw_cold_tank": (
        "#4952 runner-conditional (Azure BLAS SKU 1e-6 micro-jitter: "
        "52527530445 vs 52558738395), mandate 7995383668, "
        "pending owner confirmation"
    ),
    "start_below_band": (
        "#4952 runner-conditional (Azure BLAS SKU 1e-6 micro-jitter: "
        "52527530445 vs 52558738395), mandate 7995383668, "
        "pending owner confirmation"
    ),
}

#: #5030 SkylakeX BLAS mover (mandate 7995383668, pending owner confirmation).
#: Haswell: 0 leaf diffs (predicted_cost=42.187104, deferred_energy_cost=26.496558,
#: predicted_savings=59.425911, compressor_starts=6). SkylakeX (run 52753276721):
#: 68.604 -> 68.689 (+0.124 %, within main's 0.116 % kernel spread).
#: MAY_DRIFT_JUDGED_KEYS still fail on it; remove when Batch R + Combi lands
#: or the drift lanes are pinned to one kernel.
RUNNER_CONDITIONAL_5030 = {
    "valve_storage_low_target": (
        "SkylakeX kernel: the revert of #5026 ships a plan 0.124 % dearer "
        "(68.604 to 68.689), Haswell identical; within main's own spread "
        "between the kernels, 0.116 %, and the revert's reviewed price; "
        "mandate 7995383668, pending owner confirmation; remove when Batch R "
        "+ Combi lands"
    ),
}

#: Every name a may-drift entry may carry: the gate's own five, plus the
#: owner-sanctioned #1208 movers, the #1207 directive's set and the
#: #4183/#4952/#5030 code-declared sets. Nothing else, ever, without a ruling.
MAY_DRIFT_ALLOWED = (
    SENSITIVE + RUNNER_CONDITIONAL_1208 + RUNNER_CONDITIONAL_1207
    + tuple(RUNNER_CONDITIONAL_4183) + tuple(RUNNER_CONDITIONAL_4952)
    + tuple(RUNNER_CONDITIONAL_5030)
)

CLAIM_FILE = os.path.join("tests", "golden", "claimed_drift.txt")
CARD_CLAIM_FILE = os.path.join("tests", "golden", "card_claimed_drift.txt")
CARD_JS = os.path.join(
    "custom_components", "heatpump_optimizer", "www",
    "heatpump-optimizer-card.js",
)
CLAIM_VERSION_MARKER = "claims-for:"
#: Declares a SENSITIVE fixture whose drift is judged per machine rather than
#: per release. See `_may_drift` for why an ordinary claim cannot do this job.
MAY_DRIFT_MARKER = "may-drift:"
VERSION_FILE = "VERSION"
#: The git merge driver `.gitattributes` routes both claim files to. See
#: `merge_claim_file` for what it resolves and what it refuses.
MERGE_DRIVER_NAME = "claimnotes"
GITATTRIBUTES_FILE = ".gitattributes"

# Payload keys fixed by the forecast and baseline reference, not by which local
# optimum the solver reached. Measured 2026-09-04 (#254): committed vs local
# capture on all five SENSITIVE fixtures plus narrow_band never moves these
# four under machine noise; M01 (thermal_model.dhw_coil_draw_reduction) moves
# baseline_cost 156 -> 678 on wood_coil while they stay put. Every other key
# can move with basin noise alone and stays exempt for may-drift fixtures.
MAY_DRIFT_JUDGED_KEYS = frozenset({
    "baseline_cost",
    "outdoor_temps",
    "price_known",
    "prices",
})

# ===========================================================================
# The baseline cache
# ===========================================================================
#
# Capturing the baseline is the slowest single step in the gate: it is every
# scenario solved from a pristine worktree of the comparison ref, and it is
# byte-identical for every branch that forks from the same commit. So it is
# cached — but a stale hit would make this gate lie, and a gate that lies is
# worse than no gate. The key therefore covers everything a capture's output
# can possibly depend on, and when any of it cannot be determined the cache
# turns itself off rather than guess.
#
# What a baseline capture is a function of, read off the code that runs it:
#
#   * The baseline tree. The worktree is checked out at the resolved commit
#     SHA -- never at the ref name, see main() -- so one commit's tracked
#     content fixes every byte of tests/golden.py, tests/profiles.py,
#     tests/hastub/ and custom_components/. Both the commit and its tree SHA
#     go in the key.
#   * THIS file. `capture_tree` runs from the branch's copy of env_drift.py
#     (main() re-invokes `os.path.abspath(__file__)`), and it is what decides
#     which scenarios are captured and how -- SCENARIOS plus the coordinator
#     scenarios plus config_flow under --all, SENSITIVE without it. A branch
#     that edits the capture path changes the baseline payload without moving
#     the ref, so the file's own SHA-256 is in the key.
#   * The mode, --all or the five sensitive fixtures: different payload sets.
#   * The numeric environment. These are non-convex solves whose local optimum
#     moves with the BLAS build -- the whole reason this script exists. The key
#     carries a `numeric_probe`: a fixed, seeded numpy/scipy workload
#     (linalg.solve, svd, linprog/HiGHS, L-BFGS-B) hashed to the last bit. It
#     is a direct measurement of the floating-point environment rather than a
#     guess at which of its knobs matter, so a swapped BLAS, a rebuilt scipy or
#     a different libm changes it. The interpreter, the platform, the numpy
#     build config and the full installed distribution inventory are in the key
#     too, because a library can change behaviour without changing arithmetic.
#   * The environment variables the capture path actually reads. Of the
#     tree's own, that is CACHE_TREE_ENV_NAMES, by name (#1531); beside them
#     the key takes the whole family of locale, timezone, BLAS-threading and
#     Python-runtime variables the libraries read. PYTHONPATH is
#     deliberately excluded: main() overwrites it for the capture subprocess
#     with a path derived from the tree being captured, so the caller's value
#     cannot reach it.
#
# The residual risk, stated plainly: a machine change that alters float
# results but moves none of the above. It cannot pass silently. The BRANCH
# capture is always recomputed, so a baseline captured under a different
# arithmetic no longer cancels against it and the run reports drift -- it
# fails loudly and over-strictly, which is the safe direction. For a stale
# hit to HIDE a regression the environment change would have to move the
# branch's output onto the stale baseline's by exactly the regression's own
# footprint.
#
# DRIFT_NO_CACHE=1 skips the cache entirely, read and write.
#
# How this sits with the may-drift category. Those five fixtures are judged
# on whether they moved BETWEEN the two captures, and a cached baseline
# changes nothing about that: it is the bytes a capture on this machine
# already produced, under a key that pins the interpreter, the installed
# packages, numpy's build and a bit-exact fingerprint of the arithmetic. The
# category exists because the fixtures differ ACROSS machines, and the key's
# whole job is to make a hit impossible across machines. Two pieces of
# evidence rather than the assertion alone: a cold run and a warm run of
# --all against the same ref both reported the same verdict over all 55
# scenarios, the five sensitive ones included; and the optimizer's plan is
# byte-identical with BLAS threads pinned to one and left at four (12 of 12
# runs, same fingerprint), so a change in how many cores happened to be idle
# when the baseline was captured cannot move a sensitive fixture either.

CACHE_FORMAT = "1"
CACHE_DIR_ENV = "DRIFT_CACHE_DIR"
CACHE_OFF_ENV = "DRIFT_NO_CACHE"
CACHE_KEEP_ENV = "DRIFT_CACHE_KEEP"
CACHE_KEEP_DEFAULT = 24
#: Set by the push-to-main gate (issue #94). A merge to main moves every
#: open PR's merge-base at once, so they all miss the cache and each pays
#: a full cold capture -- the dominant CI cost with several PRs open.
#: With this set, the run stores the branch-side capture it already made
#: (the new main tree, captured for this run's own comparison) under the
#: key those PRs will compute, turning their next cold capture into a
#: restore. The entry goes through the same ``cache_store``, so it keeps
#: the built-in key re-check: a wrong restore is a miss, never a stale
#: baseline.
WARM_ENV = "DRIFT_WARM_CACHE"

#: Environment variables that can change what a capture computes: the
#: timezone and locale, every BLAS/OpenMP threading knob, and the
#: interpreter's own switches -- read by libraries, so prefix-matched and a
#: knob added upstream is covered without an edit here.
CACHE_ENV_PREFIXES = (
    "NPY_", "NUMPY_", "SCIPY_",
    "OPENBLAS_", "MKL_", "OMP_", "NUMEXPR_", "VECLIB_", "BLIS_", "GOTOBLAS_",
    "LC_",
)
CACHE_ENV_NAMES = (
    "TZ", "LANG", "LANGUAGE", "SOURCE_DATE_EPOCH",
    "PYTHONHASHSEED", "PYTHONOPTIMIZE", "PYTHONDONTWRITEBYTECODE",
    "PYTHONUTF8", "PYTHONWARNINGS", "PYTHONNOUSERSITE", "PYTHONSAFEPATH",
    "PYTHONINTMAXSTRDIGITS", "PYTHONFAULTHANDLER",
)
#: This repository's own variables are keyed BY NAME, and only the ones a
#: capture reads (#1531). The namespaces used to be prefix-matched too, which
#: split the key on the harness contract's plan-data path and on the gate
#: lock's label and child flag -- set by tests/run.sh's locked path, read by
#: no capture -- so a locked run re-captured a baseline it already had.
#: tests/entities.py derives the names a capture reads under
#: TREE_ENV_NAMESPACES from the measured closure of tests/golden.py and
#: refuses any difference from this.
CACHE_TREE_ENV_NAMES = ("HASTUB_TZ",)
TREE_ENV_NAMESPACES = ("HASTUB_", "HPO_", "HEATPUMP_")


def cache_disabled() -> bool:
    """True when DRIFT_NO_CACHE asks for the baseline to be recomputed."""
    return os.environ.get(CACHE_OFF_ENV, "").strip().lower() not in ("", "0", "false", "no")


def cache_keep() -> int:
    """How many entries to keep. A garbage value falls back to the default."""
    try:
        keep = int(os.environ.get(CACHE_KEEP_ENV, CACHE_KEEP_DEFAULT))
    except ValueError:
        return CACHE_KEEP_DEFAULT
    return max(1, keep)


def cache_dir() -> str:
    """Where baseline captures live. Never inside the repo -- see main()."""
    override = os.environ.get(CACHE_DIR_ENV, "").strip()
    if override:
        return os.path.abspath(override)
    base = os.environ.get("XDG_CACHE_HOME", "").strip()
    if not base:
        base = os.path.join(os.path.expanduser("~"), ".cache")
    return os.path.join(base, "heatpump_optimizer", "drift-baseline")


def _inside(child: str, parent: str) -> bool:
    """True when `child` is `parent` or sits under it."""
    child = os.path.realpath(child)
    parent = os.path.realpath(parent)
    return child == parent or child.startswith(parent + os.sep)


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def _numeric_probe() -> str:
    """A bit-exact fingerprint of this machine's floating-point arithmetic.

    Fixed seed, fixed sizes, no wall-clock and no randomness: the digest is
    stable across runs on one machine and moves when numpy, scipy, the BLAS
    behind them or the libm under those changes. It exercises the same four
    things the optimizer leans on -- dense linear algebra, an SVD, a HiGHS
    linear program and an L-BFGS-B minimisation -- and costs about 0.1 s,
    against the twenty minutes it protects.
    """
    import numpy as np
    from scipy.optimize import linprog, minimize

    h = hashlib.sha256()
    rng = np.random.default_rng(20260828)
    a = rng.standard_normal((64, 64))
    b = rng.standard_normal(64)
    h.update(np.linalg.solve(a.T @ a + 64.0 * np.eye(64), a.T @ b).tobytes())
    h.update(np.linalg.svd(a, compute_uv=False).tobytes())
    c = rng.standard_normal(40)
    a_ub = rng.standard_normal((20, 40))
    b_ub = np.abs(rng.standard_normal(20)) + 1.0
    lp = linprog(c, A_ub=a_ub, b_ub=b_ub, bounds=[(-5.0, 5.0)] * 40, method="highs")
    h.update(struct.pack("<d", float(lp.fun)))
    h.update(np.asarray(lp.x, dtype=float).tobytes())

    def _objective(v):
        return float(np.sum((v - 0.3) ** 2) + 0.1 * np.sum(np.cos(3.0 * v)))

    res = minimize(
        _objective, np.linspace(-1.0, 1.0, 48), method="L-BFGS-B",
        bounds=[(-2.0, 2.0)] * 48,
        options={"maxiter": 200, "ftol": 1e-9, "eps": 1e-4},
    )
    h.update(struct.pack("<d", float(res.fun)))
    h.update(np.asarray(res.x, dtype=float).tobytes())
    return h.hexdigest()


def _package_inventory() -> list[str]:
    """Every installed distribution and its version, sorted."""
    from importlib.metadata import distributions

    seen = set()
    for dist in distributions():
        name = dist.metadata["Name"] if dist.metadata else None
        seen.add(f"{name or '?'}=={dist.version}")
    return sorted(seen)


def _numpy_build() -> str:
    """numpy's build configuration, including which BLAS it was linked to."""
    import numpy as np

    show = getattr(np.__config__, "show", None)
    if show is None:
        return ""
    try:
        return json.dumps(show(mode="dicts"), sort_keys=True, default=str)
    except TypeError:  # numpy < 2 has no dict mode
        return ""


def _relevant_environment() -> list[str]:
    """The environment variables a capture's output can depend on."""
    out = []
    for name, value in os.environ.items():
        if (name.startswith(CACHE_ENV_PREFIXES) or name in CACHE_ENV_NAMES
                or name in CACHE_TREE_ENV_NAMES):
            out.append(f"{name}={value}")
    return sorted(out)


def cache_key_inputs(repo: str, ref_sha: str, everything: bool) -> dict:
    """Everything the baseline payload can depend on, as a JSON-able dict.

    Raises when any component cannot be determined: a key with a hole in it
    is worse than no cache, so the caller turns the cache off instead.
    """
    driver = os.path.abspath(__file__)
    return {
        "cache_format": CACHE_FORMAT,
        "mode": "all" if everything else "sensitive",
        "sensitive": list(SENSITIVE),
        **_baseline_identity(repo, ref_sha),
        "driver_sha256": _sha256_file(driver),
        "interpreter": {
            "executable": os.path.realpath(sys.executable),
            "version": sys.version,
            "implementation": platform.python_implementation(),
            "api_version": sys.api_version,
            "maxsize": sys.maxsize,
            "float_repr_style": sys.float_repr_style,
        },
        "platform": {
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "byteorder": sys.byteorder,
        },
        "packages": _package_inventory(),
        "numpy_build": _numpy_build(),
        "numeric_probe": _numeric_probe(),
        "environment": _relevant_environment(),
    }


def _baseline_identity(repo: str, sha: str) -> dict:
    """The two key components naming the baseline commit; raises on a missing tree."""
    tree = subprocess.run(
        ["git", "rev-parse", f"{sha}^{{tree}}"],
        cwd=repo, capture_output=True, text=True, check=True,
    ).stdout.strip()
    if not tree:
        raise ValueError(f"{sha} has no tree")
    return {"baseline_commit": sha, "baseline_tree": tree}


#: actions/cache takes at most ten keys in one restore (the key and nine
#: restore-keys), so a baseline resolves across at most this many commits.
BASELINE_KEYS_MAX = 10
#: This script's name in tests/closures.json.
DRIFT_SELF = "tests/env_drift.py"


def capture_reaches(files: list[str], base: dict | None = None) -> bool:
    """Whether tests/closure.py's own selection runs this script for `files`,
    `base` the closures of the commit they are changed from, as run.sh passes.

    False is the gate's claim that a capture cannot read any of them: the rule
    that stood this script down on the light push (#3885) that changed them,
    so its capture was never taken and never warmed.
    """
    import closure  # beside this script; imported only on the cache path

    plan = closure.select(files, base)
    return plan["mode"] != "scoped" or DRIFT_SELF in plan["run"]


def _closures_at(repo: str, sha: str) -> dict | None:
    shown = subprocess.run(["git", "show", f"{sha}:tests/closures.json"],
                           cwd=repo, capture_output=True, text=True)
    try:
        return json.loads(shown.stdout)["closures"] if shown.returncode == 0 else None
    except (ValueError, KeyError, TypeError):
        return None


def baseline_candidates(repo: str, ref_sha: str, reaches=capture_reaches,
                        limit: int = BASELINE_KEYS_MAX) -> list[str]:
    """`ref_sha`, then each first-parent ancestor whose capture the gate holds
    equal to its own -- no file changed between them is one `reaches` says the
    capture reads -- nearest first. A pull request forked at a light main
    commit thereby finds the baseline the nearest recording push warmed.

    The walk ends at the first ancestor that fails, at `limit` commits, and on
    any git error. A checkout whose closure for this script differs from
    `ref_sha`'s never starts it: the default `reaches` reads the checkout's.
    """
    out = [ref_sha]

    def git(*args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)

    try:
        here = json.loads(pathlib.Path(repo, "tests", "closures.json").read_text())["closures"]
    except (OSError, ValueError, KeyError, TypeError):
        here = None
    there = _closures_at(repo, ref_sha)
    if (here or {}).get(DRIFT_SELF) != (there or {}).get(DRIFT_SELF):
        return out
    chain = git("rev-list", "--first-parent", f"--max-count={limit}", ref_sha)
    if chain.returncode != 0:
        return out
    for sha in chain.stdout.split()[1:]:
        changed = git("diff", "--no-renames", "--name-only", sha, ref_sha)
        files = changed.stdout.split("\n") if changed.returncode == 0 else None
        files = [f for f in files or () if f]
        if changed.returncode != 0 or files and reaches(files, _closures_at(repo, sha)):
            break
        out.append(sha)
    return out


def cache_resolve(repo: str, directory: str, inputs: dict,
                  candidates: list[str]) -> tuple[str, dict, str, dict | None, str]:
    """(commit, key inputs, key, payloads, '') for the nearest candidate whose
    entry loads, every component but the baseline's own the same as `inputs`;
    when none does, `inputs`' own (commit, inputs, key, None, why not)."""
    why_first = ""
    for sha in candidates:
        at = {**inputs, **_baseline_identity(repo, sha)}
        key = cache_key(at)
        payloads, why_not = cache_load(cache_entry_path(directory, key), key)
        if payloads is not None:
            return sha, at, key, payloads, ""
        why_first = why_first or why_not
    return inputs["baseline_commit"], inputs, cache_key(inputs), None, why_first


def cache_lookup(repo: str, directory: str, ref_sha: str,
                 everything: bool) -> tuple[dict, str, str, dict | None, str]:
    """The run's lookup: (key inputs, key, entry path, payloads, why not) for
    `ref_sha` resolved across baseline_candidates. A hit is read under the key
    it was written with; a miss keeps the ref's own, under which the capture
    is then stored."""
    key_inputs = cache_key_inputs(repo, ref_sha, everything)
    _sha, hit_inputs, key, payloads, why_not = cache_resolve(
        repo, directory, key_inputs, baseline_candidates(repo, ref_sha))
    if payloads is not None:
        key_inputs = hit_inputs
    return key_inputs, key, cache_entry_path(directory, key), payloads, why_not


def _canonical(value) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)


def cache_key(inputs: dict) -> str:
    return hashlib.sha256(_canonical(inputs).encode()).hexdigest()


def cache_component_digests(inputs: dict) -> list[tuple[str, str]]:
    """A short digest per key component, so a miss can be explained."""
    return [
        (name, hashlib.sha256(_canonical(value).encode()).hexdigest()[:12])
        for name, value in sorted(inputs.items())
    ]


def cache_entry_path(directory: str, key: str) -> str:
    return os.path.join(directory, f"{key}.json")


def cache_load(path: str, key: str) -> tuple[dict | None, str]:
    """The cached baseline payloads at `path`, or None and why not.

    Both the key the entry was written under and a digest of the capture text
    are re-checked here, so a truncated, hand-edited or half-written file is a
    miss rather than a lie.
    """
    if not os.path.exists(path):
        return None, "no entry for this key"
    try:
        with open(path) as f:
            entry = json.load(f)
    except (OSError, ValueError) as err:
        return None, f"entry unreadable ({err.__class__.__name__})"
    if entry.get("cache_format") != CACHE_FORMAT:
        return None, "entry was written by a different cache format"
    if entry.get("key") != key:
        return None, "entry does not carry this key"
    text = entry.get("capture_json")
    if not isinstance(text, str):
        return None, "entry carries no capture"
    if hashlib.sha256(text.encode()).hexdigest() != entry.get("capture_sha256"):
        return None, "entry's capture does not match its own digest"
    try:
        payloads = json.loads(text)
    except ValueError:
        return None, "entry's capture is not JSON"
    if not isinstance(payloads, dict) or not payloads:
        return None, "entry's capture is empty"
    return payloads, ""


def cache_store(path: str, key: str, inputs: dict, ref: str, capture_text: str) -> None:
    """Write one baseline capture, atomically, alongside the key that made it."""
    entry = {
        "cache_format": CACHE_FORMAT,
        "key": key,
        "ref_name": ref,
        "written_at": time.time(),
        "written_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "key_inputs": inputs,
        "capture_sha256": hashlib.sha256(capture_text.encode()).hexdigest(),
        "capture_json": capture_text,
    }
    directory = os.path.dirname(path) or "."
    os.makedirs(directory, exist_ok=True)
    # Written to a temporary name and renamed into place, so a run that dies
    # mid-write leaves no half-entry for the next one to read. The reader
    # re-checks the digest anyway; this keeps it from having to.
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".writing-")
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(entry, f)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def cache_prune(directory: str, keep: int) -> None:
    """Keep the `keep` most recently written entries; drop the rest."""
    try:
        entries = [
            os.path.join(directory, n)
            for n in os.listdir(directory)
            if n.endswith(".json")
        ]
    except OSError:
        return
    if len(entries) <= keep:
        return
    dated = []
    for path in entries:
        try:
            dated.append((os.path.getmtime(path), path))
        except OSError:
            continue
    for _, path in sorted(dated, reverse=True)[keep:]:
        try:
            os.unlink(path)
        except OSError:
            pass


def _age(seconds: float) -> str:
    if seconds < 90:
        return f"{seconds:.0f} s ago"
    if seconds < 5400:
        return f"{seconds / 60:.0f} min ago"
    if seconds < 172800:
        return f"{seconds / 3600:.1f} h ago"
    return f"{seconds / 86400:.1f} days ago"


BANNER = "=" * 74


def print_cache_hit(path: str, key: str, inputs: dict, ref: str) -> None:
    """Say, unmissably, that the baseline was reused instead of recomputed."""
    try:
        written = os.path.getmtime(path)
        age = _age(max(0.0, time.time() - written))
    except OSError:
        age = "unknown age"
    print(BANNER)
    print("DRIFT BASELINE CACHE HIT -- the baseline was REUSED, not recomputed")
    print(f"  key       {key}")
    print(f"  entry     {path}")
    print(f"  ref       {ref} -> {inputs['baseline_commit']}")
    print(f"  tree      {inputs['baseline_tree']}")
    print(f"  mode      {inputs['mode']}")
    print(f"  captured  {age}")
    print("  key covers:")
    for name, digest in cache_component_digests(inputs):
        print(f"    {name:<16} {digest}")
    print(f"  bypass    {CACHE_OFF_ENV}=1 to capture the baseline from scratch")
    print(BANNER)


def print_cache_miss(reason: str, path: str, key: str, inputs: dict, ref: str) -> None:
    print(BANNER)
    print(f"DRIFT BASELINE CACHE MISS ({reason}) -- capturing {ref} from scratch")
    print(f"  key       {key}")
    print(f"  entry     {path}")
    for name, digest in cache_component_digests(inputs):
        print(f"    {name:<16} {digest}")
    print(BANNER)



def capture_tree(root: str, out_path: str, everything: bool) -> None:
    """Worker mode: capture scenarios from one repo root."""
    os.chdir(root)  # golden.py resolves its fixtures relative to cwd
    sys.path.insert(0, os.path.join(root, "tests"))
    sys.path.insert(0, os.path.join(root, "custom_components"))
    import golden

    if everything:
        payloads = {n: golden.capture(n, s) for n, s in golden.SCENARIOS.items()}
        for name, config in golden.coordinator_scenarios().items():
            payloads[name] = golden.capture_coordinator(config)
        payloads["config_flow"] = golden.capture_config_flow()
    else:
        payloads = {n: golden.capture(n, golden.SCENARIOS[n]) for n in SENSITIVE}
    # The worker writes exactly one file, and its only caller passes a
    # path inside a tempfile.mkdtemp() directory. Refuse anything outside
    # the system temp root so a mistyped or hostile --capture argument
    # cannot turn the worker into an arbitrary-file writer.
    tmp_root = pathlib.Path(tempfile.gettempdir()).resolve()
    resolved = pathlib.Path(out_path).resolve()
    if not resolved.is_relative_to(tmp_root):
        raise SystemExit(f"capture output must live under {tmp_root}: {out_path}")
    resolved.write_text(json.dumps(payloads, indent=1, sort_keys=True))


def _diff_leaves(a, b, path, out, moves=None) -> None:
    """Append one line per differing leaf to ``out``.

    ``moves``, when given, maps each value line to ``(path, a, b)``, the
    move a shape claim is matched against; structural lines (a key on one
    side only, a length change) carry no value pair and get no entry.
    """
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{path}.{k}: present on one side only")
            else:
                _diff_leaves(a[k], b[k], f"{path}.{k}", out, moves)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path}: length {len(a)} vs {len(b)}")
            return
        for i, (x, y) in enumerate(zip(a, b)):
            _diff_leaves(x, y, f"{path}[{i}]", out, moves)
    elif a != b:
        out.append(f"{path}: {a!r} vs {b!r}")
        if moves is not None:
            moves[out[-1]] = (path, a, b)


def _payload_key(fixture: str, diff_line: str) -> str | None:
    """Top-level golden payload key from a ``_diff_leaves`` line."""
    prefix = f"{fixture}."
    if not diff_line.startswith(prefix):
        return None
    rest = diff_line[len(prefix):]
    return rest.split(".")[0].split("[")[0].split(":")[0]


def may_drift_judged_diffs(fixture: str, diffs: list[str]) -> list[str]:
    """Diff lines in ``MAY_DRIFT_JUDGED_KEYS`` — fail even on may-drift fixtures."""
    return [d for d in diffs if _payload_key(fixture, d) in MAY_DRIFT_JUDGED_KEYS]


def may_drift_exempt_diffs(fixture: str, diffs: list[str]) -> list[str]:
    """Plan and basin-sensitive diffs a may-drift fixture may carry."""
    judged = set(MAY_DRIFT_JUDGED_KEYS)
    return [d for d in diffs if _payload_key(fixture, d) not in judged]


# ===========================================================================
# Shape claims: one direction, any fixture set (#996, R10-996-RUNNER-CLAIMS)
# ===========================================================================
#
# A claim names a fixture, and that is the wrong key for a change whose drift
# has one direction everywhere but lands on a host-dependent SET of fixtures.
# Measured on #2819 round 4 (#996 comment 6404201979): the parked classifier
# arm turns a share the plan runs no pump at into an idle reason on every
# host, but macOS, the cloud container and two CI runner hosts (numeric_probe
# and numpy_build differ between runs of one PR) each moved a different set,
# because whether a fixture has such a step is the solve's basin. Every fixed
# name list went STALE or UNCLAIMED on some runner.
#
# A shape claim is a bare claim line keyed on the move instead:
#
#     shape: space_reasons[*]|dhw_reasons[*] * -> 'idle_coasting'|'idle'  # why
#
# leaf path patterns (`[*]` any index, `*` within one key, `|` between
# alternatives, at least one literal key character each), the from-set (`*`:
# any value outside the to-set) and the to-set, each a `|`-joined list of
# quoted string literals. It excuses exactly the leaves that move that way, in
# whichever fixtures move; any other leaf of the same fixture -- a value leaf,
# the reverse pair, another reason pair, another path -- is unclaimed drift.
# Fail closed: a line that does not parse refuses the run (`shape_claim_error`),
# a from-set meeting the to-set (both directions) is refused, and a shape no
# leaf of any captured fixture moved in on this host -- may-drift fixtures
# included, since their move is evidence the shape occurred here -- is stale
# like any claim nothing matched. Being a bare line, it is a claim in every
# other respect: it expires with `claims-for:`, is judged by the inherited and
# record-PR rules, excuses only when this branch wrote it, and is refused by
# the merge driver when both sides rewrote its line.

SHAPE_CLAIM_MARKER = "shape:"
_SHAPE_LINE = re.compile(r"shape:\s+(\S+)\s+(\S+)\s+->\s+(\S+)")
_SHAPE_LITERAL = re.compile(r"'[^'\s|#\\]*'")
_SHAPE_PATH = re.compile(r"[A-Za-z0-9_.\[\]*]*[A-Za-z0-9_][A-Za-z0-9_.\[\]*]*")


@dataclass(frozen=True)
class ShapeClaim:
    """One direction over named leaves, parsed from a ``shape:`` line."""

    paths: re.Pattern
    #: None for ``*``: any value outside ``tos``.
    froms: frozenset[str] | None
    tos: frozenset[str]

    def matches(self, leaf: str, old, new) -> bool:
        """Does moving ``leaf`` (the path below its fixture) from ``old`` to ``new`` fit?"""
        return (
            isinstance(old, str) and isinstance(new, str)
            and new in self.tos and old not in self.tos
            and (self.froms is None or old in self.froms)
            and self.paths.fullmatch(leaf) is not None
        )


def _shape_values(text: str) -> frozenset[str]:
    alternatives = text.split("|")
    if not all(_SHAPE_LITERAL.fullmatch(alt) for alt in alternatives):
        raise ValueError(f"{text} is not '|'-joined quoted string literals")
    return frozenset(alt[1:-1] for alt in alternatives)


def _shape_paths(text: str) -> re.Pattern:
    alternatives = text.split("|")
    if not all(_SHAPE_PATH.fullmatch(alt) for alt in alternatives):
        raise ValueError(
            f"{text} is not '|'-joined leaf paths, each naming a key")
    return re.compile("|".join(
        "(?:{})".format(
            re.escape(alt).replace(r"\[\*\]", r"\[\d+\]")
            .replace(r"\*", r"[^.\[\]]*"))
        for alt in alternatives
    ))


def parse_shape_claim(line: str) -> ShapeClaim:
    """The shape a ``shape:`` claim line states; ValueError saying why not."""
    match = _SHAPE_LINE.fullmatch(line)
    if match is None:
        raise ValueError(
            f"expected `{SHAPE_CLAIM_MARKER} <leaf paths> <from> -> <to>`")
    paths, old, new = match.groups()
    froms = None if old == "*" else _shape_values(old)
    tos = _shape_values(new)
    if froms is not None and froms & tos:
        raise ValueError(
            f"{', '.join(sorted(froms & tos))} is on both sides: a shape "
            "states one direction")
    return ShapeClaim(_shape_paths(paths), froms, tos)


def shape_claims(claims: dict[str, list[str]]) -> dict[str, ShapeClaim]:
    """The parseable shape lines among ``claims``, keyed by their line.

    One that does not parse is left out and so matches nothing -- it reads
    stale -- but `main` refuses it before any capture (`shape_claim_error`).
    """
    out: dict[str, ShapeClaim] = {}
    for name in claims:
        if name.startswith(SHAPE_CLAIM_MARKER):
            try:
                out[name] = parse_shape_claim(name)
            except ValueError:
                continue
    return out


def shape_claim_error(claims: dict[str, list[str]]) -> str | None:
    """Why a ``shape:`` line in the claim list is unusable -- None when none is."""
    bad = []
    for name in claims:
        if not name.startswith(SHAPE_CLAIM_MARKER):
            continue
        try:
            parse_shape_claim(name)
        except ValueError as err:
            bad.append(f"  {name}\n    {err}")
    if not bad:
        return None
    return (
        f"SHAPE CLAIM REFUSED: {CLAIM_FILE} carries a shape line that does\n"
        "not state one direction over named leaves:\n" + "\n".join(bad) + "\n"
        f"The form is `{SHAPE_CLAIM_MARKER} <leaf paths> <from> -> <to>`: leaf\n"
        "paths joined by '|' with `[*]` for any index and `*` inside one key,\n"
        "each naming a key; from and to as '|'-joined quoted string literals,\n"
        "from may be `*` (any value outside to), and the two sets disjoint.\n"
        "A line the gate cannot read must not excuse anything, so the run stops."
    )


def shaped_leaves(
    fixture: str, base, head, shapes: dict[str, ShapeClaim]
) -> tuple[list[str], list[str], set[str]]:
    """``(every diff line, the lines no shape claims, the shapes that matched)``."""
    lines: list[str] = []
    moves: dict[str, tuple[str, object, object]] = {}
    _diff_leaves(base, head, fixture, lines, moves)
    prefix = f"{fixture}."
    loose: list[str] = []
    matched: set[str] = set()
    for line in lines:
        path, old, new = moves.get(line, ("", None, None))
        hits = {
            key for key, shape in shapes.items()
            if path.startswith(prefix) and shape.matches(path[len(prefix):], old, new)
        }
        matched |= hits
        if not hits:
            loose.append(line)
    return lines, loose, matched


# ===========================================================================
# The committed fixtures' own staleness gate (#347, #326)
# ===========================================================================
#
# Everything above compares COMPUTED against COMPUTED: this tree's capture
# against the reference tree's, in one environment, so solver noise cancels.
# Neither side of that comparison is the committed file. The fixtures are
# therefore guarded against CHANGING and not guarded at all against BEING
# WRONG -- and no CI lane closed the gap, because tests/run.sh skips
# tests/golden.py entirely in drift mode, which is the mode both lanes set.
#
# The root cause is not the missing comparison. It is that claiming drift
# never re-records: a claim in tests/golden/claimed_drift.txt excuses a diff
# between two trees and says nothing about the artefact, and nothing anywhere
# runs `golden.py --record`. So every claimed change widened the gap for
# good. tests/golden/config_flow.json was last re-recorded on 2026-08-28 for
# v5.3.0; PR #324 claimed config_flow drift on 2026-09-03 and left the file
# untouched. #326 was not an accident, it was the workflow working.
#
# What is checked here, and why it can sit in the blocking gate rather than
# in a nightly nobody reads. Measured at 2ab9b84, a full 55-scenario capture
# against the committed fixtures on a machine whose solver disagrees with the
# recording machine's: 34 fixtures differ, 14461 leaves in all.
#
#   LEVEL 1, exact. Only for fixtures with no float on either side -- read
#   off the payload by carries_floats(), never a hand-kept list, because a
#   list would rot exactly the way the fixtures did. Today that is
#   config_flow alone, and it is where #326 lives: ten string-valued leaves,
#   including the window_area minimum '0' -> '0.01' that PR #324 shipped and
#   never recorded. Fails the gate.
#
#   LEVEL 2, structural. Every fixture: the set of key paths and the JSON
#   type class at each. Fails the gate.
#
#   LEVEL 3, values. Every fixture, counted and reported, never failed --
#   these are the 121 length-preserving value moves that ARE the machine
#   (compressor_starts 3 -> 4, heat_pump_on_schedule True -> False,
#   optimal_setpoints 22.6 -> 20.4). Only CI can honestly re-record them; a
#   dev box would poison them, which is why claims exist instead of records.
#
# The projection in level 2 was cut to fit the measurement, one signal at a
# time, and the cuts are the whole reason it is not red on main:
#
#   key paths + type class    fires on exactly 6 of the 34: config_flow and
#                             the five coord_* -- every one of them a key the
#                             code produces and the fixture has never seen
#   + container lengths       fires on 9. narrow_band's planned DHW hours
#                             18 -> 17, wood_coil's 13 -> 18, and
#                             valve_storage_smart_write's valve target
#                             schedule 96 -> 0 are all the solver choosing a
#                             different plan, not a stale fixture
#
# So list LENGTHS are machine-sensitive in this payload set and are reported
# at level 3 rather than gated, and list elements collapse onto a single
# `[]` path for the same reason: comparing element 17 of a list whose length
# is the plan's business compares two different things. An empty array on
# either side carries no element types at all, so its subtree is dropped
# from the comparison rather than read as "the types vanished".
#
# The residual gap, said out loud: a deliberate structural change to a list's
# length is not caught here. It is caught by the tree-vs-tree comparison
# above, which is what that comparison is good at.

FIXTURE_DIR = os.path.join("tests", "golden")
#: Print level 3 in full rather than as a count. The nightly sets it: it is
#: the one run that can afford the wall of numbers, and it is the run whose
#: reader is deciding what to re-record.
VALUE_REPORT_ENV = "DRIFT_VALUE_REPORT"


def carries_floats(node) -> bool:
    """Does any leaf of this payload carry a float?

    The one question that decides whether an exact comparison against a
    committed file is honest on a machine that is not the recording one.
    """
    if isinstance(node, dict):
        return any(carries_floats(v) for v in node.values())
    if isinstance(node, list):
        return any(carries_floats(v) for v in node)
    return isinstance(node, float)


def _type_class(node) -> str:
    """The JSON type, with int and float as one class.

    They are one class on purpose: `compressor_starts: 3 -> 4` is the solver
    landing in another basin, and an int that flips is not a fixture that
    went stale.
    """
    if node is None:
        return "null"
    if isinstance(node, bool):
        return "bool"
    if isinstance(node, (int, float)):
        return "number"
    if isinstance(node, str):
        return "string"
    if isinstance(node, list):
        return "array"
    return "object"


def _collect_shape(node, path: str, shape: dict, empty: set) -> None:
    """Every path in a payload and the type class(es) found there.

    List elements all collapse onto one `[]` path and their classes are
    unioned, so nothing here depends on a list's length or on which element
    landed at which index -- both of which are the plan's business.
    """
    kind = _type_class(node)
    shape.setdefault(path, set()).add(kind)
    if kind == "object":
        for key in sorted(node):
            _collect_shape(node[key], f"{path}.{key}", shape, empty)
    elif kind == "array":
        if not node:
            empty.add(path)
        for item in node:
            _collect_shape(item, f"{path}[]", shape, empty)


def shape_diff(committed, computed, name: str = "") -> list[str]:
    """Level 2: what differs between two payloads apart from scalar values."""
    left: dict[str, set] = {}
    right: dict[str, set] = {}
    left_empty: set[str] = set()
    right_empty: set[str] = set()
    _collect_shape(committed, name, left, left_empty)
    _collect_shape(computed, name, right, right_empty)
    # An array that is empty on either side says nothing about its element
    # types, and reading that silence as "the types vanished" is exactly the
    # valve_storage_smart_write false positive (96 targets there, 0 here).
    blind = tuple(root + "[]" for root in sorted(left_empty | right_empty))
    out: list[str] = []
    may_drift_fixture = name in MAY_DRIFT_ALLOWED
    for path in sorted(set(left) | set(right)):
        if blind and path.startswith(blind):
            continue
        label = path or "<payload>"
        if path not in left or path not in right:
            # Breach-report leaves are emitted in predictive_info only when a
            # solved plan breaches a floor (plan_breach.publish_causes). On a
            # may-drift fixture, BLAS basin noise alone can toggle presence
            # without any schema change.
            leaf = path.rsplit(".", 1)[-1].removesuffix("[]")
            if may_drift_fixture and leaf.endswith(("_breach_c", "_breach_causes")):
                continue
            side = "the code produces it" if path in right else "the fixture has it"
            out.append(f"{label}: present on one side only ({side})")
        elif left[path] != right[path]:
            out.append(
                f"{label}: {'|'.join(sorted(left[path]))}"
                f" -> {'|'.join(sorted(right[path]))}"
            )
    return out


def exact_diff(committed, computed, name: str = "") -> list[str]:
    """Level 1: every differing leaf, for payloads with no float to travel."""
    out: list[str] = []
    _diff_leaves(committed, computed, name, out)
    return out


class StalenessReport:
    """What one capture says about the fixtures committed beside it."""

    def __init__(self) -> None:
        self.exact: dict[str, list[str]] = {}
        self.structural: dict[str, list[str]] = {}
        self.values: dict[str, int] = {}
        self.missing: list[str] = []
        self.checked = 0
        self.exact_checked = 0

    @property
    def failed(self) -> int:
        """Fixtures the gate fails on. Level 3 is reported, never counted."""
        return len(set(self.exact) | set(self.structural)) + len(self.missing)


def fixture_staleness(fixture_dir: str, captured: dict) -> StalenessReport:
    """Run all three levels of a capture against the committed fixtures."""
    report = StalenessReport()
    for name in sorted(captured):
        path = os.path.join(fixture_dir, f"{name}.json")
        if not os.path.exists(path):
            report.missing.append(name)
            continue
        with open(path) as handle:
            committed = json.load(handle)
        computed = captured[name]
        report.checked += 1

        structural = shape_diff(committed, computed, name)
        if structural:
            report.structural[name] = structural

        # Exact only where both sides are float-free. Both, not just the
        # committed one: a fixture that has GAINED a float is a level 2
        # failure, and comparing its floats exactly on top of that would
        # only bury the type change in noise.
        if not carries_floats(committed) and not carries_floats(computed):
            report.exact_checked += 1
            exact = exact_diff(committed, computed, name)
            if exact:
                report.exact[name] = exact

        leaves: list[str] = []
        _diff_leaves(committed, computed, name, leaves)
        if leaves:
            report.values[name] = len(leaves)
    return report


def print_staleness(report: StalenessReport, verbose: bool = False) -> None:
    """Say what the three levels found, and what they deliberately did not."""
    print()
    print("########## committed fixtures: staleness (#347) ##########")
    print(f"  {report.checked} fixture(s) compared against this tree's capture; "
          f"{report.exact_checked} of them float-free and compared exactly.")

    for name in sorted(report.exact):
        lines = report.exact[name]
        print(f"  STALE {name}: {len(lines)} leaf/leaves differ from the "
              f"committed file (exact, float-free)")
        for line in lines[:6]:
            print(f"         {line}")
        if len(lines) > 6:
            print(f"         ... and {len(lines) - 6} more")
    for name in sorted(report.structural):
        lines = report.structural[name]
        print(f"  STALE {name}: {len(lines)} path(s) differ in STRUCTURE from "
              f"the committed file")
        for line in lines[: (20 if verbose else 5)]:
            print(f"         {line}")
        if len(lines) > (20 if verbose else 5):
            print(f"         ... and {len(lines) - (20 if verbose else 5)} more")
    for name in report.missing:
        print(f"  STALE {name}: captured, but tests/golden/{name}.json does "
              f"not exist -- the scenario was never recorded")

    # Level 3. Reported in every mode and failed in none: these are the
    # machine's own numbers, and only a canonical environment can honestly
    # re-record them.
    movers = {n: c for n, c in report.values.items()
              if n not in report.exact and n not in report.structural}
    if movers:
        total = sum(movers.values())
        print(f"\n  values (reported, never failed): {len(movers)} fixture(s), "
              f"{total} leaf/leaves differ from the committed files in value "
              f"alone.")
        print("  A float-bearing fixture can only be re-recorded honestly in "
              "the environment")
        print("  that records them all; a dev box would poison it. Nothing "
              "here is failed on.")
        if verbose:
            for name in sorted(movers, key=lambda n: -movers[n]):
                print(f"    {movers[name]:6d}  {name}")

    if report.failed:
        print(f"\n{report.failed} COMMITTED FIXTURE(S) ARE STALE")
        print("The committed file no longer matches what this code produces,")
        print("and the difference is not a float. Re-record it on purpose:")
        print("  PYTHONPATH=tests/hastub python3 tests/golden.py --record "
              "--only <name>")
        print("A float-free fixture (config_flow) can be recorded on any")
        print("machine. For anything else, check first that no pre-existing")
        print("leaf moves -- `--fixtures` prints the count -- or record it")
        print("where the whole set was recorded.")
    else:
        print("  no committed fixture is stale")


def check_fixtures(repo: str, capture_path: str | None = None) -> int:
    """`--fixtures`: the three levels alone, with no reference tree at all.

    The gate runs these levels inside the drift comparison, which needs a
    baseline worktree and captures twice. This entry point captures once and
    compares against the committed files only -- which is what the nightly
    wants for level 3, and what a human wants when re-recording. Given a
    capture written earlier by `--capture`, it re-reads that instead of
    solving again.
    """
    if capture_path:
        with open(capture_path) as handle:
            captured = json.load(handle)
        print(f"read {len(captured)} scenario(s) from {capture_path}")
    else:
        tmp = tempfile.mkdtemp(prefix="env_drift_fixtures_")
        try:
            out_path = os.path.join(tmp, "branch.json")
            env = dict(os.environ)
            env["PYTHONPATH"] = os.path.join(repo, "tests", "hastub")
            subprocess.run(
                [sys.executable, os.path.abspath(__file__),
                 "--capture", repo, out_path, "--all"],
                check=True, env=env,
            )
            with open(out_path) as handle:
                captured = json.load(handle)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        print(f"captured {len(captured)} scenario(s) from {repo}")
    report = fixture_staleness(os.path.join(repo, FIXTURE_DIR), captured)
    print_staleness(report, verbose=True)
    return 1 if report.failed else 0


def _repo_version(repo: str) -> str:
    """The release this tree is, per the repo-root VERSION file."""
    path = os.path.join(repo, VERSION_FILE)
    if not os.path.exists(path):
        return ""
    return open(path).read().strip()


def _looks_like_version(text: str) -> bool:
    parts = text.split(".")
    return len(parts) == 3 and all(p.isdigit() for p in parts)


def _rev(repo: str, rev: str) -> str | None:
    """The commit `rev` names in `repo`, or None when it does not resolve."""
    proc = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}"],
        cwd=repo, capture_output=True, text=True,
    )
    return proc.stdout.strip() or None


def _parse_claims(text: str) -> tuple[str | None, dict[str, list[str]]]:
    """Stamp and parsed claims from claim-file text. See ``_claimed``."""
    declared: str | None = None
    for line in text.splitlines():
        body, _, comment = line.partition("#")
        if body.strip():
            # A claim line: its trailing text is a reason, never the stamp.
            continue
        note = comment.strip()
        if declared is None and note.startswith(CLAIM_VERSION_MARKER):
            rest = note[len(CLAIM_VERSION_MARKER):].split()
            declared = rest[0] if rest else ""
    # One rule for the claim map, not two: this used to re-state the
    # line loop `parse_claim_map` runs, and the copies disagreed only
    # when they were wrong (#1255).
    return declared, parse_claim_map(text)


def _claimed(
    repo: str, relpath: str = CLAIM_FILE
) -> tuple[str | None, dict[str, list[str]]]:
    """The release a claim file is stamped for, and the scenarios it claims.

    The stamp is a comment line that BEGINS with the marker and nothing
    else (`# claims-for: 5.0.0`), first one wins. Merely mentioning
    `claims-for:` does not declare anything — the file's own header prose
    talks about the rule, and an earlier draft of this parser read that
    sentence as the declaration. A claim line never declares either: it has
    a body, so its trailing reason is only a reason.
    """
    path = os.path.join(repo, relpath)
    if not os.path.exists(path):
        return None, {}
    return _parse_claims(open(path).read())


def _show_at(repo: str, ref: str, relpath: str) -> str | None:
    """``relpath``'s text at ``ref``, or None if git cannot show it."""
    proc = subprocess.run(
        ["git", "show", f"{ref}:{relpath}"],
        cwd=repo, capture_output=True, text=True,
    )
    return proc.stdout if proc.returncode == 0 else None


def _parent_count(repo: str, ref: str = "HEAD") -> int:
    """How many parents ``ref`` has; 0 when git cannot say, which no rule trusts."""
    proc = subprocess.run(
        ["git", "rev-list", "--parents", "-n", "1", ref],
        cwd=repo, capture_output=True, text=True,
    )
    return len(proc.stdout.split()) - 1 if proc.returncode == 0 and proc.stdout.strip() else 0


def _merge_base(repo: str, ref: str, other: str) -> str | None:
    """The fork point of ``other`` from ``ref``; None when git cannot say."""
    proc = subprocess.run(
        ["git", "merge-base", ref, other],
        cwd=repo, capture_output=True, text=True,
    )
    return proc.stdout.strip() or None if proc.returncode == 0 else None


def fork_point(repo: str, ref: str) -> str:
    """Where HEAD forked from ``ref`` -- ``ref`` itself when git cannot say.

    A claim describes the diff against this commit: the merge base on a
    pull request, ``HEAD^1`` on main's push run (its own fork point).
    """
    return _merge_base(repo, ref, "HEAD") or ref


def _claim_text(repo: str, head: str | None, relpath: str) -> str | None:
    """``relpath``'s text at ``head``, or in the working tree when None."""
    if head is not None:
        return _show_at(repo, head, relpath)
    path = os.path.join(repo, relpath)
    return open(path).read() if os.path.exists(path) else None


def _claimed_at(repo: str, ref: str, relpath: str) -> dict[str, list[str]]:
    """Parsed claims for ``relpath`` at ``ref``, or empty if the path is missing."""
    text = _show_at(repo, ref, relpath)
    return {} if text is None else _parse_claims(text)[1]


def _claimed_full_at(repo: str, ref: str, relpath: str) -> tuple[str | None, dict[str, list[str]]]:
    """``(stamp, claims)`` for ``relpath`` at ``ref``; empty when git cannot show it."""
    text = _show_at(repo, ref, relpath)
    return (None, {}) if text is None else _parse_claims(text)


def _may_drift(repo: str) -> dict[str, str]:
    """SENSITIVE fixtures this branch may or may not move, and why.

    An ordinary claim asserts "this scenario moved". For the five fixtures in
    ``SENSITIVE`` that assertion is not a property of the branch at all: they
    do not reproduce across BLAS builds, so each machine solves them to a
    different local optimum, and whether a given change touches one is a fact
    about the runner rather than about the diff.

    v5.1.7 is the case that forced this. Its change relabels the
    ``classify_space_steps`` fall-through, which a plan reaches only when a
    step has no ``heat_loss_factors > 1.1``. All five sensitive fixtures run a
    profile whose factor is a constant 1.06, so every ``preheat_weather`` they
    carry is a fall-through -- and *which* steps fall through depends on the
    local optimum. On this machine only ``valve_upper_direct_slab`` has one;
    the committed fixtures, recorded elsewhere, show them in
    ``valve_storage_smart_write`` and ``wood_two_tank_smart_write`` instead.
    So a claim naming this machine's fixture is unclaimed drift on the
    recording machine, and a claim naming the recording machine's fixtures is
    a stale claim here. Both spellings fail, on different machines, for a
    change that is correct on both.

    A may-drift entry says the honest thing: this scenario is one the gate
    itself declares non-reproducible, this change plausibly touches it, and
    plan drift is printed for a human rather than judged by the runner.
    Diffs in ``MAY_DRIFT_JUDGED_KEYS`` (prices, outdoor_temps, price_known,
    baseline_cost) still fail: they are fixed by the forecast and baseline
    reference, not by which local optimum was reached. It is deliberately
    weaker than a claim for plan keys only, and confined so it cannot be
    used as one: `may_drift_error` rejects any name outside
    ``MAY_DRIFT_ALLOWED`` (the SENSITIVE five plus the owner-sanctioned
    ``RUNNER_CONDITIONAL_1208`` movers and the #1207 directive's
    ``RUNNER_CONDITIONAL_1207`` set), so the exemption cannot reach any
    other fixture whose floats do travel.

    Written as comment lines (``# may-drift: <name> -- <reason>``) so that
    `_claimed`, which reads any non-comment line as a claim, is untouched --
    and so that the entries stay out of the inherited-claims comparison,
    which is right: this is a standing statement about five fixtures, not a
    claim about one release's diff, and it does not expire with VERSION.
    """
    path = os.path.join(repo, CLAIM_FILE)
    # The code-declared set needs no claim-file line (see its constant).
    out: dict[str, str] = {
        **RUNNER_CONDITIONAL_4183,
        **RUNNER_CONDITIONAL_4952,
        **RUNNER_CONDITIONAL_5030,
    }
    if not os.path.exists(path):
        return out
    for line in open(path):
        body, _, comment = line.partition("#")
        if body.strip():
            # A claim line. Its trailing text is a reason, never a marker.
            # An active claim suspends a code-declared runner-conditional entry
            # for this release (e.g. when a judged key like baseline_cost moves).
            claimed_name = body.strip()
            if claimed_name in RUNNER_CONDITIONAL_4183 or claimed_name in RUNNER_CONDITIONAL_4952:
                out.pop(claimed_name, None)
            continue
        note = comment.strip()
        if not note.startswith(MAY_DRIFT_MARKER):
            continue
        rest = note[len(MAY_DRIFT_MARKER):].strip()
        name, _, reason = rest.partition("--")
        if name.strip():
            out[name.strip()] = reason.strip() or "no reason given"
    return out


def may_drift_error(
    may_drift: dict[str, str], claims: dict[str, list[str]]
) -> str | None:
    """Why the may-drift list is not usable - None when it is.

    Two rules, and both exist to stop the category becoming a way to launder
    a real regression:

    * it may only name fixtures in ``MAY_DRIFT_ALLOWED``: the five in
      ``SENSITIVE`` this script declares non-reproducible, plus the
      owner-sanctioned ``RUNNER_CONDITIONAL_1208`` movers (ruling #1208
      comment 208bed25, with its removal condition in each entry) and
      the ``RUNNER_CONDITIONAL_1207`` set (owner directive #1207 comment
      c1329fe, same removal condition). Anywhere else, a moved fixture
      is the branch's doing and has to be claimed;
    * a name cannot be both claimed and may-drift, because the two say
      different things about the same scenario and only one can be checked.
    """
    stray = sorted(set(may_drift) - set(MAY_DRIFT_ALLOWED))
    if stray:
        return (
            "MAY-DRIFT OUT OF SCOPE: {file} marks\n"
            "{stray} as may-drift, but that category exists only for the\n"
            "fixtures this gate declares non-reproducible across BLAS\n"
            "builds ({sensitive}) plus the owner-sanctioned #1208 movers\n"
            "({ruled}), the #1207 directive's set ({ruled1207}) and the\n"
            "#4183/#4952/#5030 code-declared sets ({ruled4183}; {ruled4952};\n"
            "{ruled5030}).\n"
            "Everywhere else a moved fixture is this branch's doing and is\n"
            "judged per release -- claim it with a reason, or find out why\n"
            "it moved. Widening this category would let a real regression\n"
            "through under a permanent exemption."
        ).format(
            file=CLAIM_FILE,
            stray=", ".join(stray),
            sensitive=", ".join(SENSITIVE),
            ruled=", ".join(RUNNER_CONDITIONAL_1208),
            ruled1207=", ".join(RUNNER_CONDITIONAL_1207),
            ruled4183=", ".join(RUNNER_CONDITIONAL_4183),
            ruled4952=", ".join(RUNNER_CONDITIONAL_4952),
            ruled5030=", ".join(RUNNER_CONDITIONAL_5030),
        )
    both = sorted(set(may_drift) & set(claims))
    if both:
        return (
            "CLAIMED AND MAY-DRIFT: {file} lists\n"
            "{both} as both. A claim asserts the scenario moved and goes\n"
            "stale when it does not; may-drift asserts nothing either way.\n"
            "Pick one -- may-drift for the sensitive fixtures, a claim for\n"
            "everything else."
        ).format(file=CLAIM_FILE, both=", ".join(both))
    return None


def may_drift_coverage_error(
    may_drift: dict[str, str], claims: dict[str, list[str]],
    declared: str | None, version: str,
) -> str | None:
    """Why an allowed name is neither may-drift nor claimed for ``version``.

    The R8-P3 ruling (option (a), under tvofi's "go with the recommended
    alternative" mandate, fix-wave thread 2026-09-24T20:51Z): a name may leave
    the may-drift list only while THIS release claims it, because a name
    cannot be both and a may-drift entry cannot excuse a judged key. A claim
    for another VERSION expires with the stamp, so it covers nothing. That is
    exactly the state a stamp leaves when it deletes a branch's claim without
    restoring the may-drift entry the branch suspended for it: v6.7.8 deleted
    R9-F2.3's wood_coil claim and left the entry suspended, whose note
    promised a restore "verbatim, when the stamp empties the list" -- a
    promise no instrument read, and main went red on it. This check is that
    instrument, and ``--claims-only`` runs it on the post-stamp tree, which
    is the path the stamp's own self-check execs before anything is pushed.

    Public on purpose: tests/entities.py pins it, and pins the call sites.
    """
    covered = set(may_drift) | (set(claims) if declared == version else set())
    uncovered = sorted(set(MAY_DRIFT_ALLOWED) - covered)
    if not uncovered:
        return None
    return (
        "MAY-DRIFT UNCOVERED: {file} claims-for {declared} while this tree "
        "is VERSION {version}, and {uncovered} is in the may-drift "
        "category's allowed names but is neither a may-drift entry nor a "
        "claim for THIS release. A stamp that emptied the claim list owes "
        "every suspended may-drift entry back, verbatim; a branch that "
        "suspends an entry for its own claim must carry that claim, for "
        "this VERSION, or restore the entry. The R8-P3 ruling scoping the "
        "category is enforced here because --claims-only is the check the "
        "stamp's self-check runs on the post-stamp tree, before the push."
    ).format(
        file=CLAIM_FILE,
        declared=declared or "(no stamp)",
        version=version or "(no VERSION file)",
        uncovered=", ".join(uncovered),
    )


def claim_version_error(repo: str) -> str | None:
    """Why the claim file is not stamped for this tree — None when it is.

    Public on purpose: tests/entities.py calls it too, so the rule holds in
    every GOLDEN_MODE, including the strict runs where run.sh skips this
    script entirely because the comparison ref is unreachable.
    """
    version = _repo_version(repo)
    declared, _ = _claimed(repo)
    if not version:
        return (
            f"NO VERSION FILE: {VERSION_FILE} is missing or empty, so the\n"
            f"claim file in {CLAIM_FILE} cannot be checked against the\n"
            "release it belongs to. Restore VERSION."
        )
    # Equality alone is not enough: `claims-for: next` in a tree whose
    # VERSION also reads `next` would match itself and pass, and a stamp
    # that is not a release number expires on nothing.
    if not _looks_like_version(version):
        return (
            f"MALFORMED VERSION: {VERSION_FILE} reads '{version}', which is\n"
            f"not an X.Y.Z release number, so the '{CLAIM_VERSION_MARKER}'\n"
            f"stamp in {CLAIM_FILE} cannot be tied to a release. Fix\n"
            f"{VERSION_FILE} first."
        )
    if declared == version:
        return None
    if declared is None:
        head = (
            f"UNSTAMPED CLAIM FILE: {CLAIM_FILE} declares no release,\n"
            f"and this tree is v{version}. Every claim file must carry a\n"
            f"'# {CLAIM_VERSION_MARKER} {version}' line of its own."
        )
    elif not _looks_like_version(declared):
        head = (
            f"MALFORMED CLAIM FILE: {CLAIM_FILE} declares\n"
            f"'{CLAIM_VERSION_MARKER} {declared}', which is not a version, and\n"
            f"this tree is v{version}."
        )
    else:
        head = (
            f"STALE CLAIM FILE: {CLAIM_FILE} declares claims for\n"
            f"v{declared} but this tree is v{version}."
        )
    return (
        f"{head} A claim describes one release's diff\n"
        "and does not carry forward. Rewrite the file for this release --\n"
        f"bump the '{CLAIM_VERSION_MARKER}' line and delete claims this release\n"
        "does not move (an empty list is the right answer for a release\n"
        "that moves no goldens)."
    )


def stamp_claims_error(
    claims: dict[str, list[str]], version: str, baseline_version: str
) -> str | None:
    """Why a release commit still carries claims — None when it does not.

    A claim describes exactly one diff. A stamp moves no fixture: it bumps
    VERSION, writes the release notes and re-stamps the claim files, so the
    list it leaves behind belongs to the release just closed and describes a
    diff that is now history. Left in place it becomes every later branch's
    inherited list, and the first branch cut from that main fails
    ``inherited_claims_error`` for a mistake it did not make. That is not
    hypothetical: it is how main went red after v6.3.2, and the branch that
    tripped over it was a one-line import hotfix.

    ``tools/release/stamp.py`` empties the list already. This rule is what
    makes that non-optional, and it fails on the stamp's OWN gate rather
    than on the next contributor's, which is the whole point.

    Fires only when this tree's VERSION is strictly ahead of the baseline's,
    which is what identifies the tree doing the stamping. A branch cut
    before a stamp and compared against a main that has since stamped has a
    version BEHIND the baseline, and may claim whatever its diff earns.
    """
    if not claims:
        return None
    if not (_looks_like_version(version) and _looks_like_version(baseline_version)):
        return None
    mine = tuple(int(part) for part in version.split("."))
    theirs = tuple(int(part) for part in baseline_version.split("."))
    if mine <= theirs:
        return None
    names = textwrap.fill(
        ", ".join(sorted(claims)), width=70, initial_indent="  ",
        subsequent_indent="  ",
    )
    return (
        f"STAMPED WITH CLAIMS: {VERSION_FILE} moves {baseline_version} ->\n"
        f"{version}, so this tree is a release stamp, and a stamp moves no\n"
        f"fixture. {CLAIM_FILE} still claims\n{names}\n"
        "\n"
        "Those claims describe the diff of the release being closed, not this\n"
        "commit. Leaving them makes them the next branch's inherited list and\n"
        "turns main red for whoever forks it next.\n"
        "\n"
        f"Empty the claim list (keep the '# {CLAIM_VERSION_MARKER}' line at\n"
        f"{version} and any '# may-drift:' lines). tools/release/stamp.py does\n"
        "this for you, and stamping by hand is what this check exists to catch."
    )


def parse_claim_map(text: str) -> dict[str, list[str]]:
    """Scenario name -> the reason of EVERY claim line it has, file order.

    Same rule `_claimed` uses on a file, and this is now its only
    implementation. A scenario may carry more than one bare claim line
    (#1255): a fresh claim for an already-claimed scenario is a second
    line, and a map keyed on the name alone kept only the LAST one -- a
    branch that added a claim beside the baseline's own line parsed
    exactly equal to the baseline's single entry, and the added claim was
    invisible to `inherited_claims_error`. The value is every line's
    reason, so map equality is same names AND same lines, count included.
    """
    claims: dict[str, list[str]] = {}
    for line in text.splitlines():
        body, _, comment = line.partition("#")
        name = body.strip()
        if name:
            claims.setdefault(name, []).append(
                comment.strip() or "no reason given"
            )
    return claims


def drop_inherited_claim_lines(text: str, baseline_text: str) -> str | None:
    """Delete bare claim lines when the parsed list matches the baseline.

    Keeps the header, `claims-for:`, and `# may-drift:` lines. Returns
    None when the list is empty or not inherited -- and the parsed map
    carries every line per scenario, so a list that ADDED a line beside
    the baseline's is a rewrite, not an inheritance (#1255). Those are
    not a mechanical rewrite. A file byte-identical to the baseline's was
    never written by this branch: it claims nothing, and emptying it is the
    deletion a merge applies to main (R9-F10.8).
    """
    if text == baseline_text:
        return None
    if inherited_claims_error(
        parse_claim_map(text), parse_claim_map(baseline_text), "baseline"
    ) is None:
        return None
    kept = [line for line in text.splitlines() if not line.partition("#")[0].strip()]
    return "\n".join(kept) + "\n"


def apply_inherited_claims(
    repo: str, *, baseline_dir: str | None = None, ref: str | None = None
) -> str:
    """Empty inherited solver and card claim lists in `repo`.

    `baseline_dir` is a tree that already has both files (tests). `ref`
    is a git revision whose blobs are read with `git show` (CI).

    Refuses outright when the three-dot against `ref` moves nothing a
    claim excuses. Emptying such a branch's list is what carried #569's,
    #633's and (nearly) #653's claims off `main` at squash-merge: the
    branch had no business in that file, and "empty it" is a rewrite of
    someone else's line. Only `ref` can be checked this way -- a
    `baseline_dir` is a tree, not a revision, and the tests that use it
    supply the diff's intent themselves.

    The baseline is the fork point (`fork_point`), as in the guard: on a
    pull request `ref` is main's tip, and a file this branch never wrote is
    byte-identical to its fork point's, not necessarily to the tip's.
    """
    kinds = {CLAIM_FILE: True, CARD_CLAIM_FILE: True}
    if ref:
        try:
            kinds = claim_kinds(three_dot_files(repo, ref))
        except GitAnswerMissing:
            return "skip-cannot-compare"
        if not any(kinds.values()):
            return "skip-moves-nothing-claimable"
    changed = False
    for rel in (CLAIM_FILE, CARD_CLAIM_FILE):
        # A list this branch cannot have written is not its to empty: the
        # emptied file squashes onto the baseline and deletes another lane's
        # claims (#608, #635). Per file kind, the same rule as the guard.
        if not kinds[rel]:
            continue
        path = os.path.join(repo, rel)
        if not os.path.exists(path):
            continue
        if baseline_dir is not None:
            base_path = os.path.join(baseline_dir, rel)
            if not os.path.exists(base_path):
                continue
            baseline = open(base_path).read()
        else:
            if not ref:
                raise ValueError("apply_inherited_claims needs baseline_dir or ref")
            shown = _show_at(repo, fork_point(repo, ref), rel)
            if shown is None:
                continue
            baseline = shown
        new = drop_inherited_claim_lines(open(path).read(), baseline)
        if new is not None:
            open(path, "w").write(new)
            changed = True
    return "changed" if changed else "skip-not-inherited"


def inherited_claims_error(
    claims: dict[str, list[str]],
    baseline_claims: dict[str, list[str]],
    ref: str,
    claim_file: str = CLAIM_FILE,
) -> str | None:
    """Why this tree's claim list is the baseline's — None when it is not.

    The `claims-for:` stamp expires a claim per VERSION *value*, which is
    weaker than the rule it stands for: consecutive commits routinely
    share a version (7b512bc/401db6e/2248f64 at 4.0.0, the ten v4.0.0
    T* merges at 3.16.0), and across those an inherited file carries
    a matching stamp. This is the invariant itself: a claim list that is
    exactly the baseline's — same names, same reason LISTS, line count
    included — was written for the baseline's diff, not for this one.
    Comparing the PARSED claims rather than the file's bytes means a
    comment or whitespace edit cannot launder an inherited list, and the
    multi-value map means neither can a claim ADDED beside the baseline's
    own line (#1255). An empty list claims nothing and is always fine.
    """
    if not claims or claims != baseline_claims:
        return None
    names = ", ".join(sorted(claims))
    return (
        f"INHERITED CLAIMS: {claim_file} claims exactly\n"
        f"what {ref} already claims -- the same {len(claims)} scenario(s),\n"
        "with the same reasons:\n"
        f"  {names}\n"
        "This branch edited the file and kept that list, so the list was\n"
        "written for the baseline's diff and carried forward, not written\n"
        "for this one; whatever it excuses here, it excuses by accident.\n"
        "(The 'claims-for:' stamp cannot catch this: it only expires\n"
        "claims when VERSION changes, and a merge at an unchanged version\n"
        "inherits a matching stamp too.) Rewrite the list for THIS diff --\n"
        "delete what this change does not move, and give what it does move\n"
        "a reason that describes this change. An empty list is the right\n"
        "answer for a change that moves nothing; if this branch claims\n"
        "nothing, restoring the baseline's bytes is the other: a file merged\n"
        "in and never edited claims nothing and passes."
    )


def _claim_lines(text: str) -> list[str]:
    """Bare claim lines, in file order — the rule ``parse_claim_map`` uses."""
    return [ln for ln in text.splitlines() if ln.partition("#")[0].strip()]


def _comment_lines(text: str) -> list[str]:
    """Everything a claim line is not: header prose, the stamp, notes, blanks."""
    return [ln for ln in text.splitlines() if not ln.partition("#")[0].strip()]


def _is_may_drift(line: str) -> bool:
    body, _, note = line.partition("#")
    return not body.strip() and note.strip().startswith(MAY_DRIFT_MARKER)


def _union_comments(
    base: list[str], ours: list[str], theirs: list[str]
) -> list[str] | None:
    """Three-way union of comment lines — theirs first, then ours.

    Comment lines assert nothing: ``_parse_claims`` reads only the first
    ``claims-for:`` out of them and ignores the rest, so keeping both sides
    is always sound. ``theirs`` leads so main's accumulated notes stay in
    their order and this branch's note lands last, which is the resolution
    every seat here wrote by hand. Union is safe *here* and nowhere else in
    this file — see ``merge_claim_file``.
    """
    with tempfile.TemporaryDirectory() as td:
        paths = []
        for name, lines in (("theirs", theirs), ("base", base), ("ours", ours)):
            path = os.path.join(td, name)
            with open(path, "w") as handle:
                handle.write("".join(ln + "\n" for ln in lines))
            paths.append(path)
        proc = subprocess.run(
            ["git", "merge-file", "--union", "-L", "main", "-L", "base",
             "-L", "branch", *paths],
            capture_output=True, text=True,
        )
        if proc.returncode != 0:
            return None
        return open(paths[0]).read().splitlines()


def _reassemble(comments: list[str], claims: list[str]) -> str:
    """Put the resolved claim lines back where the file keeps them.

    Claims sit after the note block and before the ``may-drift`` block, with
    a blank line between. Rebuilding rather than patching is what makes the
    round trip byte-exact when neither side moved a claim.
    """
    if not claims:
        return "".join(ln + "\n" for ln in comments)
    at = len(comments)
    for index, line in enumerate(comments):
        if _is_may_drift(line):
            at = index
            break
    while at and not comments[at - 1].strip():
        at -= 1
    return "".join(ln + "\n" for ln in comments[:at] + claims + comments[at:])


def _claim_blocks(text: str) -> dict[str, list[str]]:
    """Scenario name -> its bare claim lines verbatim, file order.

    ``parse_claim_map``'s grouping, keeping the raw line so a merged file
    carries each side's bytes rather than a re-serialisation of them.
    """
    blocks: dict[str, list[str]] = {}
    for line in _claim_lines(text):
        blocks.setdefault(line.partition("#")[0].strip(), []).append(line)
    return blocks


def _stamp_emptied_side(
    base: str, ours: str, theirs: str,
    base_map: dict, our_map: dict, their_map: dict,
) -> bool:
    """Whether the differing stamps are one side's release stamp over base claims.

    A release stamp moves ``claims-for:`` and deletes every base claim line
    (``tools/release/stamp.py`` ``rewrite_claims``). Post-stamp merges may then
    add new claims for the new release. When exactly one side moved the stamp
    off the base's and is empty, or the base held claims and none remains on
    that side, the per-scenario rule decides. An empty base beside a non-empty
    claim under a different stamp stays refused (indistinguishable from two
    releases adding claims independently). A base line the branch left alone
    takes the deletion. A scenario the branch added stays. A base line edited
    against the deletion, or a new scenario changed differently on both sides,
    is refused. A stamped side retaining a base claim, stamps moved apart, and
    a removed stamp keep the refusal.
    """
    was, mine, main = (_parse_claims(text)[0] for text in (base, ours, theirs))
    if mine == was and main not in (was, None):
        return not their_map or (bool(base_map) and base_map.keys().isdisjoint(their_map))
    if main == was and mine not in (was, None):
        return not our_map or (bool(base_map) and base_map.keys().isdisjoint(our_map))
    return False


def merge_claim_decision(
    base: str, ours: str, theirs: str
) -> tuple[dict[str, list[str]] | None, list[str]]:
    """The per-scenario three-way claim decision, and the scenarios it refuses.

    Returns ``(decided, refused)``: ``decided`` maps each scenario the merge
    keeps to the verbatim lines of the side that decided it, ``refused`` names
    every scenario whose claim lines BOTH sides changed differently, and
    ``decided`` is None when ``refused`` is non-empty or the two sides'
    ``claims-for:`` stamps differ while both sides changed claims: claims
    written for different releases do not merge, while a stamp both sides
    bumped alike is one release, as the stamp's own per-key rule decides, and
    a stamp one side moved while dropping every base claim is a release stamp
    with optional post-stamp claims (``_stamp_emptied_side``). A scenario's
    lines are compared parsed (``parse_claim_map``: same lines, same reasons,
    count included), so whitespace never decides.

    Order is main's (``theirs``) file order, then this branch's new scenarios
    in its own order, so a one-sided change keeps main's layout.
    """
    base_map = parse_claim_map(base)
    our_map = parse_claim_map(ours)
    their_map = parse_claim_map(theirs)
    our_blocks = _claim_blocks(ours)
    their_blocks = _claim_blocks(theirs)
    both_changed = base_map not in (our_map, their_map) and our_map != their_map
    if both_changed and _parse_claims(ours)[0] != _parse_claims(theirs)[0]:
        if not _stamp_emptied_side(base, ours, theirs, base_map, our_map, their_map):
            return None, []
    decided, refused = _decide_per_key(
        base_map, our_map, their_map, our_blocks, their_blocks)
    return (None if refused else decided), refused


def _decide_per_key(
    was_map: dict, our_map: dict, their_map: dict,
    our_blocks: dict[str, list[str]], their_blocks: dict[str, list[str]],
) -> tuple[dict[str, list[str]], list[str]]:
    """The three-way rule, one key at a time: the side that changed it decides.

    A key whose value this branch left alone (``mine == was``), or changed
    exactly as main did (``mine == main``), takes main's lines -- none when
    main deleted it; one main left alone takes this branch's. A key both sides
    changed differently is refused. Claims and ``may-drift`` lines share it,
    because both are value-bearing and both are lost or reinstated alike.
    Order is main's, then this branch's new keys, then keys both deleted.
    """
    decided: dict[str, list[str]] = {}
    refused: list[str] = []
    for name in [*their_blocks, *[n for n in our_blocks if n not in their_blocks],
                 *[n for n in was_map if n not in our_map and n not in their_map]]:
        was, mine, main = was_map.get(name), our_map.get(name), their_map.get(name)
        if mine == main or mine == was:
            lines = their_blocks.get(name)
        elif main == was:
            lines = our_blocks.get(name)
        else:
            refused.append(name)
            continue
        if lines:
            decided[name] = lines
    return decided, refused


def _marker_key(line: str) -> str | None:
    """The key a value-bearing comment line merges under; None for a note.

    Two comment lines bear value: the ``claims-for:`` stamp (``_parse_claims``
    reads it) and a ``may-drift`` entry (``_may_drift`` reads its name, the
    text before ``--``). Every other comment line, an entry's continuation
    lines included, is a note and asserts nothing.
    """
    body, _, note = line.partition("#")
    note = note.strip()
    if body.strip():
        return None
    if note.startswith(CLAIM_VERSION_MARKER):
        return CLAIM_VERSION_MARKER
    if note.startswith(MAY_DRIFT_MARKER):
        name = note[len(MAY_DRIFT_MARKER):].partition("--")[0].strip()
        return f"{MAY_DRIFT_MARKER} {name}"
    return None


def _marker_blocks(text: str) -> dict[str, list[str]]:
    """Marker key -> its value-bearing comment lines verbatim, file order."""
    blocks: dict[str, list[str]] = {}
    for line in text.splitlines():
        key = _marker_key(line)
        if key is not None:
            blocks.setdefault(key, []).append(line)
    return blocks


def merge_marker_decision(
    base: str, ours: str, theirs: str
) -> tuple[dict[str, list[str]], list[str]]:
    """The three-way decision on the stamp and each ``may-drift`` line, and its refusals.

    These lines are comments, but value-bearing: the stamp says which
    release the claims are for and a ``may-drift`` line exempts a fixture.
    So the note union may not decide them: on an overlapping hunk ``git
    merge-file --union`` keeps both sides, reinstating a line one side
    deleted, or a stamp one side bumped from, beside a neighbour the other
    side changed. They merge by the claim rule instead (``_decide_per_key``),
    one key per stamp and per fixture, compared verbatim.
    """
    mine, main = _marker_blocks(ours), _marker_blocks(theirs)
    return _decide_per_key(_marker_blocks(base), mine, main, mine, main)


def merge_claim_file(base: str, ours: str, theirs: str) -> str | None:
    """Resolve a three-way claim-file merge; None when it must refuse.

    Every branch writes its note into the same place in both claim files, so
    every branch that merges main after another one merged conflicts there.
    The notes are comments and union cleanly. The claim list does not, and
    that asymmetry is the whole design:

    A bare claim line is value-bearing — it excuses a golden diff that would
    otherwise fail the gate, and it is written for exactly one diff. A
    two-way union of a branch's list with main's brings back a claim the
    branch deliberately deleted, carrying the other branch's reason, ready to
    excuse a drift this branch caused. ``inherited_claims_error`` cannot
    catch it: the unioned list is no longer *exactly* the baseline's, which
    is the only shape that check fires on. Measured; `tests/entities.py`
    pins it.

    So the list merges three-way, per scenario (``merge_claim_decision``): a
    scenario one side changed takes that side's lines, one neither changed
    keeps its lines, and one a side deleted while the other left it alone
    stays deleted, so no deletion is undone and every kept line was written
    by exactly one side. Where BOTH sides changed one scenario's lines there
    is no rule that says which claim describes which diff, and this returns
    None so git keeps the markers and a human decides. It refuses as well
    when both sides changed claims under different ``claims-for:`` stamps,
    unless the side that moved the stamp holds no claim or the base held claims
    and none remains on that side (a release stamp, optionally followed by
    post-stamp claims; ``_stamp_emptied_side``).
    The stamp and the ``may-drift`` lines merge by the same rule, per
    fixture (``merge_marker_decision``), and the union's copy of them is cut
    to that decision, since an overlapping hunk's union keeps both sides.
    """
    if ours == theirs or base == theirs:
        return ours
    if base == ours:
        return theirs
    decided, _refused = merge_claim_decision(base, ours, theirs)
    markers, marker_refused = merge_marker_decision(base, ours, theirs)
    if decided is None or marker_refused:
        return None
    comments = _union_comments(
        _comment_lines(base), _comment_lines(ours), _comment_lines(theirs)
    )
    if comments is None:
        return None
    keep = {ln for lines in markers.values() for ln in lines}
    comments = [ln for ln in comments if _marker_key(ln) is None or ln in keep]
    merged = _reassemble(comments, [ln for lines in decided.values() for ln in lines])
    return None if merge_claim_defect(merged, decided, base, ours, theirs) else merged


def merge_claim_defect(
    merged: str, decided: dict[str, list[str]], base: str, ours: str, theirs: str
) -> str | None:
    """Why a resolved claim file may not be written — None when it may.

    The driver checks its own output before writing it, because a resolver
    that quietly produces the wrong file is the failure this repository
    keeps re-buying (#523: a job that reported success while repairing
    nothing). Every property here is one a hand resolution preserves.
    ``decided`` is ``merge_claim_decision``'s map; the result's claims must
    be exactly it, and each scenario's lines exactly one side's own. The
    stamp and ``may-drift`` lines must be exactly ``merge_marker_decision``'s,
    in both directions: one the decision keeps is lost, or one it dropped (the
    R8-P3 suspension one side made) came back, and either refuses.
    """
    if not merged or not merged.endswith("\n"):
        return "the result is empty or does not end in a newline"
    if "<<<<<<<" in merged or ">>>>>>>" in merged:
        return "conflict markers survived into the result"
    want = parse_claim_map("".join(ln + "\n" for lines in decided.values() for ln in lines))
    got = parse_claim_map(merged)
    if got != want:
        return (
            "the claim list in the result is not the one the merge decided: "
            f"{sorted(got)} vs {sorted(want)}"
        )
    sides = (parse_claim_map(ours), parse_claim_map(theirs))
    for name, reasons in got.items():
        if not any(side.get(name) == reasons for side in sides):
            return f"the claims for '{name}' are neither side's own"
    if _parse_claims(merged)[0] is None:
        return f"the '{CLAIM_VERSION_MARKER}' stamp did not survive the merge"
    want_md = merge_marker_decision(base, ours, theirs)[0]
    got_md = _marker_blocks(merged)
    if got_md != want_md:
        moved = sorted(n for n in {*got_md, *want_md} if got_md.get(n) != want_md.get(n))
        return f"a may-drift or stamp line was lost or reinstated: {moved}"
    return None


def merge_claim_refusal(base: str, ours: str, theirs: str) -> str:
    """The message the driver prints when it will not resolve a merge."""
    decided, refused = merge_claim_decision(base, ours, theirs)
    _md, marker_refused = merge_marker_decision(base, ours, theirs)
    if refused or marker_refused:
        our_claims = parse_claim_map(ours)
        their_claims = parse_claim_map(theirs)
        lines = "".join(
            f"  {name}: this branch {our_claims.get(name) or '(deleted)'};"
            f" the merge brings in {their_claims.get(name) or '(deleted)'}\n"
            for name in refused
        )
        our_md, their_md = _marker_blocks(ours), _marker_blocks(theirs)
        md_lines = "".join(
            f"  {name}: this branch {our_md.get(name) or '(deleted)'};"
            f" the merge brings in {their_md.get(name) or '(deleted)'}\n"
            for name in marker_refused
        )
        return (
            ("CONFLICTING CLAIMS: both sides rewrote the same scenario's claims\n"
             + lines if refused else "")
            + ("CONFLICTING MAY-DRIFT OR STAMP: both sides rewrote the same\n"
               "fixture's may-drift line or the claims-for: stamp\n"
               + md_lines if marker_refused else "")
            + "A claim excuses one release's golden diff and is written for\n"
            "that diff alone, and a may-drift line exempts its fixture, so no\n"
            "rule says which of two lines is meant. Every other scenario and\n"
            "fixture merges per side. Resolve these by hand: keep the lines\n"
            "that describe THIS branch's diff and delete the rest."
        )
    if decided is None:
        return (
            f"CONFLICTING CLAIMS: both sides changed claims under different\n"
            f"'{CLAIM_VERSION_MARKER}' stamps (base {_parse_claims(base)[0]},"
            f" this branch {_parse_claims(ours)[0]}, incoming"
            f" {_parse_claims(theirs)[0]}), so they describe different\n"
            "releases' diffs. Resolve it by hand: keep the claims that\n"
            "describe THIS branch's diff and delete the rest."
        )
    return (
        "UNVERIFIED MERGE: the resolved claim file did not survive its own\n"
        "checks, so it was not written. Resolve this merge by hand."
    )


def gitattributes_error(repo: str, text: str | None = None) -> str | None:
    """Why ``.gitattributes`` does not route both claim files — None when it does."""
    if text is None:
        path = os.path.join(repo, GITATTRIBUTES_FILE)
        text = open(path).read() if os.path.exists(path) else ""
    routed = set()
    for line in text.splitlines():
        fields = line.strip().split()
        if not fields or fields[0].startswith("#"):
            continue
        if f"merge={MERGE_DRIVER_NAME}" in fields[1:]:
            routed.add(fields[0])
    missing = [f for f in (CLAIM_FILE, CARD_CLAIM_FILE) if f not in routed]
    if not missing:
        return None
    return (
        f"UNROUTED CLAIM FILE: {GITATTRIBUTES_FILE} does not send\n"
        + "".join(f"  {name}\n" for name in missing)
        + f"to the '{MERGE_DRIVER_NAME}' merge driver, so every branch that\n"
        "merges main after another branch merged conflicts there by hand.\n"
        f"Add '<path> merge={MERGE_DRIVER_NAME}' for each file listed above."
    )


def install_merge_driver(repo: str) -> str:
    """Configure the claim-file merge driver in ``repo``, and verify the write.

    Git never clones config, so `.gitattributes` alone cannot carry a custom
    driver. Two things make that tolerable. A worktree shares the checkout's
    common `.git/config`, so one install covers every worktree cut from it;
    and with no driver configured git falls back to its ordinary text merge,
    which is exactly today's behaviour — committing `.gitattributes` can
    therefore never make a clone worse than it already is.
    """
    want = {
        f"merge.{MERGE_DRIVER_NAME}.name":
            "union claim-file notes; refuse a scenario both sides rewrote",
        f"merge.{MERGE_DRIVER_NAME}.driver":
            "python3 tests/env_drift.py --merge-claim-file %O %A %B %L %P",
    }

    def _read(key: str) -> str:
        return subprocess.run(
            ["git", "config", "--get", key], cwd=repo,
            capture_output=True, text=True,
        ).stdout.strip()

    already = True
    for key, value in want.items():
        if _read(key) == value:
            continue
        already = False
        subprocess.run(
            ["git", "config", key, value], cwd=repo,
            capture_output=True, text=True, check=True,
        )
    # Read back rather than trust the writes. An installer that reports
    # success while configuring nothing is the same defect as an autofix job
    # that reports success while repairing nothing (#523).
    for key, value in want.items():
        got = _read(key)
        if got != value:
            raise RuntimeError(
                f"install_merge_driver set {key} and git reports {got!r}, "
                f"not {value!r}; the driver is NOT installed"
            )
    return "already-installed" if already else "installed"


def run_merge_driver(base_path: str, ours_path: str, theirs_path: str,
                     marker_size: str = "7", pathname: str = "") -> int:
    """git merge driver: resolve into ``ours_path``, or leave a conflict there.

    Git hands the driver ``ours`` in %A and expects the result there; on a
    refusal it does *not* write markers itself, so this does, and the merge
    then looks exactly as it does with no driver installed.
    """
    base = open(base_path).read()
    ours = open(ours_path).read()
    theirs = open(theirs_path).read()
    label = pathname or ours_path
    merged = merge_claim_file(base, ours, theirs)
    if merged is None:
        subprocess.run(
            ["git", "merge-file", f"--marker-size={marker_size}",
             "-L", f"{label} (this branch)", "-L", f"{label} (merge base)",
             "-L", f"{label} (incoming)", ours_path, base_path, theirs_path],
            capture_output=True, text=True,
        )
        print(f"MERGE-CLAIM: refused {label}\n{merge_claim_refusal(base, ours, theirs)}",
              file=sys.stderr)
        return 1
    with open(ours_path, "w") as handle:
        handle.write(merged)
    # Verify the write itself. `apply_inherited_claims`' sibling defect was a
    # rewrite that returned silently when it matched nothing; a driver that
    # reports a clean merge it did not write is the same failure, one step
    # closer to the tree.
    written = open(ours_path).read()
    if written != merged:
        print(f"MERGE-CLAIM: refused {label}\nWRITE NOT VERIFIED: the resolved "
              "file on disk is not the one that was merged.", file=sys.stderr)
        return 1
    print(f"MERGE-CLAIM: resolved {label}", file=sys.stderr)
    return 0

#: Test files whose contents decide what a capture PRODUCES, so a diff
#: touching one of them can move a fixture with no production line changed.
#: Derived from what ``capture_tree`` imports out of the tree under test --
#: ``golden.py`` itself, the scenario inputs it reads at module level, and the
#: fakes ``capture_config_flow`` builds the flow against -- rather than from a
#: judgement about which tests matter.
#:
#: #547 is the measurement. Seeding options in ``capture_config_flow`` moved
#: the ``config_flow`` fixture against the merge base while the three-dot
#: touched no production file at all, and the two checks then contradicted
#: each other: the drift comparison demanded a claim, and the record-PR guard
#: below refused it. Extend this tuple the same way -- from an import that
#: reaches a capture, with the drift actually measured -- never to quiet a
#: failure.
CAPTURE_SOURCES = (
    "tests/golden.py",
    "tests/profiles.py",
    "tests/harness.py",
)


def justifies_solver_claim(path: str) -> bool:
    """Whether ``path`` can move a solver golden this claim file excuses."""
    return (
        path.startswith("custom_components/heatpump_optimizer/")
        and path.endswith(".py")
    ) or path in CAPTURE_SOURCES


def justifies_card_claim(path: str) -> bool:
    """Whether ``path`` can move a card state this claim file excuses."""
    return path == CARD_JS


def moves_solver_claimable(changed: list[str]) -> bool:
    """Could this three-dot have moved a solver golden ``CLAIM_FILE`` excuses?"""
    return any(justifies_solver_claim(p) for p in changed)


def moves_card_claimable(changed: list[str]) -> bool:
    """Could this three-dot have moved a card state ``CARD_CLAIM_FILE`` excuses?"""
    return any(justifies_card_claim(p) for p in changed)


def moves_claimable(changed: list[str]) -> bool:
    """Could this three-dot have moved anything a claim excuses?"""
    return moves_solver_claimable(changed) or moves_card_claimable(changed)


#: Every path ``tools/release/stamp.py`` writes, and nothing else: its
#: docstring's "What it writes" list, which ``git add`` in its main names.
#: The D6 register is on it because the stamp re-records it through its own
#: generator (claims.py, rule "register"): one register row (C42) is a
#: snapshot of VERSION, and ``tests/harness_headers.py`` re-runs that
#: generator and reds when the committed register is not what it produces, so
#: a stamp that moved VERSION and left the register behind is exactly the
#: stale register this write set must let a stamp repair.
STAMP_WRITES = frozenset({
    VERSION_FILE,
    os.path.join("custom_components", "heatpump_optimizer", "manifest.json"),
    CARD_JS,
    "RELEASE_NOTES.md",
    CLAIM_FILE,
    CARD_CLAIM_FILE,
    os.path.join("dev", "audit", "rounds", "round4", "D6", "claims.json"),
    os.path.join("dev", "audit", "rounds", "round4", "D6", "claims.md"),
})


def release_stamp_holds(
    changed: list[str],
    solver: dict[str, list[str]],
    card: dict[str, list[str]],
    stamp: tuple[str, str, str | None, str | None, int] | None,
) -> bool:
    """Whether this three-dot is a release stamp that left the claims as a stamp must.

    ``stamp`` is (VERSION here, VERSION at the baseline, ``claims-for:`` of
    the solver file, ``claims-for:`` of the card file, HEAD's parent count);
    None asks nothing.

    A stamp empties both lists -- the claims describe the release it closes
    -- and on a push to `main` its baseline is the commit before it, whose
    lists are the ones it deleted. Judged as a branch, that is the
    foreign-deletion refusal, because the stamp touches the card and no
    solver path: v6.5.0 (4148299) and v6.6.0 (2d1b2ea) went red exactly so.
    So a stamp is recognised by everything it does and nothing more: VERSION
    strictly ahead of the baseline's (the identification `stamp_claims_error`
    already uses), both ``claims-for:`` lines at that VERSION, both lists
    EMPTY -- a partial deletion is not a stamp's output -- and a three-dot
    inside `STAMP_WRITES`, so a change that also moves any other file keeps
    every per-file rule.

    And HEAD has exactly ONE parent. The clauses above describe a stamp's
    content, and a pull request can forge all of it -- `pr-contract` refuses
    a VERSION edit on the pull request, but this rule runs on other refs too.
    What it cannot forge is the shape: a stamp is
    pushed straight to `main` as a single-parent commit, while a pull
    request's CI runs on its `refs/pull/N/merge` ref and reaches `main` as a
    merge commit, both two-parent. A graft root in a shallow clone reads as
    zero parents and is refused with them.
    """
    if stamp is None or solver or card:
        return False
    version, baseline_version, declared_solver, declared_card, parents = stamp
    if parents != 1:
        return False
    if not (_looks_like_version(version) and _looks_like_version(baseline_version)):
        return False
    if tuple(map(int, version.split("."))) <= tuple(map(int, baseline_version.split("."))):
        return False
    if declared_solver != version or declared_card != version:
        return False
    return bool(changed) and set(changed) <= STAMP_WRITES


def stamp_ref_allows(environ: dict[str, str]) -> bool:
    """Whether this run is on a ref a release stamp can be the HEAD of.

    `release_stamp_holds` recognises a stamp by content and by a single
    parent, and the parent count answers "not a pull request" only for the
    `pull_request` run, whose HEAD is the two-parent `refs/pull/N/merge`. A
    `workflow_dispatch` on the pull request's BRANCH checks out its tip -- an
    ordinary one-parent commit -- and `closures-autofix` dispatches exactly
    that, as can anyone by hand, with tests.yml's dispatch arm comparing it
    against the merge base. A branch commit forging a stamp's content then
    passed the claims rule on that run while its `pull_request` run refused
    it. A stamp is pushed to `main`, so inside Actions the ref must be
    `refs/heads/main`: a push, the nightly and a dispatch on main all carry
    it; a branch dispatch and a pull request do not. Outside Actions (no
    GITHUB_ACTIONS) nothing says which ref this is, and the content and
    parent clauses stand alone as before.
    """
    if environ.get("GITHUB_ACTIONS") != "true":
        return True
    return environ.get("GITHUB_REF") == "refs/heads/main"


def claim_kinds(changed: list[str]) -> dict[str, bool]:
    """Which claim file this three-dot may have written for: file -> bool.

    The two files excuse different fixtures moved by different paths, so
    the question is asked per file, never per branch. A branch that moves a
    solver file and no card file can have written the solver list and cannot
    have written the card list -- and `main` legitimately carries card claims
    between a card merge and the next stamp, so the first solver branch after
    one inherits a card list it must leave exactly as found. Judging that
    list as the branch's own is what refused W5-G9 for #735's six claims and
    offered it the one remedy #662 exists to refuse: empty a list someone
    else wrote, which a squash then applies to `main`.
    """
    return {
        CLAIM_FILE: moves_solver_claimable(changed),
        CARD_CLAIM_FILE: moves_card_claimable(changed),
    }


def foreign_claim_file_error(
    claim_file: str, claims: dict[str, list[str]],
    baseline: dict[str, list[str]], cannot: str
) -> str | None:
    """Why a three-dot that cannot move what ``claim_file`` excuses changed it.

    None when the file's parsed list is the baseline's. Same rule as
    `record_pr_claims_error`, per file: the branch has nothing to say about
    that file, so it leaves it as found -- in either direction.
    """
    if claims == baseline:
        return None
    return (
        f"RECORD PR CLAIMS: {claim_file} differs from the baseline's list, but "
        f"this branch's three-dot cannot move {cannot}, so it cannot have "
        "written that list for this diff. It is about to add or DELETE a claim "
        "it did not write -- and a squash-merge applies that deletion to the "
        "baseline. Restore the file to the baseline's content."
    )


def claims_hygiene_verdict(
    changed: list[str],
    solver: dict[str, list[str]],
    card: dict[str, list[str]],
    base_solver: dict[str, list[str]],
    base_card: dict[str, list[str]],
    ref: str,
    stamp: tuple[str, str, str | None, str | None, int] | None = None,
    carried: frozenset[str] = frozenset(),
) -> str | None:
    """The claim-file rule for one three-dot, per file kind. None when it holds.

    For each claim file: if the three-dot can move what that file excuses, an
    inherited list -- the baseline's, name for name and reason for reason --
    is refused, because it was written for another diff; if it cannot, the
    file must be exactly as found. A three-dot that can move neither is the
    record-PR case and keeps its own rule and message. A release stamp, by
    `release_stamp_holds`, owes the lists empty and nothing else.

    ``carried`` names the claim files byte-identical to the fork point's:
    the branch never wrote them, which is the no-claim state
    (`claim-files.md`), so neither rule has anything to judge there. Lines
    in such a file excuse nothing (`judge_drift`). Keyed on the bytes, not
    the parsed list, so an edit that keeps the baseline's list is still
    the inherited list it always was (R9-F10.8).
    """
    if release_stamp_holds(changed, solver, card, stamp):
        return None
    kinds = claim_kinds(changed)
    if not any(kinds.values()):
        return record_pr_claims_error(changed, solver, card, base_solver, base_card)
    for claim_file, claims, baseline, cannot in (
        (CLAIM_FILE, solver, base_solver, "a solver golden"),
        (CARD_CLAIM_FILE, card, base_card, "a card state"),
    ):
        if claim_file in carried:
            inherited = None
        elif kinds[claim_file]:
            inherited = inherited_claims_error(claims, baseline, ref, claim_file)
        else:
            inherited = foreign_claim_file_error(claim_file, claims, baseline, cannot)
        if inherited:
            return inherited
    return None


def record_pr_claims_error(
    changed: list[str],
    solver_claims: dict[str, list[str]],
    card_claims: dict[str, list[str]],
    baseline_solver: dict[str, list[str]] | None = None,
    baseline_card: dict[str, list[str]] | None = None,
) -> str | None:
    """Why a docs/roster three-dot changed a claim file — None when it did not.

    If the three-dot touches neither integration Python nor the bundled
    card, it cannot have moved a claimed fixture, so it must leave both
    files EXACTLY AS IT FOUND THEM -- in either direction.

    The rule used to be "both lists must be empty", and that is the same
    rule whenever the baseline claims nothing, which is why every existing
    case still reads the same. It is wrong the moment the baseline claims
    something: these files are shared state that outlives the branch, and
    a squash-merge applies the branch's deletion to `main`. Measured three
    times -- #608 deleted #569's claims, #635 deleted #633's, and #658
    would have deleted #653's `config_flow` line, which is what stopped it.
    A change that moves no fixture has nothing to say about anyone's claim.
    The loss is this branch shape's: a file a fixture-moving branch never
    wrote is carried untouched too (`claims_hygiene_verdict`).
    """
    if moves_claimable(changed):
        return None
    base_solver = {} if baseline_solver is None else baseline_solver
    base_card = {} if baseline_card is None else baseline_card
    if solver_claims == base_solver and card_claims == base_card:
        return None
    if not base_solver and not base_card:
        return (
            "RECORD PR CLAIMS: three-dot touches neither card nor solver "
            "fixtures, so both claim lists must be empty. Empty the lists."
        )
    return (
        "RECORD PR CLAIMS: three-dot touches neither card nor solver "
        "fixtures, so both claim files must be left exactly as this branch "
        "found them. They differ from the baseline's, which means this "
        "branch is about to add or DELETE a claim it did not write -- and a "
        "squash-merge applies that deletion to the baseline. Restore the "
        "files to the baseline's content."
    )


class GitAnswerMissing(RuntimeError):
    """A git command this function needed did not answer."""


def three_dot_files(repo: str, ref: str) -> list[str]:
    """Paths in ``ref...HEAD`` plus uncommitted work, same shape as closure.py.

    Raises ``GitAnswerMissing`` when a git command exits non-zero. Reading
    ``stdout`` without ``returncode`` returned an EMPTY list for a failure and
    for a genuinely unchanged tree alike, and the caller reads empty as "no file
    needs a claim". Measured: a ref that RESOLVES but shares no history with
    HEAD -- a shallow clone with graft roots is exactly that, and this
    repository's own handover records the shape as trap 11 -- makes
    ``git diff ref...HEAD`` exit 128 with "no merge base", and
    ``check_claims_hygiene`` then returned None, which is its all-clear.
    The caller's ``_rev`` guard does not cover it: ``_rev`` asks whether the ref
    resolves, and this ref does.
    """
    files: list[str] = []
    for args in (
        ["git", "diff", "--no-renames", "--name-only", f"{ref}...HEAD"],
        ["git", "diff", "--no-renames", "--name-only", "HEAD"],
        ["git", "ls-files", "--others", "--exclude-standard"],
    ):
        proc = subprocess.run(args, cwd=repo, capture_output=True, text=True)
        if proc.returncode != 0:
            raise GitAnswerMissing(
                f"{' '.join(args)} exited {proc.returncode}: "
                f"{proc.stderr.strip().splitlines()[-1] if proc.stderr.strip() else 'no message'}"
            )
        files += [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    return sorted(set(files))


def stale_claims_judged(repo: str, ref: str) -> bool:
    """May THIS branch be failed for a stale claim it did not write?

    Only if its three-dot could have moved something a claim excuses. A
    claim goes stale between two commits that are both behind a
    documentation branch; failing that branch leaves it one remedy --
    delete the line -- and a squash applies the deletion to the baseline.
    An unanswerable three-dot judges, because a gate that cannot read the
    diff must not quietly stop failing.
    """
    try:
        return moves_solver_claimable(three_dot_files(repo, ref))
    except GitAnswerMissing:
        return True


#: The line an instance report on issue #996 opens with, at column 0. The
#: fail-fast arm below tells a seat to post one per recorded instance, and
#: tests/issue996_count.py counts exactly these lines to decide whether the
#: third instance -- the trigger that re-opens the declined claim-grammar
#: decision -- has landed. A quoted, indented or mid-line marker records
#: nothing, so discussion around a report never inflates the tally; the
#: message this module prints therefore shows the marker inside prose and
#: never at column 0.
RUNNER_CONDITIONAL_INSTANCE_MARKER = "996-instance:"

#: How many recorded instances the 2026-09-13 decision priced before
#: declining the grammar extension: v5.1.7's search-path chaos and #992's
#: valve_storage_small_tank, both seeded into the #996 thread as marker
#: lines. The thread is the ledger; this constant is only the threshold.
RUNNER_CONDITIONAL_REOPEN_AT = 3


def branch_authored_stale_claims(
    stale: list[str], claims: dict[str, list[str]],
    baseline_claims: dict[str, list[str]]
) -> list[str]:
    """Which stale claims this branch itself wrote -- the #996 arm's input.

    A stale claim is runner-conditional news only when the branch wrote the
    line: the line exists because the branch's own evidence expected drift,
    and this capture found none. A claim the baseline already carries --
    same name, same reason lines -- was written for another diff; that is
    yesterday's staleness, it keeps the generic message, and an exactly
    inherited list never gets this far (`inherited_claims_error` refuses it
    first, in the modes that check). A rewritten or ADDED reason line is a
    rewritten claim (#1255's parse), so it counts as authored; a baseline
    with no claim file at all cannot have written any of them.
    """
    return [n for n in stale if baseline_claims.get(n) != claims.get(n)]


def authored_claims(
    claims: dict[str, list[str]], baseline_claims: dict[str, list[str]]
) -> dict[str, list[str]]:
    """The claims this branch wrote: every scenario whose reason LIST is not
    the fork point's. A line merged in from the baseline described the
    baseline's diff; an added or rewritten reason line is authored (#1255's
    parse), and so the whole scenario is."""
    return {n: r for n, r in claims.items() if baseline_claims.get(n) != r}


def runner_conditional_error(name: str, ref: str) -> str:
    """The fail-fast message for a branch-authored stale claim (#996).

    PR #992's third review round established the protocol -- the runner is
    the judge of record -- but nothing in the gate said so at the moment of
    failure, so the fact arrived as a generic STALE CLAIM(S) red and seats
    burned review rounds discovering it was runner-conditional chaos. This
    message is the pre-agreed decision tree instead: name the class, name
    the decision, and forbid the retry loop -- re-adding the claim cannot
    make the drift real on the runner, it only re-fails the gate. Step 1
    names the shape claim, the grammar the #996 decision landed once the
    instance count crossed ``RUNNER_CONDITIONAL_REOPEN_AT``: drift of one
    direction whose fixture SET is the host's is claimed by its shape.
    A stale shape claim is not a fixture the runner failed to reproduce: no
    leaf anywhere moved in it on this host, so it gets its own message.
    """
    if name.startswith(SHAPE_CLAIM_MARKER):
        return (
            f"SHAPE CLAIM MATCHED NOTHING: no leaf of any fixture captured\n"
            f"against {ref}, may-drift fixtures included, moved in\n  {name}\n"
            "A shape claim must hold on every host it runs on, so its shape has\n"
            "to be one the change produces everywhere, not one host's subset.\n"
            "If this host's leaves moved in another shape, the claim is too\n"
            "narrow; if nothing moved, the change no longer does what the\n"
            "claim says -- remove it."
        )
    return (
        f"RUNNER-CONDITIONAL CANDIDATE (#996 class): this branch's own\n"
        f"claim for {name} matched nothing the capture found against {ref}.\n"
        "If a dev box showed drift for it, that drift is BLAS-build-conditional,\n"
        "not a property of the diff (issue #996). DECISION TREE, pre-agreed:\n"
        "  1. remove the claim -- the runner is the judge of record. If the\n"
        "     drift has ONE direction on every host and only the SET of\n"
        "     fixtures it lands on varies, claim its shape instead: one\n"
        f"     `{SHAPE_CLAIM_MARKER} <leaf paths> <from> -> <to>` line\n"
        "     (claim-files.md), which holds whichever fixtures move;\n"
        "  2. post the instance on issue #996 with BOTH captures' numbers\n"
        "     (the dev box's and the runner's), one marker line per\n"
        f"     instance, at column 0: {RUNNER_CONDITIONAL_INSTANCE_MARKER}\n"
        "     <scenario> -- <numbers>;\n"
        "  3. do NOT re-add this fixture's claim -- it cannot make the drift\n"
        "     real where it was absent, and only re-fails the gate. Count the\n"
        "     recorded instances with `python3 tests/issue996_count.py`."
    )


def check_claims_hygiene(repo: str, ref: str) -> str | None:
    """Inherited lists and the record-PR empty rule, or None when both hold."""
    if _rev(repo, ref) is None:
        return f"cannot resolve {ref}"
    # The branch's OWN claim list is read from the PR head when CI names one
    # (CLAIM_HEAD), not from the checkout -- which is the synthetic merge tree
    # on a pull_request event, where a no-drift branch's list resolves to the
    # baseline's and falsely reads as inherited (#1359/#1356's deadlock).
    #
    # The BASELINE that list is compared against is its own fork point,
    # `git merge-base <ref> <claim_head>` -- never `ref` itself. On a
    # pull_request `ref` is main's TIP, not the branch's merge base, so a
    # branch that touched no claim file while main moved the list after the
    # fork reads as that branch's own authorship against it and is refused
    # with RECORD PR CLAIMS (#1361/#1357/#1360). Both sides of one comparison
    # have to come from one commit; `ref` keeps its other meaning as the
    # drift-capture baseline above, so only the claim baseline is re-pointed
    # here. An unresolvable merge base falls back to `ref`, which is the read
    # this check made before the head read existed.
    claim_head = os.environ.get("CLAIM_HEAD", "").strip()
    claim_base = ref
    text_head: str | None = None
    if claim_head and _rev(repo, claim_head) is not None:
        text_head = claim_head
        declared_solver, solver = _claimed_full_at(repo, claim_head, CLAIM_FILE)
        declared_card, card = _claimed_full_at(repo, claim_head, CARD_CLAIM_FILE)
        parent = _parent_count(repo, claim_head)
        claim_base = _merge_base(repo, ref, claim_head) or claim_base
    else:
        declared_solver, solver = _claimed(repo, CLAIM_FILE)
        declared_card, card = _claimed(repo, CARD_CLAIM_FILE)
        parent = _parent_count(repo)
    stamp = (
        _repo_version(repo), (_show_at(repo, ref, VERSION_FILE) or "").strip(),
        declared_solver, declared_card, parent,
    ) if stamp_ref_allows(dict(os.environ)) else None
    base_solver = _claimed_at(repo, claim_base, CLAIM_FILE)
    base_card = _claimed_at(repo, claim_base, CARD_CLAIM_FILE)
    # Byte-identical to the base this list is judged against: never written.
    carried = frozenset(
        rel for rel in (CLAIM_FILE, CARD_CLAIM_FILE)
        if _claim_text(repo, text_head, rel) == _show_at(repo, claim_base, rel)
    )
    # An unanswerable comparison is not a clean one. Returning None here would
    # be the gate reporting "no claim owed" about a tree it could not read.
    # It is computed FIRST because it decides which rule applies: a three-dot
    # that moves nothing claimable owes the files unchanged, and "unchanged"
    # is exactly what `inherited_claims_error` refuses. Running that check on
    # such a branch is the contradiction that stopped #658 -- byte-identical
    # is red, and emptied deletes another lane's line.
    try:
        changed = three_dot_files(repo, ref)
    except GitAnswerMissing as exc:
        return (
            f"CANNOT COMPARE: {exc}\n"
            f"'{ref}' resolves, but the three-dot comparison against HEAD could\n"
            "not be computed, so no statement about claims can be made from it.\n"
            "A shallow clone is the usual cause: git fetch --unshallow origin."
        )
    return claims_hygiene_verdict(
        changed, solver, card, base_solver, base_card, ref, stamp=stamp,
        carried=carried,
    )


def self_comparison_error(ref: str, head: str) -> str:
    """The message for a run whose comparison ref resolves to HEAD."""
    return (
        f"SELF-COMPARISON: '{ref}' resolves to {head[:12]}, which is HEAD.\n"
        "Comparing this tree against itself proves nothing: the two\n"
        "captures are identical by construction, so no drift can ever be\n"
        f"reported and every claim in {CLAIM_FILE} is\n"
        "stale by definition -- a gate that cannot fail is not a gate.\n"
        "Point the comparison ref at the commit this tree should be\n"
        "measured against -- the merge-base with the target branch for a\n"
        "PR, HEAD^1 for a push to main -- and fail the run if that commit\n"
        "cannot be resolved instead of falling back to HEAD."
    )


def excusing_claims(
    repo: str, ref: str, claims: dict[str, list[str]]
) -> dict[str, list[str]]:
    """The claims that may excuse a drift here: only the lines this branch
    wrote (`authored_claims` against `fork_point`). A line merged in from
    main described the claiming merge's diff; excusing a scenario by its
    name here is #213's hole -- whatever it excuses, it excuses by accident
    (R9-F10.8). `judge_drift` and the staleness rule read this map.
    """
    return authored_claims(
        claims, _claimed_at(repo, fork_point(repo, ref), CLAIM_FILE))


def judge_drift(branch: dict[str, object], baseline: dict[str, object],
                claims: dict[str, list[str]], may_drift: dict[str, str],
                ref: str) -> tuple[int, list[str], list[str]]:
    """The drift verdict over two captures: (unclaimed drifts, claimed, may-drift).

    Lifted out of main() so a check can import it (R9 D7-s1-02): deleting
    the leaf comparison inside main() left every runnable check green, since
    nothing could reach a verdict that lived only in `__main__`.
    """
    drifted = 0
    claimed_hits = []
    may_drift_hits: list[str] = []
    shapes = shape_claims(claims)
    shape_hits: set[str] = set()
    for name in sorted(set(branch) | set(baseline)):
        if name not in baseline:
            # Added by this branch, so there is nothing to compare --
            # but a PR that adds a scenario may still have claimed it,
            # and a claim that goes unrecorded here reads as stale.
            if name in claims:
                claimed_hits.append(name)
                print(f"  CLAIMED {name}: added by this branch, no baseline "
                      f"on {ref} ({'; '.join(claims[name])})")
            else:
                print(f"  new   {name}: no baseline on {ref} (added by this branch)")
            continue
        if name not in branch:
            if name in claims:
                claimed_hits.append(name)
                print(f"  CLAIMED {name}: removed ({'; '.join(claims[name])})")
            else:
                drifted += 1
                print(f"  DRIFT {name}: scenario removed by this branch")
            continue
        diffs, loose, matched = shaped_leaves(
            name, baseline[name], branch[name], shapes)
        shape_hits |= matched
        if not diffs and name in may_drift:
            # Not "ok": nothing was proved. This machine's solve of a
            # non-reproducible fixture simply did not land on the part
            # the change touches, and another machine's may.
            print(f"  may-drift {name}: did not move here ({may_drift[name]})")
        elif not diffs:
            print(f"  ok    {name} is byte-identical to {ref} here")
        elif name in may_drift:
            judged_diffs = may_drift_judged_diffs(name, diffs)
            exempt_diffs = may_drift_exempt_diffs(name, diffs)
            if judged_diffs:
                drifted += 1
                extra = ""
                if exempt_diffs:
                    extra = f" ({len(exempt_diffs)} plan leaf/leaves exempt)"
                print(f"  DRIFT {name}: {len(judged_diffs)} judged "
                      f"leaf/leaves moved vs {ref}{extra}")
                for line in judged_diffs[:5]:
                    print(f"         {line}")
            else:
                may_drift_hits.append(name)
                print(f"  MAY-DRIFT {name}: {len(exempt_diffs)} leaves moved "
                      f"({may_drift[name]})")
                for line in exempt_diffs[:10]:
                    print(f"         {line}")
        elif name in claims:
            claimed_hits.append(name)
            print(f"  CLAIMED {name}: {len(diffs)} leaves moved "
                  f"({'; '.join(claims[name])})")
            for line in diffs[:3]:
                print(f"         {line}")
        elif not loose:
            print(f"  SHAPED {name}: {len(diffs)} leaves moved, every one in "
                  f"a claimed shape")
            for line in diffs[:3]:
                print(f"         {line}")
        else:
            drifted += 1
            shaped = len(diffs) - len(loose)
            print(f"  DRIFT {name}: {len(loose)} leaves moved vs {ref}"
                  + (f" ({shaped} more in a claimed shape)" if shaped else ""))
            for line in loose[:5]:
                print(f"         {line}")

    # A shape is live wherever a leaf moved in it, may-drift fixtures
    # included: the claim says the move happens on this host, not where.
    claimed_hits.extend(sorted(shape_hits))
    return drifted, claimed_hits, may_drift_hits


def baseline_worktree_candidates(tmp: str, attempts: int = 2) -> list[str]:
    """Checkout paths for the baseline worktree, one per add attempt.

    The worktree name git registers under `.git/worktrees/` is the path's
    basename, and every gate instance used to share the one literal
    `baseline` -- so tests/mutation_table.py, which drives this script's
    baseline and its null control at the same time in worker worktrees cut
    from one checkout, put two concurrent `git worktree add` onto the one
    registered name, and the null control's add died at exit 128 while the
    baseline's, started seconds earlier, was still checking out (#2119).
    The pid separates concurrent instances; the ordinal separates one
    instance's own retries, because a failed add can leave a half-checked-
    out directory at the first path that a retry there would meet as
    "already exists".
    """
    return [os.path.join(tmp, f"baseline-{os.getpid()}-{n}")
            for n in range(1, attempts + 1)]


def add_baseline_worktree(repo: str, tmp: str, ref: str) -> tuple[str | None, str]:
    """Cut the pristine baseline worktree, or `(None, git's own reason)`.

    A bare `check=True` here used to raise CalledProcessError with git's
    stderr still inside the exception object, so the one line of evidence
    for why the add failed -- git's fatal message -- never reached a log:
    the mutation lane's null-control run died as "returned non-zero exit
    status 128" (#2119) and refused the whole lane with the cause lost.
    stress.py's `baseline_worktree` already reports `add.stderr`; this is
    that shape, plus one retry on a fresh name, because the failure class
    that triggered it is transient (two adds racing in one shared `.git`).
    """
    why = ""
    for path in baseline_worktree_candidates(tmp):
        add = subprocess.run(
            ["git", "worktree", "add", "--detach", path, ref],
            cwd=repo, capture_output=True, text=True,
        )
        if add.returncode == 0:
            return path, ""
        why = (add.stderr or add.stdout or "no message").strip()[-300:]
        print(f"  baseline worktree add failed on {os.path.basename(path)} "
              f"(exit {add.returncode}): {why}")
        # git's own junk cleanup unregisters the half-built worktree it
        # leaves behind; the next candidate's fresh name sidesteps whatever
        # it left checked out at this path.
    return None, why


def main() -> int:
    if len(sys.argv) >= 2 and sys.argv[1] == "--capture":
        everything = "--all" in sys.argv[4:]
        capture_tree(sys.argv[2], sys.argv[3], everything)
        return 0

    if len(sys.argv) >= 2 and sys.argv[1] == "--fixtures":
        # Levels 1-3 against the committed fixtures and nothing else: no
        # reference tree, no baseline capture, no claim file. What the
        # nightly runs for its level 3 report, and what a human runs before
        # and after `golden.py --record`.
        repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        rest = sys.argv[2:]
        return check_fixtures(repo, rest[0] if rest else None)

    if len(sys.argv) >= 2 and sys.argv[1] in ("--cache-key", "--cache-keys"):
        # Print the key a run with these arguments would look up, and
        # nothing else. CI uses it to key actions/cache; a human uses it to
        # see why two runs did or did not share a baseline. It is the same
        # function the run itself calls, so the two can never disagree.
        rest = [a for a in sys.argv[2:] if a != "--all"]
        repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        ref = rest[0] if rest and rest[0] else "origin/main"
        ref_sha = _rev(repo, ref)
        if ref_sha is None:
            print(f"cannot resolve {ref}", file=sys.stderr)
            return 1
        inputs = cache_key_inputs(repo, ref_sha, "--all" in sys.argv[2:])
        # `--cache-keys`: one key per line for each commit a lookup resolves
        # the ref across (baseline_candidates), nearest first, so CI can pass
        # the rest as restore-keys.
        shas = baseline_candidates(repo, ref_sha) if sys.argv[1] == "--cache-keys" else [ref_sha]
        for sha in shas:
            print(cache_key({**inputs, **_baseline_identity(repo, sha)}))
        return 0

    if len(sys.argv) >= 2 and sys.argv[1] == "--drop-inherited":
        repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        ref = sys.argv[2] if len(sys.argv) > 2 else "origin/main"
        status = apply_inherited_claims(repo, ref=ref)
        print(f"AUTOFIX: {status}")
        return 0

    if len(sys.argv) >= 2 and sys.argv[1] == "--merge-claim-file":
        # git calls this with %O %A %B %L %P. Import-time cost is stdlib
        # only, which is what makes env_drift.py usable as a merge driver.
        rest = sys.argv[2:]
        if len(rest) < 3:
            print("--merge-claim-file needs %O %A %B [%L %P]", file=sys.stderr)
            return 2
        return run_merge_driver(
            rest[0], rest[1], rest[2],
            marker_size=rest[3] if len(rest) > 3 else "7",
            pathname=rest[4] if len(rest) > 4 else "",
        )

    if len(sys.argv) >= 2 and sys.argv[1] == "--install-merge-driver":
        repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        print(f"MERGE-CLAIM: {install_merge_driver(repo)}")
        problem = gitattributes_error(repo)
        if problem:
            print(problem, file=sys.stderr)
            return 1
        return 0

    if len(sys.argv) >= 2 and sys.argv[1] == "--claims-only":
        # No capture. Inherited lists and the record-PR empty rule. run.sh
        # always invokes this so GATE_SCOPE=auto cannot skip it.
        repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        ref = sys.argv[2] if len(sys.argv) > 2 else (
            os.environ.get("GOLDEN_REF") or "origin/main"
        )
        stamp_problem = claim_version_error(repo)
        if stamp_problem:
            print(stamp_problem)
            return 1
        _declared, claims = _claimed(repo)
        may_drift = _may_drift(repo)
        scope_problem = (may_drift_error(may_drift, claims)
                         or shape_claim_error(claims))
        if scope_problem:
            print(scope_problem)
            return 1
        coverage_problem = may_drift_coverage_error(
            may_drift, claims, _declared, _repo_version(repo))
        if coverage_problem:
            print(coverage_problem)
            return 1
        err = check_claims_hygiene(repo, ref)
        if err:
            print(err)
            return 1
        print(f"claims hygiene: {ref} ok")
        return 0

    args = [a for a in sys.argv[1:] if a != "--all"]
    everything = "--all" in sys.argv[1:]
    # WARM_ENV, not a CLI flag: the gate calls this script through
    # tests/run.sh, and threading a new flag through it buys nothing an
    # environment variable does not.
    warm = os.environ.get(WARM_ENV, "").strip().lower() in ("1", "true", "yes")
    ref = args[0] if args and args[0] else "origin/main"
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    # Before anything else, in both modes: a claim file stamped for another
    # release is wrong whatever the capture would say, and this has to fire
    # even when `ref` cannot be resolved and no baseline can be built.
    stamp_problem = claim_version_error(repo)
    if stamp_problem:
        print(stamp_problem)
        return 1
    _declared, claims = _claimed(repo)
    may_drift = _may_drift(repo)
    scope_problem = (may_drift_error(may_drift, claims)
                     or shape_claim_error(claims))
    if scope_problem:
        print(scope_problem)
        return 1
    # The same coverage rule --claims-only enforces, on the same tree: a
    # capture that would pass it changes nothing, and one that would not is
    # refused before the slowest steps run.
    coverage_problem = may_drift_coverage_error(
        may_drift, claims, _declared, _repo_version(repo))
    if coverage_problem:
        print(coverage_problem)
        return 1

    # A ref that resolves to HEAD makes the whole gate vacuous, so say so
    # rather than reporting the "no drift" it would trivially find. (A ref
    # that resolves to nothing is left to the worktree call below, which
    # reports git's own reason for it.)
    head_sha = _rev(repo, "HEAD")
    ref_sha = _rev(repo, ref)
    if head_sha is not None and ref_sha == head_sha:
        print(self_comparison_error(ref, head_sha))
        return 1

    if everything:
        # Same checks --claims-only runs, before the capture. Solver inherited
        # used to wait for the baseline worktree; git show is enough, and the
        # card file has to be judged here too (#493 carried card claims while
        # the solver list was already empty).
        hyg = check_claims_hygiene(repo, ref)
        if hyg:
            print(hyg)
            return 1

    # Look the baseline up before building anything. A hit skips the slowest
    # step in the whole gate; a miss costs one hash of the machine and this
    # file. Every failure mode here -- no ref SHA, an unreadable cache
    # directory, numpy missing, a cache path inside the repo -- turns the
    # cache off and captures from scratch, because a key that could not be
    # computed in full is a key that cannot be trusted.
    key = key_inputs = entry_path = None
    cached_baseline = None
    if cache_disabled():
        print(f"DRIFT BASELINE CACHE OFF ({CACHE_OFF_ENV} is set): "
              f"capturing {ref} from scratch")
    elif ref_sha is None:
        pass  # unresolvable ref: the worktree call below reports git's reason
    else:
        directory = cache_dir()
        if _inside(directory, repo):
            print(f"DRIFT BASELINE CACHE OFF: {CACHE_DIR_ENV} points inside the")
            print(f"  repository ({directory}); a cache there would be committed.")
        else:
            try:
                key_inputs, key, entry_path, cached_baseline, why_not = cache_lookup(
                    repo, directory, ref_sha, everything)
            except Exception as err:  # noqa: BLE001 - never fail the gate for a cache
                print(f"DRIFT BASELINE CACHE OFF: could not build a key "
                      f"({err.__class__.__name__}: {err}); capturing from scratch")
                key = key_inputs = entry_path = None
            else:
                if cached_baseline is not None:
                    print_cache_hit(entry_path, key, key_inputs, ref)
                else:
                    print_cache_miss(why_not, entry_path, key, key_inputs, ref)

    tmp = tempfile.mkdtemp(prefix="env_drift_")
    # The worktree is built even on a hit: it costs a second or two against
    # the twenty minutes the capture costs, and it keeps the inherited-claims
    # check reading the baseline's claim file from a real checkout, exactly as
    # it did before there was a cache.
    # Checked out at the SHA the key was computed from, not at the ref NAME.
    # These two are resolved a second or so apart -- long enough for a
    # `git fetch` in another worktree sharing this .git to move origin/main
    # in between, which is not hypothetical: it happened during a run while
    # this cache was being written. Building the worktree from the name
    # would then capture the NEW tree and file it under the OLD commit's
    # key, and every later run would hit that entry and compare against a
    # baseline that is not the one it names. Pinning to ref_sha closes the
    # window: the key and the checkout cannot disagree.
    worktree, add_failure = add_baseline_worktree(repo, tmp, ref_sha or ref)
    if worktree is None:
        shutil.rmtree(tmp, ignore_errors=True)
        print("BASELINE WORKTREE REFUSED: git could not check out "
              f"{ref_sha or ref} for comparison ({add_failure}). No "
              "comparison can run without the baseline it names; git's "
              "message above is its own reason, not a verdict on this tree.")
        return 1
    try:
        # Cheapest check that needs the baseline, so it runs before the two
        # capture subprocesses rather than after half an hour of solving.
        if everything:
            stamped = stamp_claims_error(
                claims, _repo_version(repo), _repo_version(worktree)
            )
            if stamped:
                print(stamped)
                return 1

        outputs = {}
        for label, root in (("branch", repo), ("baseline", worktree)):
            if label == "baseline" and cached_baseline is not None:
                outputs[label] = cached_baseline
                print(f"  reused   {len(cached_baseline)} scenarios for baseline "
                      f"from cache key {key[:16]} (see the banner above)")
                continue
            out_path = os.path.join(tmp, f"{label}.json")
            env = dict(os.environ)
            env["PYTHONPATH"] = os.path.join(root, "tests", "hastub")
            cmd = [sys.executable, os.path.abspath(__file__),
                   "--capture", root, out_path]
            if everything:
                cmd.append("--all")
            subprocess.run(cmd, check=True, env=env)
            capture_text = open(out_path).read()
            outputs[label] = json.loads(capture_text)
            print(f"  captured {len(outputs[label])} scenarios from {label}")
            # Store the capture's own bytes, so a later hit reparses exactly
            # what this run wrote rather than something re-serialised.
            if label == "baseline" and key is not None:
                try:
                    cache_store(entry_path, key, key_inputs, ref, capture_text)
                except Exception as err:  # noqa: BLE001 - never fail for a cache
                    print(f"  NOT CACHED: {err.__class__.__name__}: {err}")
                else:
                    print(f"  cached   the {ref} baseline under key {key[:16]} "
                          f"in {entry_path}")
                    cache_prune(os.path.dirname(entry_path), cache_keep())
            if label == "branch" and warm and not cache_disabled():
                # The warm store (WARM_ENV above): this run's branch capture
                # IS the new main tree, already captured for its own
                # comparison. Storing it under the key computed for HEAD
                # costs nothing extra and is what the PRs that fork from
                # this commit will look up.
                try:
                    head_sha = _rev(repo, "HEAD")
                    if head_sha is not None:
                        w_inputs = cache_key_inputs(repo, head_sha, everything)
                        w_key = cache_key(w_inputs)
                        w_path = cache_entry_path(cache_dir(), w_key)
                        cache_store(w_path, w_key, w_inputs, head_sha, capture_text)
                        cache_prune(os.path.dirname(w_path), cache_keep())
                        print(f"  warmed   the cache for the PRs that fork "
                              f"from {head_sha[:12]} (key {w_key[:16]} in "
                              f"{w_path})")
                except Exception as err:  # noqa: BLE001 - never fail for a cache
                    print(f"  NOT WARMED: {err.__class__.__name__}: {err}")

        branch, baseline = outputs["branch"], outputs["baseline"]

        # The branch capture is a fresh computation of every scenario, so
        # the committed files can be judged against it for free -- and this
        # is the only comparison in the gate where one side is the artefact
        # rather than another computation. It runs before the drift
        # comparison because a stale fixture explains nothing about drift
        # and drift explains nothing about staleness: they are independent
        # verdicts and each is reported under its own heading.
        rot = fixture_staleness(os.path.join(repo, FIXTURE_DIR), branch)
        print_staleness(rot, verbose=bool(os.environ.get(VALUE_REPORT_ENV)))

        # Only lines this branch wrote excuse or go stale (R9-F10.8);
        # the staleness rule below reads the same map.
        claims = excusing_claims(repo, ref, claims)
        drifted, claimed_hits, may_drift_hits = judge_drift(
            branch, baseline, claims, may_drift, ref)

        # Staleness is only meaningful for scenarios this run captured. The
        # five-fixture mode captures SENSITIVE and nothing else, so a claim
        # for config_flow or a coord_* capture could never land in
        # `claimed_hits` there -- it is unjudged, not stale, and calling it
        # stale failed local strict runs on a perfectly good claim file.
        judged = set(claims) if everything else set(claims) & set(SENSITIVE)
        unjudged = sorted(set(claims) - judged)
        stale = sorted(judged - set(claimed_hits))
        for name in stale:
            print(f"  STALE claim for {name}: nothing drifted, remove it")
        for name in unjudged:
            print(f"  unjudged claim for {name}: not captured in this mode")

        if may_drift_hits:
            print(f"\n{len(may_drift_hits)} MAY-DRIFT SCENARIO(S) MOVED, plan only")
            print("These fixtures are non-reproducible across BLAS builds; only")
            print("diffs outside MAY_DRIFT_JUDGED_KEYS are exempt. Plan drift")
            print("is printed rather than judged:")
            for name in may_drift_hits:
                print(f"  {name}: {may_drift[name]}")
            print("Read the leaf diffs above. Never re-record them on a")
            print("machine where golden.py already reports them as DIFF.")

        if unjudged:
            print(f"\nNOT EVALUATED: {len(unjudged)} claim(s) name scenarios that")
            print("this mode does not capture, so they were neither honoured")
            print(f"nor called stale here: {', '.join(unjudged)}")
            print("Only the five sensitive fixtures are captured without")
            print("--all; run with --all (as CI does) to judge the rest.")

        if drifted:
            print(f"\n{drifted} UNCLAIMED DRIFT(S) vs {ref}")
            print("This branch moved scenarios the baseline does not move in")
            print("this environment: a regression, or a change that must be")
            print("claimed in tests/golden/claimed_drift.txt and justified in")
            print("the PR. Never re-record the five sensitive fixtures on a")
            print("machine where golden.py already reports them as DIFF.")
        # WHOSE STALE CLAIM IS IT? A branch whose three-dot moves nothing a
        # claim excuses did not make this one stale and cannot make it fresh:
        # the claim describes drift between two commits that are both behind
        # it. Failing such a branch leaves it one remedy -- delete the line --
        # and a squash then applies that deletion to the baseline, which is how
        # #569's and #633's claims left `main`. So it is REPORTED here and
        # judged on a branch that could have caused it, or by the deliberate
        # act that removes it. An unanswerable three-dot keeps failing closed.
        stale_is_ours = stale_claims_judged(repo, ref) if stale else True
        if stale:
            # #996 fail-fast, BEFORE the generic paragraph: a stale claim
            # whose line this branch wrote is the runner-conditional
            # signature -- the branch's own evidence expected drift and this
            # capture found none, which on a red runner is a BLAS-build
            # difference and not a property of the diff. It gets the named
            # message and the pre-agreed decision tree, so the seat stops
            # instead of burning review rounds discovering the class. Only
            # on a branch the staleness can belong to: elsewhere the NOT
            # THIS BRANCH'S TO REMOVE arm below already owns the message.
            if stale_is_ours:
                for name in branch_authored_stale_claims(
                    stale, claims, _claimed_at(repo, ref, CLAIM_FILE)
                ):
                    print("\n" + runner_conditional_error(name, ref))
            # A stale claim is not drift and must not be counted as one: the
            # three historical CI failures on main printed "N UNCLAIMED
            # DRIFT(S)" and a paragraph about regressions when nothing had
            # moved at all, which is what made them so hard to read.
            print(f"\n{len(stale)} STALE CLAIM(S) vs {ref}")
            print("Nothing drifted for these -- they are entries in")
            print("tests/golden/claimed_drift.txt that matched no scenario:")
            for name in stale:
                print(f"  {name}: {'; '.join(claims[name])}")
            print("A claim nothing uses would silently excuse the next")
            print("accidental drift, so it fails. Delete these lines; the")
            print("behaviour they describe is already gone or never came.")
            if not stale_is_ours:
                print("\nNOT THIS BRANCH'S TO REMOVE: the three-dot against")
                print(f"{ref} touches neither card nor solver fixtures, so this")
                print("branch neither caused these claims to go stale nor can")
                print("cure them, and deleting them here would carry someone")
                print("else's line onto the baseline at squash-merge. Reported,")
                print("not judged; remove them in a change that owns the file.")
        if drifted or (stale and stale_is_ours) or rot.failed:
            return 1
        n = len(set(branch) | set(baseline))
        print(f"\nNO UNCLAIMED DRIFT: {n} scenario(s) checked against {ref}")
        print(f"NO STALE FIXTURE: {rot.checked} committed fixture(s) still "
              f"match what this tree computes")
        return 0
    finally:
        subprocess.run(
            ["git", "worktree", "remove", "--force", worktree],
            cwd=repo, capture_output=True,
        )
        # The worktree call above unregisters the checkout but leaves the
        # mkdtemp that held it, so every run used to leave a directory
        # behind in /tmp. A gate that litters the disk it runs on is its
        # own slow failure.
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
