# Review packet #4014
head: cf9009f24751b651cca9507dd07b76c46111c8b6
base: e648b60aaeb6c4bd77fcbc8c9ecd2e235413c25e

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=144724966824 success
arch-score / arch-score id=144724634296 success
budget-raise-gate / budget-raise-gate id=144724634254 failure
cancel-superseded id=144724197429 success
codeql / Analyze (actions) id=144724634291 success
codeql / Analyze (javascript-typescript) id=144724634194 success
codeql / Analyze (python) id=144724634230 success
governance / env-matrix id=144724634080 success
governance / instrument-self-tests id=144724634234 in_progress
governance / policy-docs id=144724634088 success
governance / record id=144724635437 skipped
governance / wave-script id=144724634103 success
hassfest / hassfest id=144724634155 success
kernel-points id=144724636153 skipped
prelude id=144724197725 success
tests / arch-instrument id=144725240194 in_progress
tests / briefs id=144724634150 success
tests / browser id=144725240300 success
tests / closure-scope id=144724634300 success
tests / closures id=144725240253 in_progress
tests / coverage id=144725240151 in_progress
tests / fast (3.14, 1/4) id=144725240325 in_progress
tests / fast (3.14, 2/4) id=144725240381 in_progress
tests / fast (3.14, 3/4) id=144725240307 success
tests / fast (3.14, 4/4) id=144725240248 success
tests / mutation id=144724634305 failure
tests / mutation-autofix id=144728939124 in_progress
tests / mutation-pins (1) id=144728093156 success
tests / nightly-ha id=144725242481 skipped
tests / nightly-status id=144724634122 cancelled
tests / replay id=144725240214 in_progress
tests / typing id=144725240255 success
validate / validate-hacs id=144724634274 success

## Refusals
none

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 144724634234: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r10_combi_tank.py exchange
             `dev/audit/harnesses/r10_combi_tank.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r10_combi_tank.py exchange split_attrs
             `dev/audit/harnesses/r10_combi_tank.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/env_drift.py 6aee1e5b9277ca4291223fa50a1e3fd9221d8072 --all
             `tests/env_drift.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff df3794d76d14ac077c919dcd0bea96efa5834307
             `tests/closure.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features_inputs.py
             `tests/features_inputs.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/features_freeze.py --seam tests/features_inputs.py
             `dev/audit/harnesses/features_freeze.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/features_freeze.py --check
             `dev/audit/harnesses/features_freeze.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 6aee1e5b9277ca4291223fa50a1e3fd9221d8072
             `tools/audit/archscore/score.py` is in the tree at this head
  unverified git grep -n "_planned_split(\|\.attribution(\|_baseline_dhw_economics(\|dhw_cost\b\|dhw_share" -- custom_components/
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals

FIGURES: 9 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.CLAMP_DROP.6816de8b.json b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.CLAMP_DROP.6816de8b.json
new file mode 100644
index 0000000000..39053657ce
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.CLAMP_DROP.6816de8b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:combi_dhw_fraction CLAMP_DROP 6816de8b",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    outflow_kwh_th = tap_kwh_th + sum(max(-float(kw), 0.0) for kw in space_net_kw) * dt_h",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`outflow_kwh_th = tap_kwh_th + sum((-float(kw)) for kw in space_net_kw) * dt_h`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.CMP_BOUND.2c3b5dcc.json b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.CMP_BOUND.2c3b5dcc.json
new file mode 100644
index 0000000000..b79afedbc9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.CMP_BOUND.2c3b5dcc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:combi_dhw_fraction CMP_BOUND 2c3b5dcc",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return tap_kwh_th / outflow_kwh_th if outflow_kwh_th > 0.0 else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return tap_kwh_th / outflow_kwh_th if outflow_kwh_th >= 0.0 else None`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.GUARD_OFF.06653c22.json b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.GUARD_OFF.06653c22.json
new file mode 100644
index 0000000000..b4e7cfbcd5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.GUARD_OFF.06653c22.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:combi_dhw_fraction GUARD_OFF 06653c22",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if space_net_kw is None or tap_kw_th is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.RETURN_DEL.2c3b5dcc.json b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.RETURN_DEL.2c3b5dcc.json
new file mode 100644
index 0000000000..f7ea6bb12d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.RETURN_DEL.2c3b5dcc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:combi_dhw_fraction RETURN_DEL 2c3b5dcc",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return tap_kwh_th / outflow_kwh_th if outflow_kwh_th > 0.0 else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/recount_dhw.RETURN_DEL.3f01f3a8.json b/tests/mutation_ledger/killed_by/heat_energy.py/recount_dhw.RETURN_DEL.3f01f3a8.json
new file mode 100644
index 0000000000..bf1cd78f89
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/recount_dhw.RETURN_DEL.3f01f3a8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:recount_dhw RETURN_DEL 3f01f3a8",
+  "killed_by": "tests/features.py",
+  "old": "    return dhw if fraction is None else dhw * fraction",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.119f45d8.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.119f45d8.json
deleted file mode 100644
index 8737248f1e..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.119f45d8.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF 119f45d8",
-  "killed_by": "tests/guard_pins.py",
-  "old": "        if result.predictive_info.get(\"dhw_target_temperature\") is not None:",
-  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.9d6d3cea.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.9d6d3cea.json
new file mode 100644
index 0000000000..6b2cf82867
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.9d6d3cea.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF 9d6d3cea",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        if result.combi_dhw_fraction is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.e48cff2b.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.e48cff2b.json
new file mode 100644
index 0000000000..096cc50be1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.e48cff2b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF e48cff2b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if (dhw_target := result.predictive_info.get(\"dhw_target_temperature\")) is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}


## Review scope: delta (later round over the reviewed head 27569ddf537a3a505e0ae95715ba1424b7803d94)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at 27569ddf537a3a505e0ae95715ba1424b7803d94
Fix review: blocked 27569ddf537a3a505e0ae95715ba1424b7803d94 ci-red: gate red at this head on tests / mutation, MUTATION TABLE REFUSED with 5 mutants not started for --budget-minutes

bus-nonce: 28ebeb97cbeb254aeb44f2b9a4d659fd
pending-ci: gate

## Block

`merge_train.py classify 27569ddf53 --pr 4014` still exits 3 after about 30 minutes of polling (22:56 to 23:27 UTC; the poll was re-armed once after a container restart): `WAIT 27569ddf537a3a505e0ae95715ba1424b7803d94 pending: gate red: none` (`ev/classify_poll.txt`). The required check `tests / mutation` has already completed as failure at this head (`ev/check_runs.txt`), so the gate cannot go green on this run.

The mutation job 144643843193 at this head prints `MUTATION TABLE REFUSED -- nothing was measured: 0 mutant(s) timed out, 5 not started for --budget-minutes`, after its `tests/env_drift.py` baseline took 305 s (`ev/ci_mutation_tail.txt`). This is the same red that blocked 887e574133. C8 refuses `merge` while a required check is red. The PR's code is not the cause: the body's `## Red checks` names the lane's admission limit (`drive_pool` charging 11087 s per site against 7200 s), and the merges of main in this round do not change it. The block clears when the lane goes green at a head with this PR's diff, either after the instrument's admission fix lands on main and main is merged in, or after a re-run that the train or orchestrator decides. The code, tests and harness checks below pass.

## Evidence

Round: second review of #4014 (the delta round over the reviewed head 887e574133e4d53f24e42fbf95b7eb3ef7fadc9f). Scope: delta.

- RESULT head: 27569ddf537a3a505e0ae95715ba1424b7803d94 is the PR's live head (`ev/HEAD.txt`).
- RESULT delta: `git diff 887e574133 27569ddf53` comes from two `ci: merge main` commits. Compared with the mechanical merge of the reviewed head onto 23aeef5350 (`git merge-tree --write-tree 23aeef5350 887e574133` = e9a6125c16), the head differs in exactly one line: tests/structure_budgets.json `module_excess_loc` 21797 -> 21794, a ratchet-down. `tests/structure.py` at the head measures `module_excess_loc 21794 <= 21794`, `STRUCTURE RATCHET PASSED` (`ev/cheap_checks.txt`). The delta has no custom_components/ change of the branch's own, so the review scope is not widened. `review_carry.py 887e574133 27569ddf53` prints FRESH-REVIEW only because of this budget line.
- RESULT merge: `git merge-tree --write-tree origin/main 27569ddf53` (origin/main e648b60aae) exits 0, with `MERGE-CLAIM: resolved tests/golden/claimed_drift.txt` and `LEDGER-MERGE: resolved tests/closures.json` (`ev/cheap_checks.txt`).
- RESULT role contract: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- RESULT version: VERSION, the manifest and RELEASE_NOTES.md are untouched (the three-dot stat is empty).
- RESULT previous finding (mutation red): unresolved. The same five sites are NOT RUN at this head (job 144643843193). I hand-ran each at this head in a detached worktree and restored it (`ev/unstarted_sites.txt`, 0 dirty after). All five are KILLED: heat_energy.py:302 GUARD_OFF (TypeError), heat_energy.py:306 CMP_BOUND (ZeroDivisionError) and heat_energy.py:306 RETURN_DEL (`3 of 15 FEATURE CHECKS (inputs) FAILED`), all by tests/features_inputs.py; optimizer.py:6771 GUARD_OFF (`1 of 15 FEATURE CHECKS (inputs) FAILED`); optimizer.py:6776 GUARD_OFF (`1 of 424 GUARD PIN CHECKS FAILED`, tests/guard_pins.py). These agree with the body's manual `--budget-minutes 900` run and with the branch's `killed_by` rows.
- RESULT figures: I did not re-take the body's manual 900-minute lane run (`MUTATION TABLE PASSED`, 0 of 5 survivors). It is a heavy run and is cited, not re-run (step 11). The per-site kills above are what I verified.

## Red checks

Owed set: `merge_train.py owed-reds` (`ev/owed_reds.txt`). Live check-runs at this head: `ev/check_runs.txt`.

- `tests / mutation` (owed): red, and the block above. The body answers it in its `## Red checks` (instrument admission limit, owner R11-INSTR-mutation-proof). That answer describes earlier jobs 144322181839 and 144188252003; this head's job 144643843193 is the same refusal for the same cause.
- `budget-raise-gate / budget-raise-gate` and `gate` (owed): the body answers the raise as the approval step itself.
- `tests / closures` (owed): `UNDER-SCOPED: tests/features_inputs.py really reads 1 file(s) the committed closure does not list` (job 144649505164, `ev/other_reds.txt`). Closures-autofix is queued for it; it is answered by naming it (`ci-autofix.md`), and the repair is the bot commit.
- `tests / replay` (not owed): `FAIL synthetic-dhw-only.json: cycle_cost [1 offender(s): loop_cpu_ratio 0.1548 over its budget 0.1527]`, 1 of 204 (job 144649505174). This is the same fixture and cost check that the previous round recorded. Blocks nothing.
- `tests / nightly-status` (not owed): blocks nothing.

## Friction

- The session's stop hook repeatedly asked me to commit and push an untracked path named `.git\n/` in the checkout. I did not create it, and the brief allows a push only to the probe ref, so I left it alone. Carry: dismissed: environment artefact, not a finding about this PR

## Delta diff: git diff 27569ddf537a3a505e0ae95715ba1424b7803d94 cf9009f24751b651cca9507dd07b76c46111c8b6
diff --git a/RELEASE_NOTES.md b/RELEASE_NOTES.md
index e052601662..3898dbd9d8 100644
--- a/RELEASE_NOTES.md
+++ b/RELEASE_NOTES.md
@@ -1,3 +1,37 @@
+## v10.1.18
+
+**Patch stamp: 17 merges since v10.1.17 (`git log --first-parent --merges --format=%h v10.1.17..HEAD | wc -l`): the card's status pill now shows the pump heating whenever the climate entity does, and a system-identification fit or probe no longer reports an earlier cycle's hold reason; the documentation now states the project is an experimental hobby project and carries a disclaimer and a privacy section; the rest is test and tooling work.**
+
+No action is needed to update.
+
+### #4042 Status pill: reads the live action, not the last solve's first step (R11-OWNER-STATUS-PILL)
+
+The card's status pill could read Idle while the climate entity reported the pump heating: the pill read the first step of the last solve, while the climate reads the live action, which moves at each step boundary and under boost and the fixed modes. Both now read one rule, the running action, so after a step boundary, during a boost, on a hot-water step or in a fixed mode the pill shows what the climate shows. The "next slot" time now reads the plan itself and no longer moves with a boost.
+
+### #4051 System identification: a fit's or probe's hold is the cycle's own (R11-RECUT-sysid)
+
+An armed fit or probe that an earlier cycle had stood down (for example for an open window) kept reporting that reason on later cycles that nothing held. Each cycle now derives the hold for every experiment kind, as it already did for a sweep. Six guard pins for the system-identification step are added in the same change.
+
+### #4050 Documentation: experimental hobby project, disclaimer and privacy
+
+The README, `DISCLAIMER.md` and the documentation site now state that this is an experimental hobby project with no warranty and no support obligation, and that it is not a safety device: the frost hold, comfort floor, mold guard, peak guard and main-fuse advisor are planning aids, and the fuse and peak guards are not overcurrent protection. New text covers hot-water storage temperature, installer-commissioned settings, non-affiliation and trademarks, and what a donation does not buy. A new *Data and privacy* section of the README lists the integration's outbound calls. `docs/CONTRIBUTING.md` states that a contribution comes in under the MIT licence, and `NOTICE` names the bundled fonts and scripts. No change to the integration.
+
+### Evidence, tests and tooling
+
+No change to the integration's behaviour.
+
+- #4024 tests: D3 test pins for the inputs seam.
+- #4047 COP gate band harness: reads diagnostics downloads and debug bundles.
+- #4030 R11-ARBITER-PLANT phase 2: the frozen-features copy guard resolves import aliases by Python's scope rule; shared plants moved to `tests/plants.py`.
+- #4027 head-readiness module (part A).
+- #4036 the roster queue instrument.
+- #4029 merge-train carries.
+- #4039 survivor repeats ledger.
+- #4053 machinery check: the stage grammar's two readers registered.
+- #4049 fixer contract step 2: the mutation proof through `mutant_run.py`.
+- #4056 outside-contributor allowlist: one contributor added.
+- #4046, #4048, #4057, #4059 ci: main's measured self-test reads absorbed.
+
 ## v10.1.17
 
 **Patch stamp: 23 merges since v10.1.16 (`git log --first-parent --merges --format=%h v10.1.16..HEAD | wc -l`): the configuration-changing actions now need an administrator and Home Assistant 2025.6.0 is the minimum, a pump with no cooling circuit can be returned to heating automatically, and a stopping hot-water charge is no longer planned as one still running; the rest is test, record and tooling work.**
diff --git a/VERSION b/VERSION
index 6b748ef24c..9afa092387 100644
--- a/VERSION
+++ b/VERSION
@@ -1 +1 @@
-10.1.17
+10.1.18
diff --git a/custom_components/heatpump_optimizer/manifest.json b/custom_components/heatpump_optimizer/manifest.json
index 02056aacc9..f37e3cbcd9 100644
--- a/custom_components/heatpump_optimizer/manifest.json
+++ b/custom_components/heatpump_optimizer/manifest.json
@@ -25,5 +25,5 @@
     "scipy>=1.10.0",
     "threadpoolctl>=3.5.0"
   ],
-  "version": "10.1.17"
+  "version": "10.1.18"
 }
