# Review packet #4864
head: 3a5e8745c3d535aeaa3081517c588b011414fc0e
base: c2f41ca8ac4ee9382702b0d19c31ab8dfb575871

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=158320878671 success
arch-score / arch-score id=158400326399 success
budget-raise-gate / budget-raise-gate id=158400326324 success
cancel-superseded id=158392766308 success
codeql id=158400329877 skipped
codeql / Analyze (actions) id=158284673004 success
codeql / Analyze (javascript-typescript) id=158284673026 success
codeql / Analyze (python) id=158284672921 success
gate id=158422890375 cancelled
governance id=158400330021 skipped
governance / env-matrix id=158284673058 success
governance / instrument-self-tests id=158284672885 success
governance / policy-docs id=158284673025 success
governance / record id=158284674851 skipped
governance / wave-script id=158284673067 success
hassfest id=158400329255 skipped
hassfest / hassfest id=158284672821 success
kernel-points id=158400330206 skipped
pr-contract id=158409709372 skipped
pr-contract / pr-contract id=158402135913 success
prelude id=158392765917 success
sweep-self id=158440760616 cancelled
tests id=158400328468 skipped
tests / arch-instrument id=158318102203 success
tests / briefs id=158284672883 success
tests / browser id=158318102260 success
tests / ci-ratchet id=158374465767 skipped
tests / claims-autofix id=158374466977 skipped
tests / closure-scope id=158284672919 success
tests / closures id=158318102324 success
tests / closures-autofix id=158365027871 skipped
tests / coverage id=158318102238 success
tests / coverage-ratchet id=158351655565 success
tests / fast (3.14, 1/3) id=158318102249 success
tests / fast (3.14, 2/3) id=158318102382 success
tests / fast (3.14, 3/3) id=158318102285 success
tests / graders-head-copy id=158351655552 success
tests / lane-proofs id=158374463665 success
tests / mutation id=158284672813 success
tests / mutation-autofix id=158322594254 skipped
tests / mutation-pins id=158322594102 skipped
tests / nightly-ha id=158318106042 skipped
tests / nightly-status id=158284672786 success
tests / replay id=158318105437 skipped
tests / typing id=158318102187 success
validate id=158400329514 skipped
validate / validate-hacs id=158284672808 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4864's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
required-red: required context `gate` concluded failure at 3a5e8745c3d535aeaa3081517c588b011414fc0e (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4864's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
none

## carry_audit at the head
NOTE body item 69125ecd: dismissed:`weather.get_forecasts` is a read-only call on `READ_ONLY_DOMAINS`, excluded by `enumerate.py d16-writes`, and `tools/audit/product_reads.py` is outside this group's files.
CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 -I tools/audit/product_reads.py operation --ledger dev/audit/rounds/round11/product-reads/operation.tsv --repo . --jobs 2
             `tools/audit/product_reads.py` is in the tree at this head
  ok         python3 -I tools/audit/enumerate.py d16-writes --cells
             `tools/audit/enumerate.py` is in the tree at this head
  ok         node tools/policy/policy_lint.mjs --budgets
             `tools/policy/policy_lint.mjs` is in the tree at this head
  ok         node tools/policy/policy_lint.mjs
             `tools/policy/policy_lint.mjs` is in the tree at this head
  ok         node tools/policy/rules_sync.mjs --check
             `tools/policy/rules_sync.mjs` is in the tree at this head
  ok         python3 -I tools/audit/enumerate.py --briefs
             `tools/audit/enumerate.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tests/closure.py select --files dev/governance/dimensions/D16.md dev/audit/rounds/round11/product-reads/operation.tsv
             `tests/closure.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head

FIGURES: 9 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/audit/rounds/round11/product-reads/operation.tsv b/dev/audit/rounds/round11/product-reads/operation.tsv
index c83072bea2..9b1e1843a4 100644
--- a/dev/audit/rounds/round11/product-reads/operation.tsv
+++ b/dev/audit/rounds/round11/product-reads/operation.tsv
@@ -1,14 +1,14 @@
 # Seed ledger for `product_reads.py operation`: rows are `<d16-writes --cells item>\t<script>::<check>`.
 # Each cited check is cut to the per-state cells the read records at its site before the check: idle and baseline.
-write custom_components/heatpump_optimizer/pump_arbiter.py:1610 _write domain=? | idle	tests/guard_pins.py::#1913 GCHV writes
-write custom_components/heatpump_optimizer/pump_arbiter.py:1610 _write domain=? | idle	tests/guard_pins.py::#1913 GCHV daytime
-write custom_components/heatpump_optimizer/pump_arbiter.py:1610 _write domain=? | idle	tests/guard_pins.py::#1913 GCHV hold
-write custom_components/heatpump_optimizer/pump_arbiter.py:1610 _write domain=? | idle	tests/guard_pins.py::#1913 GCHV write_ints
-write custom_components/heatpump_optimizer/pump_arbiter.py:1610 _write domain=? | idle	tests/guard_pins.py::R9-SW-2 mode writes its option
-hold custom_components/heatpump_optimizer/pump_arbiter.py:630 _space_target | idle	tests/guard_pins.py::#1913 GCHV hold
-write custom_components/heatpump_optimizer/pump_arbiter.py:1610 _write domain=? | baseline	tests/guard_pins.py::#1913 GCHV writes
-write custom_components/heatpump_optimizer/pump_arbiter.py:1610 _write domain=? | baseline	tests/guard_pins.py::#1913 GCHV daytime
-write custom_components/heatpump_optimizer/pump_arbiter.py:1610 _write domain=? | baseline	tests/guard_pins.py::#1913 GCHV hold
-write custom_components/heatpump_optimizer/pump_arbiter.py:1610 _write domain=? | baseline	tests/guard_pins.py::#1913 GCHV write_ints
-write custom_components/heatpump_optimizer/pump_arbiter.py:1610 _write domain=? | baseline	tests/guard_pins.py::R9-SW-2 mode writes its option
-hold custom_components/heatpump_optimizer/pump_arbiter.py:630 _space_target | baseline	tests/guard_pins.py::#1913 GCHV hold
+write custom_components/heatpump_optimizer/pump_arbiter.py:1647 _write domain=? | idle	tests/guard_pins.py::#1913 GCHV writes
+write custom_components/heatpump_optimizer/pump_arbiter.py:1647 _write domain=? | idle	tests/guard_pins.py::#1913 GCHV daytime
+write custom_components/heatpump_optimizer/pump_arbiter.py:1647 _write domain=? | idle	tests/guard_pins.py::#1913 GCHV hold
+write custom_components/heatpump_optimizer/pump_arbiter.py:1647 _write domain=? | idle	tests/guard_pins.py::#1913 GCHV write_ints
+write custom_components/heatpump_optimizer/pump_arbiter.py:1647 _write domain=? | idle	tests/guard_pins.py::R9-SW-2 mode writes its option
+hold custom_components/heatpump_optimizer/pump_arbiter.py:553 _space_target | idle	tests/guard_pins.py::#1913 GCHV hold
+write custom_components/heatpump_optimizer/pump_arbiter.py:1647 _write domain=? | baseline	tests/guard_pins.py::#1913 GCHV writes
+write custom_components/heatpump_optimizer/pump_arbiter.py:1647 _write domain=? | baseline	tests/guard_pins.py::#1913 GCHV daytime
+write custom_components/heatpump_optimizer/pump_arbiter.py:1647 _write domain=? | baseline	tests/guard_pins.py::#1913 GCHV hold
+write custom_components/heatpump_optimizer/pump_arbiter.py:1647 _write domain=? | baseline	tests/guard_pins.py::#1913 GCHV write_ints
+write custom_components/heatpump_optimizer/pump_arbiter.py:1647 _write domain=? | baseline	tests/guard_pins.py::R9-SW-2 mode writes its option
+hold custom_components/heatpump_optimizer/pump_arbiter.py:553 _space_target | baseline	tests/guard_pins.py::#1913 GCHV hold
diff --git a/dev/governance/dimensions/D16.md b/dev/governance/dimensions/D16.md
index 23a5d3fae0..444cfce086 100644
--- a/dev/governance/dimensions/D16.md
+++ b/dev/governance/dimensions/D16.md
@@ -10,29 +10,23 @@ tag's package from it.
 
 ## What you are hunting
 
-A command sent to the pump that is not what the plan booked for the step it
-lands in: a wrong value, the wrong step, the wrong order, a hold with no
-release, a baseline not restored. Neighbours, cited and never repeated: D1
-owns whether the cycle survives, and the hold no restart released after an
-upgrade (its step 2); D8 the published reason and state (an entity reporting
-a write wrongly is its lead); D12 a write wrong on one configuration level
-only (a lead naming the level: you run the reference plant,
-`coord_all_features`); D2 the model's identities; D6 a sentence true of the
-code; D17 whether a feature's write happens at all, you its value.
+A pump command differing from the plan booked for its step: wrong value, step
+or order, unreleased hold, unrestored baseline. Neighbours (cite, never
+repeat): D1 cycle survival and unreleased post-upgrade hold (its step 2); D8
+published reason/state (wrongly reported write is its lead); D12 write wrong
+on one config level (lead naming the level; run `coord_all_features`); D2
+model identities; D6 doc-code truth; D17 whether a feature writes, D16 its
+value.
 
 ## The oracle is the plan
 
-Your harness builds the solve result, so it chooses the step: set the clock
-to entry k of `timestamps` plus an offset of yours, and read index k of the
-result's own `power_schedule`, `dhw_power_schedule`, `optimal_setpoints`,
-`room_temp_trajectory` and `duty_floor_kw` by plain indexing. The oracle half
-imports nothing from `pump_arbiter` and calls no step selection of the
-package's: one obtained from `desired`, `step_duty` or `_step_kw` grades the
-arbiter against itself and is void (`tests/README.md`). A document is a lead
-for the wording below, never the oracle. With f the floor and P the pump's
-maximum, your pump has P >= 3f, so every state books a circuit at zero or at
-no less than 2f and no threshold enters; `min-cold-tank` alone sits on the
-floor and states its booked kW as a number.
+Build the solve result to pick step k: clock at `timestamps[k]` plus an
+offset; index `power_schedule`, `dhw_power_schedule`, `optimal_setpoints`,
+`room_temp_trajectory`, `duty_floor_kw` directly. Import nothing from
+`pump_arbiter`; call no package step selector (`desired`, `step_duty`,
+`_step_kw` grade it against itself: void, `tests/README.md`). Docs are leads,
+never the oracle. With floor f and max P >= 3f, states book 0 or >= 2f (no
+threshold enters); `min-cold-tank` alone sits on f and states its kW.
 
 | state: space kW, hot-water kW at step k | what reached `services.async_call` |
 |---|---|
@@ -49,13 +43,18 @@ floor and states its booked kW as a number.
 
 ## Method
 
-1. **The universe.** `python3 tools/audit/enumerate.py d16-writes --cells`:
-   every call of, or reference to, the service call and every `log_held`
-   site, times the states above; report examined over its lines. A
-   `domain=?` line is a cell. A hold whose latch gates no actuator write (the
-   price, weather and solar fetches) is rowed "gates no write" with its
-   reason: examined, never dropped. A writer it misses is a finding against
-   the enumerator first. Write each cell's oracle before you read its site.
+1. **The universe.** `python3 -I tools/audit/enumerate.py d16-writes --cells`:
+   every `services.async_call` call/ref and `log_held` site times the states
+   above; report examined over its lines. Each `domain=?` line is a cell. A
+   hold gating no actuator write (price, weather, solar fetches) is rowed
+   "gates no write" with reason: examined, never dropped. A missed writer is
+   a finding against the enumerator first. Write each cell's oracle before
+   reading its site. Ledger rows: `<cell>\t<script>::<check>`, re-cut to that
+   command's baseline output (re-key or drop seed rows naming no item). Run
+   `python3 -I tools/audit/product_reads.py operation --ledger <ledger> --repo .`
+   before reporting: it must print `RESULT` and exit 0. Exit 2 (`REFUSE`, e.g.
+   a site absent from the printed universe or empty ledger) is a ledger to
+   fix, never a finding.
 2. **Value.** The command satisfies its state's row and lies inside the
    entity's `min`, `max` and `step`. Cells owed: `boost-partial` (pull
    request 3562), `disinfection` (3452), `min-cold-tank` (R10-SETPOINT-BOOST).
diff --git a/dev/programme/delivery/4864.md b/dev/programme/delivery/4864.md
new file mode 100644
index 0000000000..99295d4432
--- /dev/null
+++ b/dev/programme/delivery/4864.md
@@ -0,0 +1 @@
+- [#4864](https://github.com/tvofi/heatpump_optimizer/pull/4864) — **open**, R12-EVAL-D16: D16 evaluation card (R12-EVAL-D16)

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
