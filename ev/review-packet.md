# Review packet #4015
head: a4fdc4394de1d99d2aee2f568cbdcb4e90ff2cc9
base: 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=143830301796 success
arch-score / arch-score id=143864971291 success
arm id=143825282640 skipped
budget-raise-gate / budget-raise-gate id=143864971134 success
cancel-superseded id=143846205163 success
codeql id=143864974170 skipped
codeql / Analyze (actions) id=143827604252 success
codeql / Analyze (javascript-typescript) id=143827604429 success
codeql / Analyze (python) id=143827604305 success
gate id=143882698450 success
governance id=143864974057 skipped
governance / env-matrix id=143827604074 success
governance / instrument-self-tests id=143827604215 success
governance / policy-docs id=143827604084 success
governance / record id=143827606723 skipped
governance / wave-script id=143827604199 success
hassfest id=143864973434 skipped
hassfest / hassfest id=143827603872 success
kernel-points id=143864973854 skipped
pr-contract id=143877856570 skipped
pr-contract / pr-contract id=143875869859 success
prelude id=143846205661 success
sweep-self id=143892500364 skipped
tests id=143864973663 skipped
tests / arch-instrument id=143834551515 success
tests / briefs id=143827604160 success
tests / browser id=143834551623 success
tests / ci-ratchet id=143875577811 skipped
tests / claims-autofix id=143858118023 skipped
tests / closure-scope id=143827604364 success
tests / closures id=143834551598 success
tests / closures-autofix id=143875577313 skipped
tests / coverage id=143834551620 success
tests / coverage-ratchet id=143869218180 success
tests / fast (3.14, 1/4) id=143834551759 success
tests / fast (3.14, 2/4) id=143834551871 success
tests / fast (3.14, 3/4) id=143834552037 success
tests / fast (3.14, 4/4) id=143834551908 success
tests / graders-head-copy id=143869218101 success
tests / lane-proofs id=143869218098 success
tests / mutation id=143827604214 success
tests / mutation-autofix id=143836730465 skipped
tests / mutation-pins id=143836726713 skipped
tests / nightly-ha id=143834554684 skipped
tests / nightly-status id=143827604221 failure
tests / replay id=143834555879 skipped
tests / typing id=143834551865 success
validate id=143864972807 skipped
validate / validate-hacs id=143827604022 success

## Refusals
none

## Advisories
none

## carry_audit at the head
NOTE body item 03d04d90: dismissed:carried into R11-RECUT-sysid's roster brief by the orchestrator (roster-drain append-carry), since carry_audit.py GROUP_TOK refuses a mixed-case group id
NOTE body item a7cc33b6: dismissed:recorded in this body and the harness header, and the brief is spent by this group
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 dev/audit/harnesses/boost_press_tail_walk.py production basecap full none slope3h
             `dev/audit/harnesses/boost_press_tail_walk.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/boost_press_tail_walk.py --flat production basecap full none
             `dev/audit/harnesses/boost_press_tail_walk.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/boost_press_tail_walk.py --flat full slope3h
             `dev/audit/harnesses/boost_press_tail_walk.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/boost_press_tail_walk.py --shift 1 production basecap full slope3h
             `dev/audit/harnesses/boost_press_tail_walk.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/boost_press_tail_walk.py --flat --shift 1 production basecap full slope3h
             `dev/audit/harnesses/boost_press_tail_walk.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/boost_press_tail_walk.py --flat --shift 1 full slope3h
             `dev/audit/harnesses/boost_press_tail_walk.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/boost_freeze_fold_walk.py
             `dev/audit/harnesses/boost_freeze_fold_walk.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/boost_freeze_fold_walk.py --flat
             `dev/audit/harnesses/boost_freeze_fold_walk.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)
             `tests/closure.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/env_drift.py --claims-only 6aee1e5b
             `tests/env_drift.py` is in the tree at this head
  ok         tests/closure.py selftest
             `tests/closure.py` is in the tree at this head
  ok         tests/layout.py
             `tests/layout.py` is in the tree at this head
  ok         tests/harness_headers.py
             `tests/harness_headers.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/pr/ci_predict.py --base origin/main --apply-inert
             `tools/pr/ci_predict.py` is in the tree at this head