diff --git a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
index 2c8ee7851b..0b1578155b 100644
--- a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
+++ b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
@@ -11,7 +11,7 @@
 
 const CARD_TAG = "heatpump-optimizer-card";
 const EDITOR_TAG = "heatpump-optimizer-card-editor";
-const CARD_VERSION = "10.1.17";
+const CARD_VERSION = "10.1.18";
 
 // Home Assistant's default --primary-color (#03a9f4) is 2.63:1 on a white
 // card — too light for text or for white label text on a filled button.
diff --git a/dev/audit/harnesses/features_freeze.py b/dev/audit/harnesses/features_freeze.py
index 2a4d0d7a1c..99ce0e1dee 100644
--- a/dev/audit/harnesses/features_freeze.py
+++ b/dev/audit/harnesses/features_freeze.py
@@ -23,10 +23,24 @@ rather than a convention:
    top-level binding of tests/features.py or of tests/plants.py (the shared
    fixture plants, R11-ARBITER-PLANT) is refused, naming what it binds: a
    fixture two scripts read is imported from tests/plants.py, never pasted.
-   A copy is the same name bound by the same text up to comments and layout
-   (`ast.dump`), whose globals mean the same thing in the seam script: each
-   global it reads that the seam script binds at top level is bound there by
-   an import of the same module attribute, or by another copy. A statement
+   A copy is the same name bound by the same text up to comments, layout
+   and import aliases (`ast.dump` after `canonical`), whose globals mean the
+   same thing in the seam script: a global read through an import is spelled
+   as that import's origin before comparing, in each file by its own
+   imports, an attribute read on it joined to one dotted name, so `_SaCoord`
+   and `Coord` imported from one module attribute are one name, as are
+   `pkg.mod.X` and `_m.X` under `import pkg.mod as _m`, and a name imported
+   from tests/plants.py is its bare name there; a name a file binds both by
+   an import and otherwise is compared as written, and one the seam script
+   binds nowhere as the reference files spell it. Which reads are global is
+   Python's scope rule (`_Scopes`): a name an inner scope binds, as a
+   parameter, a comprehension variable or otherwise, is that scope's inside
+   it and the module's outside it. A class body reads a name it binds by the
+   order it runs: the module's before the binding, the class's after it. A
+   read the source cannot order (a conditional or looped binding, a walrus,
+   an annotation) is compared as written and must resolve like any other;
+   each other global it reads that the seam script binds at top level is
+   bound there by another copy. A statement
    reading a helper the seam script wrote differently is the script's own
    and is not refused. The condition reads seam scripts only: a copy inside
    tests/features.py is growth, which condition 2 refuses.
@@ -81,6 +95,7 @@ mandate 6893738184 and pending owner confirmation.
 from __future__ import annotations
 
 import ast
+import copy
 import json
 import sys
 from pathlib import Path
@@ -197,18 +212,290 @@ def _binds(node: ast.stmt) -> set[str]:
     return set()
 
 
+def _class_sets(node: ast.stmt) -> set[str]:
+    """The names one class-body statement leaves bound in the class once it
+    has run, whichever way it ran (a conditional or looped binding is none)."""
+    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom)):
+        return _binds(node)
+    if isinstance(node, ast.Assign):
+        out, todo = set(), list(node.targets)
+        while todo:
+            t = todo.pop()
+            if isinstance(t, ast.Name):
+                out.add(t.id)
+            elif isinstance(t, (ast.Tuple, ast.List)):
+                todo.extend(t.elts)
+            elif isinstance(t, ast.Starred):
+                todo.append(t.value)
+        return out
+    if isinstance(node, (ast.AugAssign, ast.AnnAssign)) and isinstance(node.target, ast.Name) and node.value:
+        return {node.target.id}
+    return set()
+
+
+def _before_binding(node: ast.stmt) -> list[ast.AST]:
+    """The parts of a class-body statement that run before it binds anything:
+    an assignment's value, a def's decorators and defaults, a class's
+    decorators, bases and keywords."""
+    if isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
+        return [node.value] if node.value else []
+    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
+        return [*node.decorator_list, *node.args.defaults, *(d for d in node.args.kw_defaults if d)]
+    if isinstance(node, ast.ClassDef):
+        return [*node.decorator_list, *node.bases, *node.keywords]
+    return []
+
+
+def _annotations(node: ast.stmt) -> list[ast.AST]:
+    """A class-body statement's annotations: Python 3.14 evaluates them lazily,
+    in a scope that sees the class as it stands when they are read."""
+    if isinstance(node, ast.AnnAssign):
+        return [node.annotation]
+    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
+        a = node.args
+        every = a.posonlyargs + a.args + a.kwonlyargs + [x for x in (a.vararg, a.kwarg) if x]
+        return [x.annotation for x in every if x.annotation] + ([node.returns] if node.returns else [])
+    return []
+
+
+class _Scope:
+    """One scope of a top-level statement: what it binds, what it declares
+    global, and the names it uses. A function's `nonlocal` declaration needs
+    no record: it names a binding of an enclosing function, which the search
+    meets. A class scope also records its body and, per name, the statements
+    that bind it, because a class body reads a name by the order it runs."""
+
+    def __init__(self, parent: _Scope | None, kind: str):
+        # kind: module, function, class, comprehension, annotation (type parameters)
+        self.parent, self.kind = parent, kind
+        self.bound: set[str] = set()
+        self.globals: set[str] = set()
+        self.nonlocals: set[str] = set()
+        self.uses: list[ast.Name] = []
+        self.body: list[ast.stmt] = []
+        self.stmt = -1  # the class-body statement being visited
+        self.binds_at: dict[str, set[int]] = {}
+        self.stmt_of: dict[int, int] = {}
+
+    def bind(self, *names: str) -> None:
+        self.bound.update(names)
+        for name in names:
+            self.binds_at.setdefault(name, set()).add(self.stmt)
+
+    def use(self, node: ast.Name) -> None:
+        self.uses.append(node)
+        self.stmt_of[id(node)] = self.stmt
+
+    def is_module(self, node: ast.Name) -> bool | None:
+        """Whether a name used in this scope is the module's, by Python's rule:
+        a global declaration wins, a binding here keeps it local, and an
+        enclosing class scope is skipped by everything nested in it but an
+        annotation scope. A class body's own read of a name the class binds is
+        `_class_read`'s. None is a use the source cannot decide."""
+        name = node.id
+        scope, first = self, True
+        while scope.kind != "module":
+            if name in scope.globals:
+                return True
+            if first and scope.kind == "class" and name in scope.bound and name not in scope.nonlocals:
+                return scope._class_read(node)
+            if (first and scope.kind == "annotation" and name not in scope.bound
+                    and scope.parent.kind == "class" and name in scope.parent.bound):
+                return None  # it reads the class as it stands when evaluated, else the module
+            if (first or scope.kind != "class") and name in scope.bound:
+                return False
+            scope, first = scope.parent, False
+        return True
+
+    def _class_read(self, node: ast.Name) -> bool | None:
+        """A class body reads by LOAD_NAME: the class's binding if one has run,
+        else the module's. Statements run once, in order, so a read is the
+        module's before the class's first binding (that binding's own value,
+        defaults, decorators and bases included) or after an unconditional
+        `del`, and the class's after an unconditional binding; a conditional
+        or looped binding, a walrus and an annotation leave it undecided."""
+        if not isinstance(node.ctx, ast.Load):
+            return False
+        name, i = node.id, self.stmt_of[id(node)]
+        at = self.binds_at.get(name, set())
+        bare = lambda s: isinstance(s, ast.AnnAssign) and s.value is None  # noqa: E731
+        state: bool | None = True
+        for j, s in enumerate(self.body[:i]):
+            if j not in at or bare(s):
+                continue
+            if isinstance(s, ast.Delete) and any(isinstance(t, ast.Name) and t.id == name for t in s.targets):
+                state = True
+            else:
+                state = False if name in _class_sets(s) else None
+        stmt = self.body[i]
+        inside = lambda parts: any(n is node for p in parts for n in ast.walk(p))  # noqa: E731
+        if inside(_annotations(stmt)):
+            return None
+        if i not in at:
+            return state
+        walrus = any(isinstance(n, ast.NamedExpr) and n.target.id == name for n in ast.walk(stmt))
+        return state if inside(_before_binding(stmt)) and not walrus else None
+
+
+class _Scopes(ast.NodeVisitor):
+    """Builds the scope tree of one top-level statement. A def's decorators,
+    defaults and annotations, a class's bases and keywords, and a
+    comprehension's first iterable are evaluated in the enclosing scope; a
+    type parameter binds in a scope between the two; a walrus binds in the
+    nearest scope that is no comprehension."""
+
+    def __init__(self):
+        self.scope = self.module = _Scope(None, "module")
+        self.all = [self.module]
+
+    def _enter(self, kind: str) -> _Scope:
+        self.scope = _Scope(self.scope, kind)
+        self.all.append(self.scope)
+        return self.scope
+
+    def _visit_in(self, scope: _Scope, nodes) -> None:
+        saved, self.scope = self.scope, scope
+        for n in nodes:
+            if n is not None:
+                self.visit(n)
+        self.scope = saved
+
+    def _type_params(self, node) -> _Scope:
+        params = getattr(node, "type_params", None) or []
+        if not params:
+            return self.scope
+        outer = self.scope
+        tp = self._enter("annotation")
+        tp.bind(*(p.name for p in params))
+        self.scope = outer
+        self._visit_in(tp, [b for p in params for b in (getattr(p, "bound", None), getattr(p, "default_value", None))])
+        return tp
+
+    def _function(self, node, args: ast.arguments, body) -> None:
+        self._visit_in(self.scope, args.defaults + args.kw_defaults)
+        outer = self.scope
+        inner = self._type_params(node) if not isinstance(node, ast.Lambda) else outer
+        every = args.posonlyargs + args.args + args.kwonlyargs + [a for a in (args.vararg, args.kwarg) if a]
+        self._visit_in(inner, [a.annotation for a in every] + [getattr(node, "returns", None)])
+        self.scope = inner
+        fn = self._enter("function")
+        fn.bind(*(a.arg for a in every))
+        self._visit_in(fn, body if isinstance(body, list) else [body])
+        self.scope = outer
+
+    def visit_FunctionDef(self, node) -> None:
+        self._visit_in(self.scope, node.decorator_list)
+        self.scope.bind(node.name)
+        self._function(node, node.args, node.body)
+
+    visit_AsyncFunctionDef = visit_FunctionDef
+
+    def visit_Lambda(self, node) -> None:
+        self._function(node, node.args, node.body)
+
+    def visit_ClassDef(self, node) -> None:
+        self._visit_in(self.scope, node.decorator_list)
+        self.scope.bind(node.name)
+        outer = self.scope
+        inner = self._type_params(node)
+        self._visit_in(inner, node.bases + node.keywords)
+        self.scope = inner
+        cls = self._enter("class")
+        cls.body = node.body
+        for cls.stmt, stmt in enumerate(node.body):
+            self._visit_in(cls, [stmt])
+        self.scope = outer
+
+    def _comprehension(self, node, results) -> None:
+        first, *rest = node.generators
+        self.visit(first.iter)
+        outer = self.scope
+        comp = self._enter("comprehension")
+        self._visit_in(comp, [first.target, *first.ifs]
+                       + [n for g in rest for n in (g.target, g.iter, *g.ifs)] + results)
+        self.scope = outer
+
+    def visit_ListComp(self, node) -> None:
+        self._comprehension(node, [node.elt])
+
+    visit_SetComp = visit_GeneratorExp = visit_ListComp
+
+    def visit_DictComp(self, node) -> None:
+        self._comprehension(node, [node.key, node.value])
+
+    def visit_NamedExpr(self, node) -> None:
+        self.visit(node.value)
+        scope = self.scope
+        while scope.kind == "comprehension":
+            scope = scope.parent
+        scope.bind(node.target.id)
+        scope.use(node.target)
+
+    def visit_Global(self, node) -> None:
+        self.scope.globals.update(node.names)
+
+    def visit_Nonlocal(self, node) -> None:
+        self.scope.nonlocals.update(node.names)
+
+    def visit_Import(self, node) -> None:
+        self.scope.bind(*((a.asname or a.name).split(".")[0] for a in node.names))
+
+    def visit_ImportFrom(self, node) -> None:
+        self.scope.bind(*(a.asname or a.name for a in node.names if a.name != "*"))
+
+    def visit_ExceptHandler(self, node) -> None:
+        if node.name:
+            self.scope.bind(node.name)
+        self.generic_visit(node)
+
+    def visit_MatchAs(self, node) -> None:
+        if node.name:
+            self.scope.bind(node.name)
+        self.generic_visit(node)
+
+    def visit_MatchStar(self, node) -> None:
+        if node.name:
+            self.scope.bind(node.name)
+
+    def visit_MatchMapping(self, node) -> None:
+        if node.rest:
+            self.scope.bind(node.rest)
+        self.generic_visit(node)
+
+    def visit_Name(self, node) -> None:
+        if not isinstance(node.ctx, ast.Load):
+            self.scope.bind(node.id)
+        self.scope.use(node)
+
+
+def _resolved(node: ast.stmt) -> list[tuple[ast.Name, bool | None]]:
+    """Each name node in one top-level statement with `_Scope.is_module`'s answer."""
+    scopes = _Scopes()
+    scopes.visit(node)
+    return [(n, s.is_module(n)) for s in scopes.all for n in s.uses]
+
+
+def _module_names(node: ast.stmt) -> list[ast.Name]:
+    """Every name node in one top-level statement that Python resolves to the
+    module: a read, a write at its own level, or a write a `global`
+    declaration sends there (any other write binds its own scope). A use the
+    source cannot decide is not one, so it is compared as written."""
+    return [n for n, mod in _resolved(node) if mod]
+
+
 def _global_reads(node: ast.stmt) -> set[str]:
-    """The names a top-level statement reads from its module: every name it
-    loads, less its parameters, the names it stores and its nested defs."""
-    local = set()
-    for n in ast.walk(node):
-        if isinstance(n, ast.arg):
-            local.add(n.arg)
-        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
-            local.add(n.id)
-        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
-            local.add(n.name)
-    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)} - local
+    """The names a top-level statement may read from its module, by Python's
+    scope rule (`_Scopes`): a name an inner scope binds is that scope's
+    wherever it is read there, and the module's wherever it is read outside;
+    a read the source cannot decide counts, so its binding must resolve."""
+    return {n.id for n, mod in _resolved(node) if mod is not False and isinstance(n.ctx, ast.Load)}
+
+
+def _undecided_reads(node: ast.stmt) -> set[str]:
+    """The names a top-level statement reads where the source cannot say whose
+    binding answers: `canonical` leaves them as written, so even an import-bound
+    one must resolve to the reference files' origin."""
+    return {n.id for n, mod in _resolved(node) if mod is None and isinstance(n.ctx, ast.Load)}
 
 
 def _import_origin(node: ast.Import | ast.ImportFrom, name: str) -> tuple:
@@ -221,6 +508,68 @@ def _import_origin(node: ast.Import | ast.ImportFrom, name: str) -> tuple:
     raise KeyError(name)
 
 