FIGURES: 17 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/audit/harnesses/boost_freeze_fold_walk.py b/dev/audit/harnesses/boost_freeze_fold_walk.py
new file mode 100644
index 0000000000..b169dec67f
--- /dev/null
+++ b/dev/audit/harnesses/boost_freeze_fold_walk.py
@@ -0,0 +1,139 @@
+"""Why a heat-free learning freeze moves the house heat-loss scale's 03:00 row.
+
+R11-SEAM-learners-freeze-walk's explanation of the freeze walk that
+``dev/audit/harnesses/boost_press_tail_walk.py`` measures. On
+``tests/boost_drift_replay.py``'s replay it logs every fold of
+``fabric_learning.fold_house_heat_loss`` (patched on the coordinator module,
+wrapping the production function, never replacing it) for ``null_no_boost``
+and the freeze arms named on argv, and prints:
+
+- ``FOLDS``: per arm, the folds after the fork, how many of the null's folds
+  the arm skipped and whether it folded any the null did not (``extra``). A
+  freeze that only skips is pure sample selection;
+- ``PROFILE``: the null's mean residual per local hour over the days from
+  ``BOOST_DAYS[0] - 1`` on, and its overall mean;
+- ``SWING``: per arm, the scale's max minus min over each calendar day's folds:
+  the oscillation the daily 03:00 row samples one point of;
+- ``DECOMP``: per freeze arm and later 03:00 row, the measured freeze-minus-null
+  scale against minus the sum of the null's fold steps the freeze skipped;
+- ``CONTROL``: the same prediction for a skip of the same size drawn at random
+  (seeds 0..199) from the null's folds inside the freeze's span, against the
+  hour-selected skip the freeze made.
+
+    PYTHONPATH=tests/hastub:tests:custom_components \\
+        python3 dev/audit/harnesses/boost_freeze_fold_walk.py [--flat] [name=surface ...]
+
+Default arms ``f120=freeze:120:1 f10=freeze:10:1``; ``--flat`` as in
+``boost_press_tail_walk.py``. Production's settling tail throughout. Each arm
+replays separately (the shared prefix repeats), so the log is attributable.
+"""
+from __future__ import annotations
+
+import collections
+import random
+import sys
+
+import boost_drift_replay as bdr
+import homeassistant.util.dt as dt_mod
+
+import heatpump_optimizer.coordinator as coord_mod
+
+LOG: list[tuple] = []
+_fold = coord_mod.fold_house_heat_loss
+
+
+def _logged(scale, params, residual, delta_t, dt_h):
+    out = _fold(scale, params, residual, delta_t, dt_h)
+    if out is not None:
+        LOG.append((dt_mod.now(), float(residual), out[1]))
+    return out
+
+
+def _flat_prices() -> None:
+    days = bdr.day_arrays
+
+    def flat(day_index: int):
+        p, *rest = days(day_index)
+        return (p * 0.0 + float(p.mean()), *rest)
+    bdr.day_arrays = flat
+
+
+def replay(name: str, surface: str) -> dict:
+    LOG.clear()
+    out = bdr.replay({name: surface})[name]
+    return {"daily": out["daily"], "folds": list(LOG)}
+
+
+def steps(folds: list) -> list:
+    """``(time, scale step)`` per fold, the first fold's step unknown (0)."""
+    out, prev = [], None
+    for t, _r, s in folds:
+        out.append((t, 0.0 if prev is None else s - prev))
+        prev = s
+    return out
+
+
+def main() -> int:
+    argv = sys.argv[1:]
+    if "--flat" in argv:
+        argv.remove("--flat")
+        _flat_prices()
+        print("PRICES: flat")
+    coord_mod.fold_house_heat_loss = _logged
+    arms = dict(a.split("=", 1) for a in (argv or ["f120=freeze:120:1", "f10=freeze:10:1"]))
+    runs = {"null": replay("null", "none")}
+    runs.update({n: replay(n, s) for n, s in arms.items()})
+    start = bdr.START + timedelta_hours(bdr.fork_cycle() * bdr.DT_MIN / 60.0)
+    null = runs["null"]
+    null_at = {t for t, _r, _s in null["folds"]}
+    for name, run in runs.items():
+        at = {t for t, _r, _s in run["folds"]}
+        print(f"FOLDS {name}: {sum(t >= start for t in at)} after the fork, "
+              f"skipped {len(null_at - at)} of the null's, extra {len(at - null_at)}")
+    first = bdr.START + timedelta_hours(24.0 * (bdr.BOOST_DAYS[0] - 1))
+    hours = collections.defaultdict(list)
+    for t, r, _s in null["folds"]:
+        if t >= first:
+            hours[t.hour].append(r)
+    every = [r for v in hours.values() for r in v]
+    print("PROFILE null mean residual (K) by local hour: "
+          + ", ".join(f"{h:02d}h {sum(v) / len(v):+.4f}" for h, v in sorted(hours.items()))
+          + f"; overall {sum(every) / len(every):+.4f} over {len(every)} folds")
+    for name, run in runs.items():
+        days = collections.defaultdict(list)
+        for t, _r, s in run["folds"]:
+            days[t.date()].append(s)
+        print(f"SWING {name}: " + ", ".join(
+            f"{d.day:02d} {max(v) - min(v):.4f}" for d, v in sorted(days.items())))
+    null_steps = steps(null["folds"])
+    for name, run in runs.items():
+        if name == "null":
+            continue
+        at = {t for t, _r, _s in run["folds"]}
+        skipped_in = [(t, s) for t, s in null_steps if t >= start and t not in at]
+        for day, scale in sorted(run["daily"].items()):
+            if int(day) < bdr.BOOST_DAYS[0] + 1:
+                continue
+            row = bdr.START + timedelta_hours(24.0 * int(day) + 3.0)
+            pred = -sum(s for t, s in skipped_in if t < row)
+            print(f"DECOMP {name} day {day} 03:00: measured {scale - null['daily'][day]:+.4f}, "
+                  f"predicted {pred:+.4f}")
+        if not skipped_in:
+            continue
+        span = [(t, s) for t, s in null_steps
+                if skipped_in[0][0] <= t <= skipped_in[-1][0]]
+        sims = sorted(-sum(s for _t, s in random.Random(seed).sample(span, len(skipped_in)))
+                      for seed in range(200))
+        print(f"CONTROL {name}: random skip of {len(skipped_in)} of {len(span)} null folds in the "
+              f"freeze's span: median {sims[100]:+.4f}, 5-95% [{sims[10]:+.4f}, {sims[189]:+.4f}]; "
+              f"hour-selected {-sum(s for _t, s in skipped_in):+.4f}")
+    return 0
+
+
+def timedelta_hours(h: float):
+    from datetime import timedelta
+    return timedelta(hours=h)
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/dev/audit/harnesses/boost_press_tail_walk.py b/dev/audit/harnesses/boost_press_tail_walk.py
index 5381c9cd07..2651b10a8a 100644
--- a/dev/audit/harnesses/boost_press_tail_walk.py
+++ b/dev/audit/harnesses/boost_press_tail_walk.py
@@ -67,9 +67,45 @@ differ only by the boost heat and the freeze. A tail policy's walk measured
 against ``full`` under flat prices is the walk with no price-shaped plan
 behind the freeze's sample selection.
 
+``--shift H``: every boost window starts ``H`` hours later than
+``boost_drift_replay.BOOST_STARTS``. This is the control owed to a formula's
+arms, to show they are not tuned to the scenario's hours.
+
 Default policies ``production basecap full none``. Every arm replays the cycles past
 the shared prefix with a production solve each; it is a harness, not a gate
 script.
+
+Outcome, R11-SEAM-learners-freeze-walk (measured at 6aee1e5b, after
+R11-OWNER-BOOST-DURATION): outcome (3). There is no learner defect, and no
+formula meets the precondition. The round-10 carry is dismissed on this record.
+
+- The explanation (``dev/audit/harnesses/boost_freeze_fold_walk.py``): a frozen
+  house heat-loss learner only skips. Every freeze arm folds a subset of
+  ``null_no_boost``'s folds and none of its own. The 03:00 row still moves
+  because the null's scale is not stationary within a day. The replay leaves an
+  hour-structured residual (null, from ``BOOST_DAYS[0] - 1`` on: +0.04 K at
+  01:00, -0.02 K at 08:00, overall -0.0005 K). Folded at ``HOUSE_LOSS_ALPHA``
+  per half-hour sample, it swings the scale 3.0 to 3.5 % within each day
+  (2.1 to 3.0 % at flat prices). A freeze removes a contiguous block of that
+  oscillation, and the row reads where the partial sum of the skipped steps
+  leaves it. So the walk is not monotone in the tail: a longer tail moves the
+  block's end across hours whose steps change sign. At each later 03:00 row,
+  the freeze-minus-null has the sign of minus the null's skipped steps and
+  0.14 to 0.91 of their size. The rest is the steps the kept folds take from
+  a different scale.
+- The precondition, on this file's own C metric: no formula meets it.
+  ``production`` leaves the arms the floor prices (10x1, 30x1) above the bound
+  (priced 30x1 +0.0079 vs 0.0052; flat 10x1 +0.0085 vs 0.0062). ``slope3h``
+  holds every press arm at the scenario's hours (priced max |C| 0.0037 vs
+  0.0052; flat 0.0046 vs 0.0062). With ``--shift 1`` it fails (priced 120x1
+  0.0037 vs 0.0034; flat, five arms over a bound of 0.0002). The bound itself,
+  |C(press_120x1_full)|, ranges 0.0002 to 0.0062 over those four runs, and
+  ``full``'s own 30x1 arm reaches 0.0104 at ``--flat --shift 1``. A bound of
+  that size sits inside the selection's scatter, so a formula judged against
+  it is judged against the hours.
+- Removing the walk lies outside the freeze's sample selection. It needs either
+  a learner that folds a day's hours in balance, or a replay with no
+  hour-structured residual. Either one is a design, not a build.
 """
 from __future__ import annotations
 
@@ -179,6 +215,12 @@ def main() -> int:
         argv.remove("--flat")
         _flat_prices()
         print("PRICES: flat")
+    if "--shift" in argv:
+        at = argv.index("--shift")
+        hours = float(argv[at + 1])
+        del argv[at:at + 2]
+        bdr.BOOST_STARTS = tuple(s + hours for s in bdr.BOOST_STARTS)
+        print(f"BOOST_STARTS: {bdr.BOOST_STARTS}")
     policies = argv or ["production", "basecap", "full", "none"]
     outs = bdr.replay({"null_no_boost": "none"})
     for policy in policies:
diff --git a/dev/programme/delivery/4015.md b/dev/programme/delivery/4015.md
new file mode 100644
index 0000000000..69f140f423
--- /dev/null
+++ b/dev/programme/delivery/4015.md
@@ -0,0 +1 @@
+- [#4015](https://github.com/tvofi/heatpump_optimizer/pull/4015) — **open**, R11-SEAM-learners-freeze-walk: learners freeze walk (R11-SEAM-learners-freeze-walk)
diff --git a/tests/closures.json b/tests/closures.json
index 21baba1895..72dfb9792b 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -5442,6 +5442,7 @@
    "dev/audit/harnesses/archscore_layering_seam_census.py",
    "dev/audit/harnesses/archscore_shape_family_coverage.py",
    "dev/audit/harnesses/boost_duration_mutants.py",
+   "dev/audit/harnesses/boost_freeze_fold_walk.py",
    "dev/audit/harnesses/boost_press_tail_walk.py",
    "dev/audit/harnesses/boost_replay_fork_parity.py",
    "dev/audit/harnesses/boost_tail_mutants.py",

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