+def _origin_text(origin: tuple, plants_names: frozenset[str]) -> str:
+    """One import origin as a dotted name: `from a import b` and `import a.b`
+    are `a.b`; an attribute of tests/plants.py that file binds is its bare name."""
+    if len(origin) == 1:
+        return origin[0]
+    module, level, attr = origin
+    if (module, level) == (Path(PLANTS).stem, 0) and attr in plants_names:
+        return attr
+    return "." * level + (f"{module}." if module else "") + attr
+
+
+def import_names(tree: ast.Module, plants_names: frozenset[str] = frozenset()) -> dict[str, str]:
+    """Each name the file binds at top level only by imports of one origin,
+    mapped to that origin as `_origin_text` spells it. A name also bound by an
+    assignment or a def, or imported from two origins, is left out: which
+    binding a read meets then depends on the order of execution, so it is
+    compared as written."""
+    seen: dict[str, set[str | None]] = {}
+    for node in tree.body:
+        for name in _binds(node):
+            seen.setdefault(name, set()).add(
+                _origin_text(_import_origin(node, name), plants_names)
+                if isinstance(node, (ast.Import, ast.ImportFrom)) else None)
+    return {k: next(iter(v)) for k, v in seen.items() if len(v) == 1 and None not in v}
+
+
+class _Origins(ast.NodeTransformer):
+    """Spells each use of an import-bound global (`names`, the nodes
+    `_module_names` returns) as its origin, and an attribute read on it as one
+    dotted name, so `X`, `_A.X` and `pkg.mod.X` reading one module attribute
+    dump alike. A use an inner scope binds is left as written."""
+
+    def __init__(self, reads: dict[str, str], names: set[int]):
+        self.reads, self.names = reads, names
+
+    def visit_Name(self, n: ast.Name) -> ast.AST:
+        if id(n) in self.names and n.id in self.reads:
+            return ast.Name(id=self.reads[n.id], ctx=n.ctx)
+        return n
+
+    def visit_Global(self, n: ast.Global) -> ast.AST:
+        n.names = [self.reads.get(name, name) for name in n.names]
+        return n
+
+    def visit_Attribute(self, n: ast.Attribute) -> ast.AST:
+        base = n.value
+        n.value = self.visit(base)
+        if n.value is not base and isinstance(n.value, ast.Name):
+            return ast.Name(id=f"{n.value.id}.{n.attr}", ctx=n.ctx)
+        return n
+
+
+def canonical(node: ast.stmt, imports: dict[str, str]) -> str:
+    """`ast.dump` of one top-level statement with every global it reads
+    through an import spelled as that import's origin (`import_names`)."""
+    if not any(n.id in imports for n in _module_names(node)):
+        return ast.dump(node)
+    node = copy.deepcopy(node)
+    names = {id(n) for n in _module_names(node) if n.id in imports}
+    return ast.dump(_Origins(imports, names).visit(node))
+
+
 def copies(seam_tree: ast.Module, reference: list[ast.Module], plants_names: frozenset[str] = frozenset()
            ) -> list[ast.stmt]:
     """The top-level statements of a seam script that condition 4 refuses,
@@ -228,24 +577,34 @@ def copies(seam_tree: ast.Module, reference: list[ast.Module], plants_names: fro
     is_import = lambda n: isinstance(n, (ast.Import, ast.ImportFrom))  # noqa: E731
     texts: dict[str, set[str]] = {}
     origins: dict[str, set[tuple]] = {}
+    spelled: dict[str, set[str]] = {}
     for tree in reference:
+        imports = import_names(tree, plants_names)
+        for name, origin in imports.items():
+            spelled.setdefault(name, set()).add(origin)
         for node in tree.body:
             for name in _binds(node):
                 if is_import(node):
                     origins.setdefault(name, set()).add(_import_origin(node, name))
                 else:
-                    texts.setdefault(name, set()).add(ast.dump(node))
+                    texts.setdefault(name, set()).add(canonical(node, imports))
     plants_module = Path(PLANTS).stem
+    seam_imports = import_names(seam_tree, plants_names)
     top: dict[str, list[ast.stmt]] = {}
     for node in seam_tree.body:
         for name in _binds(node):
             top.setdefault(name, []).append(node)
+    # A global the seam script binds nowhere reads as the reference files spell it.
+    spelling = {name: next(iter(o)) for name, o in spelled.items() if len(o) == 1 and name not in top}
+    spelling.update(seam_imports)
     same = {id(n): n for n in seam_tree.body
-            if not is_import(n) and any(ast.dump(n) in texts.get(b, ()) for b in _binds(n))}
+            if not is_import(n) and any(canonical(n, spelling) in texts.get(b, ()) for b in _binds(n))}
 
-    def resolves(binding: ast.stmt, name: str) -> bool:
+    def resolves(binding: ast.stmt, name: str, written: bool) -> bool:
         if not is_import(binding):
             return id(binding) in same
+        if name in seam_imports and not written:  # spelled as its origin, so the text comparison compared it
+            return True
         origin = _import_origin(binding, name)
         return origin in origins.get(name, ()) or (origin == (plants_module, 0, name) and name in plants_names)
 
@@ -253,7 +612,9 @@ def copies(seam_tree: ast.Module, reference: list[ast.Module], plants_names: fro
     while changed:  # dropping one statement can unresolve another's read: to a fixpoint
         changed = False
         for key, node in list(same.items()):
-            if not all(resolves(b, g) for g in _global_reads(node) - _binds(node) for b in top.get(g, ())):
+            written = _undecided_reads(node)
+            if not all(resolves(b, g, g in written)
+                       for g in _global_reads(node) - _binds(node) for b in top.get(g, ())):
                 del same[key]
                 changed = True
     return [n for n in seam_tree.body if id(n) in same]
diff --git a/dev/audit/harnesses/r11_arbiter_plant_alias.py b/dev/audit/harnesses/r11_arbiter_plant_alias.py
new file mode 100644
index 0000000000..843fab5c78
--- /dev/null
+++ b/dev/audit/harnesses/r11_arbiter_plant_alias.py
@@ -0,0 +1,82 @@
+#!/usr/bin/env python3
+"""The copy guard across import aliases (group R11-ARBITER-PLANT, phase 2; features_freeze.py condition 4).
+
+Metric: the `copy:` refusals `features_freeze.tree_refusals` prints for the tree at --at, by the guard as it
+stands at --guard; with --plant-alias, also those of the same tree with tests/plants.py's `_t2_coord` appended
+to tests/features_plan.py through three seam aliases (control A, as #3907's head wrote it).
+Run:      python3 dev/audit/harnesses/r11_arbiter_plant_alias.py --at SHA --guard SHA [--plant-alias]
+          (from the repository root; each SHA is read by `git archive`, the working tree is not read)
+Expected: guard at this group's head, tree at its merge base: _dhw_ctx and _hsr_opt refused; tree at the head:
+          none; control A at the head: _t2_coord refused.
+Null:     the guard at the merge base, on the same trees, refuses none of them (the text rule the group replaces).
+Baseline: the merge base of the pull request that lands this file.
+"""
+import argparse
+import importlib.util
+import io
+import json
+import subprocess
+import sys
+import tarfile
+import tempfile
+from pathlib import Path
+
+GUARD = "dev/audit/harnesses/features_freeze.py"
+ALIASES = ("\n\nfrom harness import FakeEntry as _FfzEntry\n"
+           "from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _FfzCoord\n"
+           "from plants import _T2_DATA as _FFZ_T2\n\n\n")
+
+
+def tree(sha: str, dest: Path) -> None:
+    """The files the guard reads, at `sha`, under `dest`."""
+    blob = subprocess.run(["git", "archive", sha, "tests", "custom_components/heatpump_optimizer/manifest.json"],
+                          check=True, capture_output=True).stdout
+    with tarfile.open(fileobj=io.BytesIO(blob)) as tar:
+        tar.extractall(dest, filter="data")
+
+
+def guard(sha: str, root: Path):
+    """features_freeze.py as it stands at `sha`, loaded over the tree at `root`."""
+    path = root / GUARD
+    path.parent.mkdir(parents=True, exist_ok=True)
+    path.write_text(subprocess.run(["git", "show", f"{sha}:{GUARD}"], check=True, capture_output=True,
+                                   text=True).stdout)
+    spec = importlib.util.spec_from_file_location(f"ffz_{sha}", path)
+    mod = importlib.util.module_from_spec(spec)
+    spec.loader.exec_module(mod)
+    return mod
+
+
+def planted(mod, root: Path) -> list[str]:
+    """Control A: `_t2_coord` re-spelled through seam aliases, appended to the plan seam script."""
+    import ast
+    plants = (root / mod.PLANTS).read_text()
+    (node,) = [n for n in ast.parse(plants).body if isinstance(n, ast.FunctionDef) and n.name == "_t2_coord"]
+    src = "".join(plants.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])
+    text = ALIASES + (src.replace("HeatPumpOptimizerCoordinator(", "_FfzCoord(").replace("FakeEntry(", "_FfzEntry(")
+                      .replace("_T2_DATA", "_FFZ_T2"))
+    seams = {str(p.relative_to(root)): p.read_text() for p in sorted((root / "tests").glob("features_*.py"))}
+    seams["tests/features_plan.py"] += text
+    return mod.refusals((root / mod.FROZEN_SCRIPT).read_text(), json.loads((root / mod.MANIFEST).read_text()),
+                        seams, plants_source=plants)
+
+
+def main() -> int:
+    ap = argparse.ArgumentParser()
+    ap.add_argument("--at", required=True)
+    ap.add_argument("--guard", required=True)
+    ap.add_argument("--plant-alias", action="store_true")
+    a = ap.parse_args()
+    with tempfile.TemporaryDirectory() as tmp:
+        root = Path(tmp)
+        tree(a.at, root)
+        mod = guard(a.guard, root)
+        out = planted(mod, root) if a.plant_alias else mod.tree_refusals(root)
+    copies = sorted(r.split(",")[0].split(" binds ")[1] for r in out if r.startswith("copy:"))
+    print(f"RESULT at={a.at[:10]} guard={a.guard[:10]} plant_alias={int(a.plant_alias)} "
+          f"copies={len(copies)} names={','.join(copies) or '-'} other_refusals={len(out) - len(copies)}")
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/dev/audit/rounds/round4/D6/claims.json b/dev/audit/rounds/round4/D6/claims.json
index 984950dba1..9296a3b852 100644
--- a/dev/audit/rounds/round4/D6/claims.json
+++ b/dev/audit/rounds/round4/D6/claims.json
@@ -373,7 +373,7 @@
   "source": "manifest.json",
   "claim": "manifest version equals VERSION",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented='10.1.17' measured='10.1.17'",
+  "result": "documented='10.1.18' measured='10.1.18'",
   "verdict": "true",
   "truth": ""
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index 7bb3c1a66d..cef7e6ac2f 100644
--- a/dev/audit/rounds/round4/D6/claims.md
+++ b/dev/audit/rounds/round4/D6/claims.md
@@ -45,7 +45,7 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C39 | `docs/architecture.md:module map` | sensor.py -- 62 sensors | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=62 measured=62 | **true** |  |
 | C40 | `docs/architecture.md:module map` | switch.py -- the comment names every switch the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'], the platform constructs ['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'] | **true** |  |
 | C41 | `docs/architecture.md:module map` | binary_sensor.py -- the comment names every binary sensor the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'], the platform constructs ['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'] | **true** |  |
-| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.1.17' measured='10.1.17' | **true** |  |
+| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.1.18' measured='10.1.18' | **true** |  |
 | C43 | `hacs.json` | hacs.json requires Home Assistant 2025.6.0 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
 | C44 | `README.md badge` | Home Assistant 2025.6.0+ badge matches hacs.json | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
 | C45 | `README.md Requirements` | Home Assistant 2025.6.0 or newer | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
diff --git a/dev/programme/delivery/4030.md b/dev/programme/delivery/4030.md
new file mode 100644
index 0000000000..b39aa1586f
--- /dev/null
+++ b/dev/programme/delivery/4030.md
@@ -0,0 +1 @@
+- [#4030](https://github.com/tvofi/heatpump_optimizer/pull/4030) — **open**, R11-CARRY-TICK-OWED: carries (R11-CARRY-TICK-OWED)
diff --git a/tests/closures.json b/tests/closures.json
index 9c4a537a78..f520d3d25d 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -3135,6 +3135,7 @@
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
    "tests/features_actuation.py",
+   "tests/golden.py",
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/components/__init__.py",
@@ -3258,6 +3259,7 @@
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
    "tests/features_inputs.py",
+   "tests/golden.py",
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/components/__init__.py",
@@ -3535,6 +3537,7 @@
    "custom_components/heatpump_optimizer/wood_fuel.py",
    "tests/features_surface.py",
    "tests/fixtures/tuya_heat_pump_000004k4z6.json",
+   "tests/golden.py",
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/components/__init__.py",
@@ -5911,6 +5914,7 @@
    "dev/audit/harnesses/r11_actuation_lost_writes.py",
    "dev/audit/harnesses/r11_actuation_ported.py",
    "dev/audit/harnesses/r11_advisor_measures.py",
+   "dev/audit/harnesses/r11_arbiter_plant_alias.py",
    "dev/audit/harnesses/r11_card_pipe_hit.mjs",
    "dev/audit/harnesses/r11_carry_d0_continuation_sweep.py",
    "dev/audit/harnesses/r11_comments_production_reconcile.py",
@@ -7282,7 +7286,7 @@
   },
   "tests/block_duty.py": {
    "rc": 0,
-   "seconds": 30.4
+   "seconds": 12.6
   },
   "tests/boost_drift_replay.py": {
    "rc": 0,
@@ -7318,7 +7322,7 @@
   },
   "tests/doc_claims.py": {
    "rc": 0,
-   "seconds": 59.9
+   "seconds": 25.6
   },
   "tests/dst_checks.py": {
    "rc": 0,
@@ -7344,6 +7348,10 @@
    "rc": 0,
    "seconds": 5.1
   },
+  "tests/features_inputs.py": {
+   "rc": 0,
+   "seconds": 18.7
+  },
   "tests/features_plan.py": {
    "rc": 0,
    "seconds": 76.3
@@ -7354,7 +7362,7 @@
   },
   "tests/finite_boundary.py": {
    "rc": 0,
-   "seconds": 219.3
+   "seconds": 84.1
   },
   "tests/frontend.py": {
    "rc": 0,
@@ -7366,7 +7374,7 @@
   },
   "tests/guard_pins.py": {
    "rc": 0,
-   "seconds": 27.8
+   "seconds": 12.0
   },
   "tests/ha_contract.py": {
    "rc": 0,
@@ -7374,15 +7382,15 @@
   },
   "tests/harness_headers.py": {
    "rc": 0,
-   "seconds": 443.6
+   "seconds": 221.2
   },
   "tests/layout.py": {
    "rc": 0,
-   "seconds": 18.6
+   "seconds": 8.3
   },
   "tests/manual_plan.py": {
    "rc": 0,
-   "seconds": 13.9
+   "seconds": 6.4
   },
   "tests/md_tables.mjs": {
    "rc": 0,
@@ -7406,7 +7414,7 @@
   },
   "tests/stress.py": {
    "rc": 0,
-   "seconds": 1579.2
+   "seconds": 764.4
   },
   "tests/structure.py": {
    "rc": 0,
@@ -7414,7 +7422,7 @@
   },
   "tests/typing_ruler.py": {
    "rc": 0,
-   "seconds": 0.7
+   "seconds": 0.3
   },
   "tests/validate.py": {
    "rc": 0,
diff --git a/tests/entities.py b/tests/entities.py
index b0350df425..a2a605de5a 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -45942,22 +45942,362 @@ _ffz_c = {
     "own K": _ffz_copies("K = 2" + _FFZ_F),
     "copied K": _ffz_copies("K = 1" + _FFZ_F),
     "K from elsewhere": _ffz_copies("from other import K" + _FFZ_F),
-    "the frozen file's import": _ffz_copies("from other import K" + _FFZ_F, frozen="from other import K\n",
-                                            plants="def f():\n    return K\n"),
+    "the frozen file's import": _ffz_copies("from other import K" + _FFZ_F, frozen="from other import K" + _FFZ_F,
+                                            plants="J = 0\n"),
+    "an alias of the frozen file's import": _ffz_copies("from other import K as J\n\n\ndef f():\n    return J\n",
+                                                        frozen="from other import K" + _FFZ_F, plants="J = 0\n"),
+    "an alias of a plants name": _ffz_copies("from plants import K as J\n\n\ndef f():\n    return J\n"),
+    "K assigned under another name": _ffz_copies("J = 1\n\n\ndef f():\n    return J\n"),
     "K unbound": _ffz_copies(_FFZ_F),
     "f rewritten": _ffz_copies("K = 1\n\n\ndef f():\n    return K + 0\n"),
     "comments and layout": _ffz_copies("K = 1  # one\n\n\ndef f():  # the same\n\n    return (K)\n"),
 }
 R.check(
     "null control (copy, the resolution rule): a same-text def is a copy when the global it reads is "
-    "imported from tests/plants.py, imported as tests/features.py imports it, copied beside it or bound "
-    "nowhere; it is the script's own when that global is bound differently or the def's text differs",
+    "imported from tests/plants.py, imported as tests/features.py imports it, either under another alias, "
+    "copied beside it or bound nowhere; it is the script's own when that global is bound differently, "
+    "by an assignment under another name included, or the def's text differs",
     _ffz_c == {"import from plants": ["f"], "own K": [], "copied K": ["K", "f"], "K from elsewhere": [],
-               "the frozen file's import": ["f"], "K unbound": ["f"], "f rewritten": ["K"],
+               "the frozen file's import": ["f"], "an alias of the frozen file's import": ["f"],
+               "an alias of a plants name": ["f"], "K assigned under another name": [],
+               "K unbound": ["f"], "f rewritten": ["K"],
                "comments and layout": ["K", "f"]},
     str(_ffz_c),
 )
 
+# Control A (R11-ARBITER-PLANT phase 2): tests/plants.py's `_t2_coord` re-spelled
+# through seam aliases, as #3907's head wrote it in the plan seam script, is a
+# copy; the text rule alone read it as the script's own.
+_ffz_t2_src = _ffz_stmt(_FFZ_PLANTS, "_t2_coord")[2]
+_ffz_t2_alias = ("\n\nfrom harness import FakeEntry as _FfzEntry  # noqa: E402\n"
+                 "from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _FfzCoord  # noqa: E402\n"
+                 "from plants import _T2_DATA as _FFZ_T2  # noqa: E402\n\n\n"
+                 + _ffz_t2_src.replace("HeatPumpOptimizerCoordinator(", "_FfzCoord(")
+                 .replace("FakeEntry(", "_FfzEntry(").replace("_T2_DATA", "_FFZ_T2"))
+_ffz_r_alias = _ffz.refusals(_FFZ_SRC, _FFZ_MAN, {_FFZ_PLAN_PATH: _FFZ_PLAN + _ffz_t2_alias},
+                             plants_source=_FFZ_PLANTS)
+# Control B: the same def reading a name the seam script binds by assignment
+# in place of the plants import is the script's own.
+_ffz_t2_own = ("\n\n_FFZ_T2 = dict()\n\n\n" + _ffz_t2_src.replace("_T2_DATA", "_FFZ_T2"))
+_ffz_r_own = _ffz.refusals(_FFZ_SRC, _FFZ_MAN, {_FFZ_PLAN_PATH: _FFZ_PLAN + _ffz_t2_own},
+                           plants_source=_FFZ_PLANTS)
+R.check(
+    "null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with "
+    "every global it reads imported under another alias is refused by name; reading a name the script "
+    "binds by assignment instead, it is the script's own",
+    "_FFZ_T2" in _ffz_t2_alias and "_FfzCoord(" in _ffz_t2_alias and "_FfzEntry(" in _ffz_t2_alias
+    and len(_ffz_r_alias) == 1 and " binds _t2_coord," in _ffz_r_alias[0]
+    and _ffz_r_own == [],
+    f"{_ffz_r_alias} {_ffz_r_own}"[:900],
+)
+
+# The canonicaliser's input domain. Each pair of the four import spellings of a
+# module attribute is driven, at the same origin and at another. A same-text def
+# is a copy exactly when its spelling resolves to the frozen file's origin. A name
+# bound twice in one file, by an import and an assignment, is compared as written.
+_FFZ_FORMS = {
+    "from": ("from {m} import X\n", "X()"),
+    "from-as": ("from {m} import X as _A{i}\n", "_A{i}()"),
+    "module": ("import {m}\n", "{m}.X()"),
+    "module-as": ("import {m} as _M{i}\n", "_M{i}.X()"),
+}
+
+
+def _ffz_form(form, module, i):
+    imp, call = _FFZ_FORMS[form]
+    return imp.format(m=module, i=i) + "\n\ndef f():\n    return " + call.format(m=module, i=i) + "\n"
+
+
+_ffz_grid = {}
+for _ffz_rf in _FFZ_FORMS:
+    for _ffz_sf in _FFZ_FORMS:
+        for _ffz_mod in ("pkg.mod", "pkg.other"):
+            _ffz_got = _ffz_copies(_ffz_form(_ffz_sf, _ffz_mod, 2), frozen=_ffz_form(_ffz_rf, "pkg.mod", 1),
+                                   plants="J = 0\n")
+            _ffz_grid[(_ffz_rf, _ffz_sf, _ffz_mod)] = _ffz_got
+_ffz_want = {k: (["f"] if k[2] == "pkg.mod" else []) for k in _ffz_grid}
+_ffz_edge = {
+    "relative": _ffz_copies("from .mod import X as Y\n\n\ndef f():\n    return Y()\n",
+                            frozen="from .mod import X\n\n\ndef f():\n    return X()\n", plants="J = 0\n"),
+    "relative, another level": _ffz_copies("from ..mod import X\n\n\ndef f():\n    return X()\n",
+                                           frozen="from .mod import X\n\n\ndef f():\n    return X()\n",
+                                           plants="J = 0\n"),
+    "a parameter of the import's name": _ffz_copies(
+        "from b import X\n\n\ndef f(X):\n    return X\n",
+        frozen="from a import X\n\n\ndef f(X):\n    return X\n", plants="J = 0\n"),
+    "a name imported and assigned": _ffz_copies(
+        "from a import X as Y\n\n\ndef f():\n    return Y\n",
+        frozen="from a import X\nX = 1\n\n\ndef f():\n    return X\n", plants="J = 0\n"),
+}
+R.check(
+    f"null control (copy, the import forms): over {len(_ffz_grid)} pairs of a frozen-file and a seam "
+    "spelling of one module attribute or another, a same-text def is a copy exactly when both resolve "
+    "to one origin; a relative import matches at its own level only, a parameter "
+    "shadowing the import is the def's own name, and a name a file also assigns is compared as written",
+    len(_ffz_grid) == 32 and _ffz_grid == _ffz_want
+    and _ffz_edge == {"relative": ["f"], "relative, another level": [],
+                      "a parameter of the import's name": ["f"], "a name imported and assigned": []},
+    str({k: v for k, v in _ffz_grid.items() if v != _ffz_want[k]})[:600] + " " + str(_ffz_edge),
+)
+
+# The canonicaliser's scopes (fix review of #4030: an inner scope binding the
+# import-bound name hid the outer read from the alias spelling). Python's scope
+# rule decides which reads are the module's. _FFZ_SHADOWS is every construct
+# that binds a name in a scope nested inside a top-level def. Each is planted in
+# `g` beside an outer read of the imported X. _FFZ_OUTER is every part of a
+# nested construct evaluated in the enclosing scope, plus class scope, which no
+# nested function sees. There the seam spells the read Y. Each form is driven
+# aliased to the frozen file's origin (a copy), as written (a copy) and aliased
+# to another origin (the script's own). A shadow form is driven once more
+# binding the seam's alias name Y inside, on both sides: only the seam imports Y,
+# so a binding the guard missed would re-spell one side alone.
+_FFZ_SHADOWS = {
+    "parameter": "def g(X):\n        return X",
+    "positional-only parameter": "def g(X, /):\n        return X",
+    "keyword-only parameter": "def g(*, X):\n        return X",
+    "star parameter": "def g(*X):\n        return X",
+    "double-star parameter": "def g(**X):\n        return X",
+    "lambda parameter": "g = lambda X: X",
+    "list comprehension": "g = [X for X in range(3)]",
+    "set comprehension": "g = {X for X in range(3)}",
+    "dict comprehension": "g = {X: X for X in range(3)}",
+    "generator": "g = list(X for X in range(3))",
+    "a later generator's target": "g = [X for _ in range(2) for X in range(3)]",
+    "assignment": "def g():\n        X = 1\n        return X",
+    "augmented assignment": "def g():\n        X += 1\n        return X",
+    "annotated assignment": "def g():\n        X: int = 1\n        return X",
+    "for target": "def g():\n        for X in range(3):\n            pass\n        return X",
+    "with target": "def g(c):\n        with c as X:\n            return X",
+    "except name": "def g():\n        try:\n            pass\n        except ValueError as X:\n            return X",
+    "import": "def g():\n        import X\n        return X",
+    "from-import": "def g():\n        from b import X\n        return X",
+    "nested def": "def g():\n        def X():\n            pass\n        return X",
+    "nested class": "def g():\n        class X:\n            pass\n        return X",
+    "del": "def g():\n        del X\n        return X",
+    "walrus": "def g():\n        if (X := 1):\n            return X",
+    "walrus in a comprehension": "def g():\n        [(X := i) for i in range(3)]\n        return X",
+    "match capture": "def g(v):\n        match v:\n            case X:\n                return X",
+    "match as": "def g(v):\n        match v:\n            case [1] as X:\n                return X",
+    "match star": "def g(v):\n        match v:\n            case [*X]:\n                return X",
+    "match mapping rest": "def g(v):\n        match v:\n            case {**X}:\n                return X",
+    "class body": "class g:\n        X = 1\n        Z = X",
+    "nonlocal": "def g():\n        X = 1\n\n        def h():\n            nonlocal X\n            return X\n        return h",
+    "type parameter": "def g[X]():\n        return X",
+    "async def parameter": "async def g(X):\n        return X",
+    "except-star name": "def g():\n        try:\n            pass\n        except* ValueError as X:\n            return X",
+    "match class keyword": "def g(v):\n        match v:\n            case int(real=X):\n                return X",
+}
+_FFZ_OUTER = {
+    "default": "def g(X={N}):\n        return X",
+    "keyword-only default": "def g(*, X={N}):\n        return X",
+    "lambda default": "g = lambda X={N}: X",
+    "decorator": "@{N}\n    def g(X):\n        return X",
+    "annotation": "def g(X: {N}) -> {N}:\n        return X",
+    "class base": "class g({N}):\n        X = 1",
+    "class keyword": "class g(metaclass={N}):\n        X = 1",
+    "first iterable": "g = [X for X in {N}]",
+    "class scope skipped": "class g:\n        X = 1\n\n        def m(self):\n            return {N}",
+    "global declaration": "def g():\n        global {N}\n        {N} = 1\n        return {N}",
+}
+
+
+def _ffz_scoped(inner, seam_name, module):
+    """(seam, frozen) texts: a def `f` reading the imported X at its own level beside `inner`."""
+    head = "from {m} import X{a}\n\n\ndef f():\n    {i}\n    return {n}(), g\n"
+    alias = "" if seam_name == "X" else " as " + seam_name
+    return (head.format(m=module, a=alias, i=inner.replace("{N}", seam_name), n=seam_name),
+            head.format(m="a", a="", i=inner.replace("{N}", "X"), n="X"))
+
+
+_ffz_scope = {}
+for _ffz_kind, _ffz_forms in (("shadow", _FFZ_SHADOWS), ("outer", _FFZ_OUTER)):
+    for _ffz_label, _ffz_inner in _ffz_forms.items():
+        for _ffz_case, _ffz_n, _ffz_mod in (("aliased", "Y", "a"), ("as written", "X", "a"),
+                                            ("another origin", "Y", "b")):
+            _ffz_s, _ffz_fr = _ffz_scoped(_ffz_inner, _ffz_n, _ffz_mod)
+            _ffz_scope[(_ffz_kind, _ffz_label, _ffz_case)] = _ffz_copies(_ffz_s, frozen=_ffz_fr, plants="J = 0\n")
+        if _ffz_kind == "shadow":
+            _ffz_s, _ffz_fr = _ffz_scoped(_ffz_inner.replace("X", "Y"), "Y", "a")
+            _ffz_scope[(_ffz_kind, _ffz_label, "alias shadowed")] = _ffz_copies(_ffz_s, frozen=_ffz_fr,
+                                                                                plants="J = 0\n")
+_ffz_scope_want = {k: ([] if k[2] == "another origin" else ["f"]) for k in _ffz_scope}
+# The read set is scope-aware in both directions: a top-level assignment's
+# comprehension shadow, and an outer read of a helper the seam script wrote
+# differently, shadowed in an inner scope, which makes the def the script's own.
+_ffz_scope_edge = {
+    "a top-level assignment": _ffz_copies("from a import X as Y\nG = ([X for X in range(3)], Y)\n",
+                                          frozen="from a import X\nG = ([X for X in range(3)], X)\n",
+                                          plants="J = 0\n"),
+    "a helper written differently, shadowed inside": _ffz_copies(
+        "def h():\n    return 2\n\n\ndef f():\n    def g(h):\n        return h\n    return h(), g\n",
+        frozen="def h():\n    return 1\n\n\ndef f():\n    def g(h):\n        return h\n    return h(), g\n",
+        plants="J = 0\n"),
+}
+R.check(
+    f"null control (copy, the scopes): over {len(_FFZ_SHADOWS)} constructs binding the import's name in "
+    f"a nested scope and {len(_FFZ_OUTER)} nested parts read from the enclosing scope, a def reading the "
+    "import at its own level is a copy aliased to the frozen file's origin, as written and with the alias "
+    "name shadowed inside, and the script's own aliased to another; a top-level assignment's comprehension shadow is a copy, and an "
+    "outer read of a helper written differently stays the script's own when an inner scope shadows it",
+    len(_ffz_scope) == 4 * len(_FFZ_SHADOWS) + 3 * len(_FFZ_OUTER) and _ffz_scope == _ffz_scope_want
+    and _ffz_scope_edge == {"a top-level assignment": ["G"], "a helper written differently, shadowed inside": []},
+    str({k: v for k, v in _ffz_scope.items() if v != _ffz_scope_want[k]})[:700] + " " + str(_ffz_scope_edge),
+)
+
+# A class body reads a name by the order it runs. Fix review of #4030 at
+# af4d03326d: a read before the class binds the name is the module's, and the
+# alias copy passed. _FFZ_CLASS_ORDER lists the ways a class-body statement
+# reads a name it also binds. Each row names whose read it is. The module's is
+# a copy aliased and as written. The class's is a copy as written only. An
+# unknown order is compared as written, so it too is a copy as written only.
+# The unknown rows are a conditional or looped binding, a walrus, and an
+# annotation. Python 3.14 evaluates an annotation lazily, in a scope that sees
+# the whole class.
+_FFZ_CLASS_ORDER = {
+    "the `X = X` idiom": ("module", "class g:\n        X = {N}"),
+    "a read before the binding": ("module", "class g:\n        Z = {N}\n        X = 1"),
+    "an augmented assignment after": ("module", "class g:\n        X = {N}\n        X += 1"),
+    "a read before a def binds it": ("module", "class g:\n        Z = {N}\n\n        def X(self):\n            pass"),
+    "a def's default": ("module", "class g:\n        def X(self, a={N}):\n            pass"),
+    "a def's decorator": ("module", "class g:\n        @{N}\n        def X(self):\n            pass"),
+    "a nested class's base": ("module", "class g:\n        class X({N}):\n            pass"),
+    "a compound statement before the binding": ("module", "class g:\n        if J:\n            Z = {N}\n        X = 1"),
+    "a read after a del": ("module", "class g:\n        X = 1\n        del X\n        Z = {N}"),
+    "a bare annotation binds nothing": ("module", "class g:\n        X: int\n        Z = {N}"),
+    "a read after the def binds it": ("class", "class g:\n        def X(self):\n            pass\n\n        Z = {N}"),
+    "a read after an import binds it": ("class", "class g:\n        from b import X\n        Z = {N}"),
+    "a conditional binding before": ("unknown", "class g:\n        if J:\n            X = 1\n        Z = {N}"),
+    "a loop binding": ("unknown", "class g:\n        for X in range(2):\n            Z = {N}"),
+    "a walrus in the reading statement": ("unknown", "class g:\n        Z = [(X := 1), {N}]"),
+    "a method annotation": ("unknown", "class g:\n        def m(self, a: {N}):\n            pass\n\n        X = 1"),
+    "a type parameter's annotation scope": (
+        "unknown", "class g:\n        X = 1\n\n        def m[T](self, a: {N}) -> T:\n            pass"),
+}
+_ffz_order = {}
+for _ffz_label, (_ffz_is, _ffz_inner) in _FFZ_CLASS_ORDER.items():
+    for _ffz_case, _ffz_n, _ffz_mod in (("aliased", "Y", "a"), ("as written", "X", "a"),
+                                        ("another origin", "Y", "b")):
+        _ffz_s, _ffz_fr = _ffz_scoped(_ffz_inner, _ffz_n, _ffz_mod)
+        _ffz_order[(_ffz_label, _ffz_case)] = _ffz_copies(_ffz_s, frozen=_ffz_fr, plants="J = 0\n")
+_ffz_order_want = {(k, c): (["f"] if c == "as written" or (c == "aliased" and _FFZ_CLASS_ORDER[k][0] == "module")
+                            else []) for (k, c) in _ffz_order}
+# A read the order leaves unknown may be the module's. It is a global read
+# whose binding must resolve. With no outer read beside it, a class importing X
+# from another origin is the script's own. One reading its own def is a copy.
+_ffz_order_edge = {
+    k: _ffz_copies("from b import X\n\n\nclass C:\n" + body, frozen="from a import X\n\n\nclass C:\n" + body,
+                   plants="J = 0\n")
+    for k, body in (("unknown, another origin as written", "    if J:\n        X = 1\n    Z = X\n"),
+                    ("the class's, another origin as written", "    def X(self):\n        pass\n\n    Z = X\n"))
+}
+R.check(
+    f"null control (copy, a class body's order): over {len(_FFZ_CLASS_ORDER)} class-body reads of a name the "
+    "class binds, a read the module answers is a copy aliased and as written, one the class or an unknown "
+    "order answers is a copy as written only, and every one aliased to another origin is the script's own; "
+    "an unknown read of an import from another origin must resolve, and a read of the class's own def need not",
+    len(_ffz_order) == 3 * len(_FFZ_CLASS_ORDER) and _ffz_order == _ffz_order_want
+    and _ffz_order_edge == {"unknown, another origin as written": [], "the class's, another origin as written": ["C"]},
+    str({k: v for k, v in _ffz_order.items() if v != _ffz_order_want[k]})[:700] + " " + str(_ffz_order_edge),
+)
+
+# The class-body order rule against CPython itself, over a generated corpus.
+# Each class body is a prefix of up to two statements binding or deleting X,
+# then one statement reading X at a tagged position, alone or binding X too.
+# After an empty prefix a suffix binding X follows. Each body runs with the
+# module's X a sentinel, and the tagged read records whether it saw it. The
+# guard may leave a read undecided (None). Every read it decides must be the
+# one CPython made, and every store of X is the class's (False). Each form
+# also states whether the guard decides it: a read after the binding form
+# alone, and the read form before `X = 1`. A guard deciding less than the rule
+# says is refused too. Each read form runs once more under `nonlocal X`, in a
+# class inside a def binding X. There every read is decided and is the def's.
+# The census asserts its preconditions: every binding form ran, and the guard
+# decided reads both ways.
+_FFZ_BINDS = {  # form: a read right after it is decided
+    "X = 1": True, "X, W = 1, 2": True, "[X, *W] = 1, 2, 3": True, "*X, W = 1, 2, 3": True, "X: int = 1": True, "X: int": True,
+    "X += 'c'": True, "def X(self):\n    pass": True, "async def X(self):\n    pass": True,
+    "class X:\n    pass": True, "import os as X": True, "from os import sep as X": True,
+    "if J:\n    X = 1": False, "if not J:\n    X = 1": False, "for X in [1]:\n    pass": False,
+    "while J:\n    X = 1": False, "with _ffz_nc as X:\n    pass": False,
+    "try:\n    X = 1\nexcept OSError:\n    pass": False, "match 1:\n    case X:\n        pass": False,
+    "(X := 1)": False, "del X": True,
+}
+_FFZ_READS = {  # form: the read is decided before a later `X = 1`
+    "_ffz_cap({t}, X)": True, "Z = _ffz_cap({t}, X)": True, "def m(self, a=_ffz_cap({t}, X)):\n    pass": True,
+    "@_ffz_dec({t}, X)\ndef m(self):\n    pass": True, "class K(_ffz_base({t}, X)):\n    pass": True,
+    "if _ffz_cap({t}, X):\n    pass": True, "for _ in [_ffz_cap({t}, X)]:\n    pass": True,
+    "def m(self, a: _ffz_cap({t}, X)):\n    pass": False,
+    "X = _ffz_cap({t}, X)": True, "X, W = _ffz_cap({t}, X), 2": True, "X += _ffz_cap({t}, X)": True,
+    "X: int = _ffz_cap({t}, X)": True, "def X(self, a=_ffz_cap({t}, X)):\n    pass": True,
+    "@_ffz_dec({t}, X)\ndef X(self):\n    pass": True, "class X(_ffz_base({t}, X)):\n    pass": True,
+    "if _ffz_cap({t}, X):\n    X = 1": False, "for X in [_ffz_cap({t}, X)]:\n    pass": False,
+    "Z = [(X := 1), _ffz_cap({t}, X)]": False,
+}
+
+
+def _ffz_census(guard):
+    """(reads run, decided, wrong, binding forms run, verdicts): the guard's class-body reads against
+    CPython's; a store not resolved to the class, or an undecided read under `nonlocal`, is wrong too."""
+    import contextlib
+    seen, ran, n, decided, wrong, verdicts = {}, set(), 0, {True: 0, False: 0}, [], {}
+
+    def cap(t, v):
+        seen[t] = v == "module"
+        return v
+
+    env = {"_ffz_cap": cap, "_ffz_dec": lambda t, v: (cap(t, v), lambda f: f)[1],
+           "_ffz_base": lambda t, v: (cap(t, v), object)[1], "_ffz_nc": contextlib.nullcontext(1), "J": 0}
+    bodies = [(p, r, s) for p in [()] + [(b,) for b in _FFZ_BINDS] + [(b, d) for b in _FFZ_BINDS for d in _FFZ_BINDS]
+              for r in _FFZ_READS for s in ([()] + [(b,) for b in _FFZ_BINDS] if not p else [()])]
+    for prefix, read, suffix in bodies + [(("nonlocal X",), r, ()) for r in _FFZ_READS]:
+        lines = [*prefix, read.format(t=1), *suffix]
+        src = "class C:\n" + "\n".join("    " + ln for stmt in lines for ln in stmt.split("\n"))
+        enclosed = prefix == ("nonlocal X",)
+        if enclosed:
+            src = "def _h():\n    X = 'fn'\n" + "".join("    " + ln + "\n" for ln in src.split("\n")) + "\n\n_h()\n"
+        seen.clear()
+        try:
+            exec(compile(src, "<ffz-census>", "exec"), {**env, "X": "module"})
+        except Exception:  # a body CPython refuses (del of an unbound X, str += int) reads nothing
+            continue
+        ran.update(() if enclosed else prefix + suffix)
+        for node, verdict in guard._resolved(_ffz_ast.parse(src).body[0]):
+            if node.id != "X":
+                continue
+            if not isinstance(node.ctx, _ffz_ast.Load):
+                if verdict is not False:
+                    wrong.append(f"store {verdict}: {src}")
+                continue
+            n += 1
+            verdicts[(prefix, read, suffix)] = verdict
+            if verdict is None and enclosed:
+                wrong.append(f"undecided under nonlocal: {src}")
+            if verdict is None or 1 not in seen:
+                continue
+            decided[verdict] += 1
+            if verdict != seen[1]:
+                wrong.append(src)
+    return n, decided, wrong, ran, verdicts
+
+
+_ffz_cn, _ffz_cdec, _ffz_cwrong, _ffz_cran, _ffz_cv = _ffz_census(_ffz)
+_ffz_after = "Z = _ffz_cap({t}, X)"
+_ffz_cprec = {
+    **{b: _ffz_cv.get((("X = 1", b) if b == "del X" else (b,), _ffz_after, ())) is not None for b in _FFZ_BINDS},
+    **{r: _ffz_cv.get(((), r, ("X = 1",))) is not None for r in _FFZ_READS},
+}
+_ffz_cprec_want = {**_FFZ_BINDS, **_FFZ_READS}
+R.check(
+    f"census (a class body's order against CPython): {_ffz_cn} class-body reads of X over generated bodies "
+    f"({len(_FFZ_BINDS)} binding forms, {len(_FFZ_READS)} read positions), every read the guard decides is "
+    "the one CPython made, each form is decided as the order rule states, and the guard decides reads both ways",
+    not _ffz_cwrong and _ffz_cdec[True] > 0 and _ffz_cdec[False] > 0 and _ffz_cran == set(_FFZ_BINDS)
+    and _ffz_cprec == _ffz_cprec_want,
+    f"decided {_ffz_cdec}, unrun binds {sorted(set(_FFZ_BINDS) - _ffz_cran)}, precision "
+    f"{ {k: v for k, v in _ffz_cprec.items() if v != _ffz_cprec_want[k]} }, wrong {len(_ffz_cwrong)}: "
+    + " | ".join(_ffz_cwrong[:3]),
+)
+
 # `tree_refusals` is what reads tests/plants.py: a scratch tree whose seam script
 # copies a binding only that file holds is refused with it, and held without it.
 import tempfile as _ffz_tempfile  # noqa: E402
diff --git a/tests/features.py b/tests/features.py
index 2053fcfb7d..622120e768 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -141,7 +141,11 @@ from plants import (  # noqa: E402 -- R11-ARBITER-PLANT: the shared fixture plan
     _PA_T0,
     _PA_TUYA,
     _PaCoord,
+    _R11AR_BASE,
+    _R11AR_FOUR,
+    _R11AR_IDS,
     _R11AR_T0,
+    _R11AR_TUYA,
     _R9F13_NOW,
     _SA_T0,
     _T2_DATA,
@@ -150,14 +154,17 @@ from plants import (  # noqa: E402 -- R11-ARBITER-PLANT: the shared fixture plan
     _cp_coord,
     _cp_sysid_cycle,
     _ct_params,
+    _dhw_ctx,
     _ds_pkg,
     _ds_plan,
     _fb_draw_kw,
     _fb_sim,
+    _hsr_opt,
     _mr_now,
     _mr_pass,
     _mr_plain,
     _pa_dhw,
+    _pa_enter_off,
     _pa_heat,
     _pa_own,
     _pa_result,
@@ -165,7 +172,19 @@ from plants import (  # noqa: E402 -- R11-ARBITER-PLANT: the shared fixture plan
     _pa_settled,
     _pa_space,
     _pa_turn_off,
+    _pa_unload,
+    _r11ar_config,
+    _r11ar_coord,
+    _r11ar_cycle,
+    _r11ar_drive,
+    _r11ar_hass,
+    _r11ar_key,
+    _r11ar_n,
+    _r11ar_ok,
     _r11ar_plan,
+    _r11ar_settle,
+    _r11ar_states,
+    _r11ar_try,
     _r9f13_inline,
     _r9f13_make,
     _sh_inputs,
@@ -250,19 +269,6 @@ def _dhw_horizon(*, prices, outdoor, n, dt, step_hours=None, state=None,
 from dataclasses import replace as _dhw_store_with  # noqa: E402
 
 
-def _dhw_ctx(*, prices, outdoor, n, dt, c_dhw, p_dhw_max, params,
-             min_run_power=0.1, max_lead_steps=24, humidity=None,
-             import_prices=None, tank_exo_kw=None):
-    """The DHW planners' shared record for direct calls (#1776). The floor
-    repair ranks at ``import_prices``, defaulting to the same series. The
-    store is ``params``' own (its UA and limits) at capacity ``c_dhw``."""
-    return _DhwPlanContext(
-        prices=prices, import_prices=prices if import_prices is None
-        else import_prices,
-        outdoor_temps=outdoor, humidity=humidity,
-        n_steps=n, dt=dt, store=_dhw_store_with(params.dhw_store, capacity_kwh_per_c=c_dhw),
-        p_dhw_max=p_dhw_max, min_run_power=min_run_power,
-        max_lead_steps=max_lead_steps, tank_exo_kw=tank_exo_kw)
 
 
 def _solve_record_now(coord):
@@ -65820,21 +65826,8 @@ from heatpump_optimizer.const import MODE_AUTO as _PA_AUTO, MODE_OFF as _PA_OFF
 from heatpump_optimizer import off_restore as _pa_orr  # noqa: E402
 
 
-def _pa_unload(coord):
-    """The unload as ``async_unload_entry`` runs it: the restore, which writes the baseline
-    row back (ADR-004), the arbiter's release (``async_shutdown``), which writes nothing,
-    then the restore once more behind the released latch."""
-    coord.entry.runtime_data = coord
-    _pa_aio.run(_pa_orr.async_restore(coord.hass, coord.entry, coord._config, "unload"))
-    _pa_aio.run(_pa.release(coord))
-    _pa_aio.run(_pa_orr.async_restore(coord.hass, coord.entry, coord._config, "unload"))
 
 
-def _pa_enter_off(coord):
-    """The coordinator's own path into Off: the hook's restore, then the mode."""
-    coord.entry.runtime_data = coord
-    _pa_aio.run(_pa_orr.async_mode_change(coord.hass, coord.entry, coord._config, coord._mode, _PA_OFF))
-    coord._mode = _PA_OFF
 
 
 # #2351: the misdeclared-indoor bound is strict. An indoor entity whose minimum
@@ -66790,160 +66783,26 @@ from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _R11a
 from heatpump_optimizer.inputs import InputReader as _r11ar_Reader  # noqa: E402
 from heatpump_optimizer.optimizer import OptimizationResult as _r11ar_Result  # noqa: E402
 
-_R11AR_IDS = _r11ar_it.count()
-_R11AR_TUYA = ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW"]
 #: The Modbus select: no single heating duty, so a space-only step gates the tank set-point.
 _R11AR_MODBUS = ["Off", "Cool + DHW", "Heat + DHW"]
-#: What each entity reads before the optimizer's first write.
-_R11AR_BASE = {
-    "select.pump_mode": "Heating + DHW", "number.dhw_set": "50", "number.water_set": "45",
-    "switch.hp": "on", "number.freq": "70", "number.valve": "22", "switch.vvc": "on",
-    "number.offset": "0", "switch.dis": "off",
-    "mqtt:ecl110/displace/set": "0", "mqtt:ecl110/command": "0",
-}
-#: The four entities the cycle's own seams write (supply, frequency, valve, hot-water circulation pump).
-_R11AR_FOUR = ("switch.hp", "number.freq", "number.valve", "switch.vvc")
 
 
-def _r11ar_config(duty="control", windows="08:00-09:00", frost=False):
-    return {
-        **_r11ar_golden.coordinator_scenarios()["coord_all_features"],
-        "dhw_setpoint": 50.0, "pump_duty_mode": duty,
-        "heat_pump_mode_entity": "select.pump_mode", "dhw_setpoint_entity": "number.dhw_set",
-        "space_setpoint_entity": "number.water_set", "space_setpoint_unit": "flow",
-        "heat_pump_switch_entity": "switch.hp",
-        "compressor_freq_entity": "number.freq", "freq_control_mode": "control",
-        "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve",
-        "vvc_pump_entity": "switch.vvc", "heat_curve_displace_entity": "number.offset",
-        "ecl110_displace_set_topic": "ecl110/displace/set", "ecl110_command_topic": "ecl110/command",
-        "dhw_disinfection_switch_entity": "switch.dis", "dhw_disinfection_mode": "control",
-        "dhw_windows": windows,  # the null arm's window covers the clock: the circulation pump stays on
-        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
-        # The harness reads no outdoor sensor, so the frost hold (on by default) would hold every idle
-        # step's supply on; these checks are about what an Off or an unload hands back, not the hold.
-        "frost_hold": frost,
-    }
 
 
-def _r11ar_states(base=_R11AR_BASE, options=_R11AR_TUYA):
-    return {
-        "select.pump_mode": FakeState(base["select.pump_mode"], attributes={"options": list(options)}),
-        "number.dhw_set": FakeState(base["number.dhw_set"], attributes={"min": 40, "max": 63}),
-        "number.water_set": FakeState(base["number.water_set"], attributes={"min": 25, "max": 63}),
-        "switch.hp": FakeState(base["switch.hp"]),
-        "number.freq": FakeState(base["number.freq"], attributes={"min": 20, "max": 90}),
-        "number.valve": FakeState(base["number.valve"], attributes={"min": 15, "max": 30}),
-        "switch.vvc": FakeState(base["switch.vvc"]),
-        "number.offset": FakeState(base["number.offset"], unit="K", attributes={"min": -10, "max": 10, "step": 1}),
-        "switch.dis": FakeState(base["switch.dis"]),
-        "mqtt:ecl110/displace/set": FakeState(base["mqtt:ecl110/displace/set"]),
-        "mqtt:ecl110/command": FakeState(base["mqtt:ecl110/command"]),
-        "sensor.indoor": FakeState("21.0", unit="°C"),
-        "sensor.outdoor": FakeState("-5.0", unit="°C"),
-    }
-
 
-def _r11ar_key(data):
-    """The written thing a call names: its entity, or ``mqtt:<topic>`` for a publish."""
-    data = data or {}
-    return data.get("entity_id") or (f"mqtt:{data['topic']}" if "topic" in data else None)
 
 
-def _r11ar_hass(base=_R11AR_BASE, options=_R11AR_TUYA):
-    """A FakeHass whose disinfection switch follows a write at once (the module reads every write back)."""
-    hass = FakeHass(_r11ar_states(base, options))
-    real = hass.services.async_call
-
-    async def device(domain, service, data=None, **kw):
-        out = await real(domain, service, data, **kw)
-        if (data or {}).get("entity_id") == "switch.dis" and service in ("turn_on", "turn_off"):
-            hass.states.get("switch.dis").state = "on" if service == "turn_on" else "off"
-        return out
-    hass.services.async_call = device
-    return hass
 
 
-def _r11ar_settle(hass):
-    """Apply every recorded call to the state machine, as the device would; return them."""
-    calls = list(hass.services.calls)
-    for _domain, service, data in calls:
-        data = data or {}
-        ent = _r11ar_key(data)
-        if service == "publish" and ent is not None:
-            payload = str(data["payload"])
-            if payload.startswith("{"):
-                payload = str(_r11ar_json.loads(payload)["command"]["displace"])
-            hass.states.get(ent).state = payload
-            continue
-        st = hass.states.get(ent) if isinstance(ent, str) else None
-        if st is None:
-            continue
-        if service == "select_option":
-            st.state = str(data["option"])
-        elif service in ("set_value", "set_temperature"):
-            v = data.get("value", data.get("temperature"))
-            st.state = str(int(v) if float(v).is_integer() else v)
-        elif service in ("turn_on", "turn_off"):
-            st.state = "on" if service == "turn_on" else "off"
-    hass.services.calls.clear()
-    return calls
 
 
-def _r11ar_n(calls, entity):
-    """The writes ``entity`` received among ``calls``."""
-    return sum(1 for _d, _s, data in calls if _r11ar_key(data) == entity)
 
 
-async def _r11ar_cycle(c, minute, post=False):
-    """The cycle's write half at T0+minute: the arbiter and supply (and the MQTT and heat-curve arms the
-    action publishes), frequency, valve, circulation pump; ``post`` adds the disinfection follower."""
-    _r11ar_dt.freeze(_R11AR_T0 + timedelta(minutes=minute))
-    c._last_optimization = _R11AR_T0 + timedelta(minutes=minute)  # a fresh plan
-    await c._apply_action()
-    await c.async_publish_current_action(reason="scheduled_update")  # the step tail's publish (it left _apply_action)
-    await c._command_frequency()
-    await c._command_valve_target()
-    await c._async_drive_pumps()
-    if post:
-        c._legionella.disinfect.observe(_r11ar_Reader(c.hass, dict(c.entry.data)))
-        await c._legionella.async_track_cycle(None)
 
 
-def _r11ar_coord(hass, entry):
-    c = _R11arCoord(hass, entry)
-    entry.runtime_data = c
-    c._freq_map.recommend = lambda *_a, **_k: 45.0  # input: a frequency map with evidence
-    c._freq_last_write = None  # input: no write inside the rate limit (construction stamps the wall clock)
-    return c
 
 
-async def _r11ar_drive(c, null=False, duties="dd--dd--", disinfect=False, idle=True):
-    """Write phase: a hot-water-only step, then an idle step, of the harness's plan.
 
-    Null arm: the plan starts two hours ahead, so the arbiter serves its baseline row. The action keeps the
-    supply on and the valve at its reading, the frequency map answers the reading, and the circulation pump's
-    window covers the clock. Every write equals the baseline, so nothing can be owed back."""
-    c._mode = _R11AR_AUTO
-    c._optimization_result = _r11ar_plan(duties, start=_R11AR_T0 + timedelta(hours=2) if null else _R11AR_T0)
-    c._current_action = {"heat_pump_on": True, "displace_value": 0.0 if null else 2.0,
-                         "valve_target": 22.0 if null else 20.0}
-    if null:
-        c._freq_map.recommend = lambda *_a, **_k: 70.0
-    written = set()
-    await _r11ar_cycle(c, 1)
-    if disinfect and not null:
-        # A planned disinfection run starts the pump's program (the integration holds the switch on); the
-        # arbiter's next pass raises the tank to the cycle temperature (pump_arbiter._dhw_target).
-        await c._legionella.disinfect.turn_on(dhw_blocked=False)
-    written |= {_r11ar_key(d) for _do, _s, d in _r11ar_settle(c.hass)}
-    if not idle:
-        return written - {None}
-    if not null:
-        c._current_action = {"heat_pump_on": False, "displace_value": 3.0, "valve_target": 18.0}
-    await _r11ar_cycle(c, 31)
-    written |= {_r11ar_key(d) for _do, _s, d in _r11ar_settle(c.hass)}
-    written.discard(None)
-    return written
 
 
 def _r11ar_window(start_h, end_h):
@@ -66973,16 +66832,8 @@ def _r11ar_read(hass, entities):
     return {e: hass.states.get(e).state for e in entities}
 
 
-def _r11ar_try(fn, *args):
-    """``fn(*args)``, or the exception it raised: a check on a missing symbol fails by name, not by crash."""
-    try:
-        return fn(*args)
-    except Exception as err:  # noqa: BLE001
-        return err
 
 
-def _r11ar_ok(res, pred):
-    return not isinstance(res, BaseException) and bool(pred(res))
 
 
 # ---- B1/B2 (D16-s3-02): the four entities the cycle's seams write ----
@@ -100452,14 +100303,6 @@ _HSR_STEPS = np.arange(96)
 _HSR_PRICES = 1.3 + 0.9 * np.sin(2 * np.pi * (_HSR_STEPS - 30) / 96.0)
 
 
-def _hsr_opt(cost, clamp, p_min, loss=0.4):
-    params = _HsrTP()
-    params.mixing_valve_mode = "none"
-    params.buffer_tank_volume = 750.0
-    params.min_electrical_power, params.max_electrical_power = p_min, 5.5
-    params.dhw_enabled, params.house_heat_loss_scale = False, loss
-    return _hsr_om.HeatPumpOptimizer(
-        _HsrTM(params), _hsr_om.OptimizationConfig(clamp_planned_levels=clamp, cycling_cost=cost))
 
 
 def _hsr_solve(cost, clamp, p_min, *, running=False, loss=0.4, out_mean=8.0, room=20.5, raises=False):
diff --git a/tests/features_frozen_budgets.json b/tests/features_frozen_budgets.json
index 801aca2855..5a961bfad4 100644
--- a/tests/features_frozen_budgets.json
+++ b/tests/features_frozen_budgets.json
@@ -1,5 +1,5 @@
 {
- "lines": 106609,
+ "lines": 106452,
  "seam_pins": {},
  "spans": [
   "Input staleness watchdog (item 12)",
diff --git a/tests/features_plan.py b/tests/features_plan.py
index d92821e24f..5a0fda79ea 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -1153,29 +1153,11 @@ from types import SimpleNamespace  # noqa: E402
 import numpy as np  # noqa: E402
 from profiles import solve_inputs  # noqa: E402
 
-from heatpump_optimizer.dhw_planner import DhwPlanner, _DhwPlanContext  # noqa: E402
+from heatpump_optimizer.dhw_planner import DhwPlanner  # noqa: E402
 from heatpump_optimizer.optimizer import HeatPumpOptimizer as _StoreOpt, OptimizationConfig as _StoreCfg  # noqa: E402
 from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402
 
-# Seam-local copies of the two helpers this span reads from tests/features.py,
-# whose text a seam script may not import: _dhw_ctx and _hsr_opt, each as
-# written there. _ct_params and _CT_PRICES
-# come from tests/plants.py.
-
-
-def _dhw_ctx(*, prices, outdoor, n, dt, c_dhw, p_dhw_max, params,
-             min_run_power=0.1, max_lead_steps=24, humidity=None,
-             import_prices=None, tank_exo_kw=None):
-    """The DHW planners' shared record for direct calls (#1776). The floor
-    repair ranks at ``import_prices``, defaulting to the same series. The
-    store is ``params``' own (its UA and limits) at capacity ``c_dhw``."""
-    return _DhwPlanContext(
-        prices=prices, import_prices=prices if import_prices is None
-        else import_prices,
-        outdoor_temps=outdoor, humidity=humidity,
-        n_steps=n, dt=dt, store=_hdr_with(params.dhw_store, capacity_kwh_per_c=c_dhw),
-        p_dhw_max=p_dhw_max, min_run_power=min_run_power,
-        max_lead_steps=max_lead_steps, tank_exo_kw=tank_exo_kw)
+from plants import _dhw_ctx, _hsr_opt  # noqa: E402
 
 
 # The issue's MFS 600 S (_ct_params) and the flux exchange's prices,
@@ -1187,16 +1169,6 @@ _CT_PRICES[:20] = 0.8
 _CT_PRICES[64:80] = 4.0
 
 
-def _hsr_opt(cost, clamp, p_min, loss=0.4):
-    params = ThermalParameters()
-    params.mixing_valve_mode = "none"
-    params.buffer_tank_volume = 750.0
-    params.min_electrical_power, params.max_electrical_power = p_min, 5.5
-    params.dhw_enabled, params.house_heat_loss_scale = False, loss
-    return _hdr_om.HeatPumpOptimizer(
-        ThermalModel(params), _hdr_om.OptimizationConfig(clamp_planned_levels=clamp, cycling_cost=cost))
-
-
 _HDR_N = 32
 
 
diff --git a/tests/golden/card_claimed_drift.txt b/tests/golden/card_claimed_drift.txt
index 9ad3277e62..a587677168 100644
--- a/tests/golden/card_claimed_drift.txt
+++ b/tests/golden/card_claimed_drift.txt
@@ -19,9 +19,9 @@
 #
 # The state names are the ones `node tests/card_drift.mjs --list` prints.
 #
-# claims-for: 10.1.17
+# claims-for: 10.1.18
 #
-# v10.1.17: admin-only actions, minimum Home Assistant 2025.6, cooling auto-return and a hot-water charge fix. The stamp empties the list; the
+# v10.1.18: status pill reads the live action; sysid hold per cycle; legal notice. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
 
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index c91110cff4..ad196014fb 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -62,9 +62,9 @@
 # about one release's diff, it does not expire with the stamp and is not part
 # of the inherited-claims comparison.
 #
-# claims-for: 10.1.17
+# claims-for: 10.1.18
 #
-# v10.1.17: admin-only actions, minimum Home Assistant 2025.6, cooling auto-return and a hot-water charge fix. The stamp empties the list; the
+# v10.1.18: status pill reads the live action; sysid hold per cycle; legal notice. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
 coord_all_features  # split_method text, R11-SEAM-combi-split
diff --git a/tests/plants.py b/tests/plants.py
index 364a2854cf..7a6bebf2d8 100644
--- a/tests/plants.py
+++ b/tests/plants.py
@@ -1,6 +1,6 @@
 """Shared fixture plants of tests/features.py and the seam scripts (R11-ARBITER-PLANT).
 
-Every statement below moved here byte-identical from tests/features.py, in its order there.
+Every statement below moved here byte-identical from tests/features.py; each extraction appends its statements in their order there.
 Nothing here runs a check, reads `R`, or patches a production module at import.
 """
 from __future__ import annotations
@@ -44,6 +44,22 @@ import asyncio as _fb_aio  # noqa: E402
 import random as _fb_random  # noqa: E402
 from heatpump_optimizer import pump_arbiter as _fb_pa  # noqa: E402
 from heatpump_optimizer import draw_range as _mr_dr  # noqa: E402
+from heatpump_optimizer.dhw_planner import DhwPlanner, _DhwPlanContext
+from dataclasses import replace as _dhw_store_with  # noqa: E402
+from heatpump_optimizer import off_restore as _pa_orr  # noqa: E402
+import itertools as _r11ar_it  # noqa: E402
+import json as _r11ar_json  # noqa: E402
+import golden as _r11ar_golden  # noqa: E402
+from heatpump_optimizer.const import MODE_AUTO as _R11AR_AUTO, MODE_OFF as _R11AR_OFF  # noqa: E402
+from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _R11arCoord  # noqa: E402
+from heatpump_optimizer.inputs import InputReader as _r11ar_Reader  # noqa: E402
+import heatpump_optimizer.optimizer as _hsr_om  # noqa: E402
+from heatpump_optimizer.thermal_model import (  # noqa: E402
+    MIN_RUNNING_DRAW_KW as _HSR_RUNS_AT,
+    ThermalModel as _HsrTM,
+    ThermalParameters as _HsrTP,
+    ThermalState as _HsrTS,
+)
 
 
 _R9F13_NOW = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
@@ -614,3 +630,217 @@ class _MrParams:
 
 
 _mr_now = _MR_T0 + timedelta(hours=1)
+
+
+def _dhw_ctx(*, prices, outdoor, n, dt, c_dhw, p_dhw_max, params,
+             min_run_power=0.1, max_lead_steps=24, humidity=None,
+             import_prices=None, tank_exo_kw=None):
+    """The DHW planners' shared record for direct calls (#1776). The floor
+    repair ranks at ``import_prices``, defaulting to the same series. The
+    store is ``params``' own (its UA and limits) at capacity ``c_dhw``."""
+    return _DhwPlanContext(
+        prices=prices, import_prices=prices if import_prices is None
+        else import_prices,
+        outdoor_temps=outdoor, humidity=humidity,
+        n_steps=n, dt=dt, store=_dhw_store_with(params.dhw_store, capacity_kwh_per_c=c_dhw),
+        p_dhw_max=p_dhw_max, min_run_power=min_run_power,
+        max_lead_steps=max_lead_steps, tank_exo_kw=tank_exo_kw)
+
+
+def _pa_unload(coord):
+    """The unload as ``async_unload_entry`` runs it: the restore, which writes the baseline
+    row back (ADR-004), the arbiter's release (``async_shutdown``), which writes nothing,
+    then the restore once more behind the released latch."""
+    coord.entry.runtime_data = coord
+    _pa_aio.run(_pa_orr.async_restore(coord.hass, coord.entry, coord._config, "unload"))
+    _pa_aio.run(_pa.release(coord))
+    _pa_aio.run(_pa_orr.async_restore(coord.hass, coord.entry, coord._config, "unload"))
+
+
+def _pa_enter_off(coord):
+    """The coordinator's own path into Off: the hook's restore, then the mode."""
+    coord.entry.runtime_data = coord
+    _pa_aio.run(_pa_orr.async_mode_change(coord.hass, coord.entry, coord._config, coord._mode, _PA_OFF))
+    coord._mode = _PA_OFF
+
+
+_R11AR_IDS = _r11ar_it.count()
+
+
+_R11AR_TUYA = ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW"]
+
+
+#: What each entity reads before the optimizer's first write.
+_R11AR_BASE = {
+    "select.pump_mode": "Heating + DHW", "number.dhw_set": "50", "number.water_set": "45",
+    "switch.hp": "on", "number.freq": "70", "number.valve": "22", "switch.vvc": "on",
+    "number.offset": "0", "switch.dis": "off",
+    "mqtt:ecl110/displace/set": "0", "mqtt:ecl110/command": "0",
+}
+
+
+#: The four entities the cycle's own seams write (supply, frequency, valve, hot-water circulation pump).
+_R11AR_FOUR = ("switch.hp", "number.freq", "number.valve", "switch.vvc")
+
+
+def _r11ar_config(duty="control", windows="08:00-09:00", frost=False):
+    return {
+        **_r11ar_golden.coordinator_scenarios()["coord_all_features"],
+        "dhw_setpoint": 50.0, "pump_duty_mode": duty,
+        "heat_pump_mode_entity": "select.pump_mode", "dhw_setpoint_entity": "number.dhw_set",
+        "space_setpoint_entity": "number.water_set", "space_setpoint_unit": "flow",
+        "heat_pump_switch_entity": "switch.hp",
+        "compressor_freq_entity": "number.freq", "freq_control_mode": "control",
+        "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve",
+        "vvc_pump_entity": "switch.vvc", "heat_curve_displace_entity": "number.offset",
+        "ecl110_displace_set_topic": "ecl110/displace/set", "ecl110_command_topic": "ecl110/command",
+        "dhw_disinfection_switch_entity": "switch.dis", "dhw_disinfection_mode": "control",
+        "dhw_windows": windows,  # the null arm's window covers the clock: the circulation pump stays on
+        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
+        # The harness reads no outdoor sensor, so the frost hold (on by default) would hold every idle
+        # step's supply on; these checks are about what an Off or an unload hands back, not the hold.
+        "frost_hold": frost,
+    }
+
+
+def _r11ar_states(base=_R11AR_BASE, options=_R11AR_TUYA):
+    return {
+        "select.pump_mode": FakeState(base["select.pump_mode"], attributes={"options": list(options)}),
+        "number.dhw_set": FakeState(base["number.dhw_set"], attributes={"min": 40, "max": 63}),
+        "number.water_set": FakeState(base["number.water_set"], attributes={"min": 25, "max": 63}),
+        "switch.hp": FakeState(base["switch.hp"]),
+        "number.freq": FakeState(base["number.freq"], attributes={"min": 20, "max": 90}),
+        "number.valve": FakeState(base["number.valve"], attributes={"min": 15, "max": 30}),
+        "switch.vvc": FakeState(base["switch.vvc"]),
+        "number.offset": FakeState(base["number.offset"], unit="K", attributes={"min": -10, "max": 10, "step": 1}),
+        "switch.dis": FakeState(base["switch.dis"]),
+        "mqtt:ecl110/displace/set": FakeState(base["mqtt:ecl110/displace/set"]),
+        "mqtt:ecl110/command": FakeState(base["mqtt:ecl110/command"]),
+        "sensor.indoor": FakeState("21.0", unit="°C"),
+        "sensor.outdoor": FakeState("-5.0", unit="°C"),
+    }
+
+
+def _r11ar_key(data):
+    """The written thing a call names: its entity, or ``mqtt:<topic>`` for a publish."""
+    data = data or {}
+    return data.get("entity_id") or (f"mqtt:{data['topic']}" if "topic" in data else None)
+
+
+def _r11ar_hass(base=_R11AR_BASE, options=_R11AR_TUYA):
+    """A FakeHass whose disinfection switch follows a write at once (the module reads every write back)."""
+    hass = FakeHass(_r11ar_states(base, options))
+    real = hass.services.async_call
+
+    async def device(domain, service, data=None, **kw):
+        out = await real(domain, service, data, **kw)
+        if (data or {}).get("entity_id") == "switch.dis" and service in ("turn_on", "turn_off"):
+            hass.states.get("switch.dis").state = "on" if service == "turn_on" else "off"
+        return out
+    hass.services.async_call = device
+    return hass
+
+
+def _r11ar_settle(hass):
+    """Apply every recorded call to the state machine, as the device would; return them."""
+    calls = list(hass.services.calls)
+    for _domain, service, data in calls:
+        data = data or {}
+        ent = _r11ar_key(data)
+        if service == "publish" and ent is not None:
+            payload = str(data["payload"])
+            if payload.startswith("{"):
+                payload = str(_r11ar_json.loads(payload)["command"]["displace"])
+            hass.states.get(ent).state = payload
+            continue
+        st = hass.states.get(ent) if isinstance(ent, str) else None
+        if st is None:
+            continue
+        if service == "select_option":
+            st.state = str(data["option"])
+        elif service in ("set_value", "set_temperature"):
+            v = data.get("value", data.get("temperature"))
+            st.state = str(int(v) if float(v).is_integer() else v)
+        elif service in ("turn_on", "turn_off"):
+            st.state = "on" if service == "turn_on" else "off"
+    hass.services.calls.clear()
+    return calls
+
+
+def _r11ar_n(calls, entity):
+    """The writes ``entity`` received among ``calls``."""
+    return sum(1 for _d, _s, data in calls if _r11ar_key(data) == entity)
+
+
+async def _r11ar_cycle(c, minute, post=False):
+    """The cycle's write half at T0+minute: the arbiter and supply (and the MQTT and heat-curve arms the
+    action publishes), frequency, valve, circulation pump; ``post`` adds the disinfection follower."""
+    _r11ar_dt.freeze(_R11AR_T0 + timedelta(minutes=minute))
+    c._last_optimization = _R11AR_T0 + timedelta(minutes=minute)  # a fresh plan
+    await c._apply_action()
+    await c.async_publish_current_action(reason="scheduled_update")  # the step tail's publish (it left _apply_action)
+    await c._command_frequency()
+    await c._command_valve_target()
+    await c._async_drive_pumps()
+    if post:
+        c._legionella.disinfect.observe(_r11ar_Reader(c.hass, dict(c.entry.data)))
+        await c._legionella.async_track_cycle(None)
+
+
+def _r11ar_coord(hass, entry):
+    c = _R11arCoord(hass, entry)
+    entry.runtime_data = c
+    c._freq_map.recommend = lambda *_a, **_k: 45.0  # input: a frequency map with evidence
+    c._freq_last_write = None  # input: no write inside the rate limit (construction stamps the wall clock)
+    return c
+
+
+async def _r11ar_drive(c, null=False, duties="dd--dd--", disinfect=False, idle=True):
+    """Write phase: a hot-water-only step, then an idle step, of the harness's plan.
+
+    Null arm: the plan starts two hours ahead, so the arbiter serves its baseline row. The action keeps the
+    supply on and the valve at its reading, the frequency map answers the reading, and the circulation pump's
+    window covers the clock. Every write equals the baseline, so nothing can be owed back."""
+    c._mode = _R11AR_AUTO
+    c._optimization_result = _r11ar_plan(duties, start=_R11AR_T0 + timedelta(hours=2) if null else _R11AR_T0)
+    c._current_action = {"heat_pump_on": True, "displace_value": 0.0 if null else 2.0,
+                         "valve_target": 22.0 if null else 20.0}
+    if null:
+        c._freq_map.recommend = lambda *_a, **_k: 70.0
+    written = set()
+    await _r11ar_cycle(c, 1)
+    if disinfect and not null:
+        # A planned disinfection run starts the pump's program (the integration holds the switch on); the
+        # arbiter's next pass raises the tank to the cycle temperature (pump_arbiter._dhw_target).
+        await c._legionella.disinfect.turn_on(dhw_blocked=False)
+    written |= {_r11ar_key(d) for _do, _s, d in _r11ar_settle(c.hass)}
+    if not idle:
+        return written - {None}
+    if not null:
+        c._current_action = {"heat_pump_on": False, "displace_value": 3.0, "valve_target": 18.0}
+    await _r11ar_cycle(c, 31)
+    written |= {_r11ar_key(d) for _do, _s, d in _r11ar_settle(c.hass)}
+    written.discard(None)
+    return written
+
+
+def _r11ar_try(fn, *args):
+    """``fn(*args)``, or the exception it raised: a check on a missing symbol fails by name, not by crash."""
+    try:
+        return fn(*args)
+    except Exception as err:  # noqa: BLE001
+        return err
+
+
+def _r11ar_ok(res, pred):
+    return not isinstance(res, BaseException) and bool(pred(res))
+
+
+def _hsr_opt(cost, clamp, p_min, loss=0.4):
+    params = _HsrTP()
+    params.mixing_valve_mode = "none"
+    params.buffer_tank_volume = 750.0
+    params.min_electrical_power, params.max_electrical_power = p_min, 5.5
+    params.dhw_enabled, params.house_heat_loss_scale = False, loss
+    return _hsr_om.HeatPumpOptimizer(
+        _HsrTM(params), _hsr_om.OptimizationConfig(clamp_planned_levels=clamp, cycling_cost=cost))

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
