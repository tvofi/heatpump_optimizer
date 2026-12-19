STATUS: READY

# Pre-work for #4459 (D17-k3-9): notify_on_manual_plan sends one notification per solve while slots release

- Base: `346ae68de9e2cdf7ddaffe199717bb5b7afb1b34` (origin/main when the branch was cut, 2026-12-19).
- Code head measured: `1632f99b90b4c80cc4af9b61fd657bd7e49f10f2` (this file's commit sits on top; it changes no code).
- Commits: `cfaa801d31` failing test; `1632f99b90` fix.

## Fix

`blueprints/automation/notify_on_manual_plan.yaml` and the `docs/automations.md`
example gain a second condition: the trigger notifies only when there was no
previous state or the previous `manual_override.expires_at` differs from the new
one. The attribute still changes at every solve that folds a different
`released_space` onto the override (`coordinator._record_manual_release`); those
changes no longer pass the condition. The blueprint description and the docs
sentence state the once-per-override semantics.

Alternatives and why each lost:
- The finder's perturbation (require the previous attribute to be null): a
  replacing `apply_manual_plan` call with a new expiry would never notify, and
  the message names the expiry, so the user would keep the old time. Keying on
  `expires_at` notifies on appearance and on replacement.
- Publishing released slots as absolute timestamps (the issue's second option):
  the released set still changes between solves (harness: 76, 72, ... 66 released
  steps over 8 solves), so the attribute would still change and the blueprint
  would still fire. It also moves a production attribute and the goldens. Not a
  fix for this defect.
- A separate `expires_at`-only sensor attribute to trigger on: a new production
  surface plus golden movement for what one template condition expresses.

Residual edge: two overrides with an identical `expires_at` notify once. The
message would be identical.

## Harness, before and after

`PYTHONPATH=tests/hastub python3 bp_manualspam.py [--perturb]`, from
`refs/heads/r12pre/find/D17-k3:harnesses/bp_manualspam.py`, sha1
`a197937a49198f933a6936c710014c9c07ff0346`, run from the repo root with jinja2 on
`PYTHONPATH` (the harness pip-installs it otherwise).

| tree | arm | notifications_cold | notifications_mild (null control) | solves |
|---|---|---|---|---|
| base 346ae68de9 | baseline | 8 | 1 | 8 |
| head 1632f99b90 | baseline | 1 | 1 | 8 |
| head 1632f99b90 | --perturb | 1 | 1 | 8 |

Cold arm released_space count per solve at both ends: `[76, 72, 72, 72, 72, 70, 68, 66]`;
mild arm `[0, 0, 0, 0, 0, 0, 0, 0]`. The head's --perturb arm reads 1, as the
baseline arm does: the fix subsumes the perturbation.

## Test

`tests/manual_plan.py::test_notify_blueprint_once_per_override` drives the
production attribute (`HeatPumpOptimizerCoordinator._manual_plan_state`) through
the sequence: none, override A, two solves that fold different releases
(`_record_manual_release`), override B with another expiry, none. It checks:
1. the docs example's conditions equal the blueprint's (source equality, runs without jinja2);
2. precondition: every transition changes the attribute, and between the two solves only `released_space` changes;
3. rendered with jinja2: notifications at transitions `[0, 3]` only.

At base (test commit cfaa801d31, jinja2 present): `FAIL ... [notified at transitions [0, 1, 2, 3] of 5]`, `1 of 162 manual plan checks FAILED`.
At head: `ALL 162 manual plan checks PASSED` (jinja2), `ALL 161 manual plan checks PASSED` (no jinja2; arm 3 prints `NOT RENDERED`).

**CI's fast lane installs no jinja2** (`tests/requirements-ci.txt`), so arm 3
does not run there, as with `tests/wood_advisor.py`'s blueprint render. In CI
only arms 1 and 2 pin; a blueprint and docs reverted together pass CI (M2 below).

## Mutation proof

`mutant_run.py --list --diff 346ae68de9...HEAD --cmd true` draws nothing (the
production diff is YAML and Markdown), so every mutant is hand-owed. Killing
check: `PYTHONPATH=tests/hastub[:<jinja2>] python3 tests/manual_plan.py`.

| mutant | jinja2 | result |
|---|---|---|
| M1 blueprint reverted to base (LINE_REVERT of the added condition), docs kept | yes | killed: 2 of 162 FAILED (docs equality, render `[0, 1, 2, 3]`) |
| M2 blueprint and docs both reverted to base | yes | killed: 1 of 162 FAILED (render) |
| M2 | no | SURVIVED: ALL 161 PASSED (CI fast-lane gap above) |
| M3 docs only reverted | no | killed: 1 of 161 FAILED (docs equality) |
| M4 `!=` to `==` in the blueprint condition | yes | killed: 2 of 162 FAILED (render `[1, 2]`) |

PROOF: hand-owed; M1, M3, M4 killed; M2 survives only where jinja2 is absent.

## Seam enumeration (fixer.md step 8)

Rule: `grep -rn -B3 "^\s*attribute:" blueprints/; grep -n "attribute: " docs/*.md README.md`.
Seams returned:
- `notify_on_manual_plan.yaml` trigger on `manual_override`: closed in this diff.
- `docs/automations.md` example trigger on `manual_override`: closed in this diff.
- `notify_wood_cheaper_window.yaml` trigger on `cheaper_windows`: already guarded; its brief asks for a follow-up when the window changes, and `tests/wood_advisor.py` renders its conditions.

## Gate (run locally)

`tests/closure.py select --diff 346ae68de9`: `MODE: SCOPED -- 8 script(s) run, 35 scoped out.`
- doc_claims.py: ALL 476 checks PASSED
- entities.py: ALL 3238 ENTITY CHECKS PASSED
- features.py: ALL 6488 FEATURE CHECKS PASSED
- harness_headers.py: ALL 112 HARNESS HEADER CHECKS PASSED
- manual_plan.py: ALL 161 manual plan checks PASSED (162 with jinja2)
- md_tables.mjs: RESULT doc_misrendered_lines=0
- plan_view.py: OK
- card.mjs: ALL CARD CHECKS PASSED
- run_always: closure.py selftest ALL 118 PASSED; layout.py ok
- structure.py: STRUCTURE RATCHET PASSED (no budget touched)
- `tools/pr/ci_predict.py --base 346ae68de9`: no red predicted ("a data-file read is not seen")

Not run: prepr.sh, GOLDEN_MODE=drift (no production Python changed; goldens not in scope).

## What round 12's fixer must still do

1. Delete this `PREWORK.md` before opening the PR: it is an unclassified new tracked file, which `tests/entities.py` refuses and which forces `MODE: FULL`.
2. Expect an `UNDER-SCOPED` closure red: `tests/manual_plan.py` now reads `blueprints/automation/notify_on_manual_plan.yaml` and `docs/automations.md`, a data-file read `ci_predict.py` does not see. The closures autofix job repairs it (`ci-autofix.md`).
3. Re-run the harness and the test at the round's merge base, run `tools/pr/prepr.sh` (scoped), write the body with `Closes #4459`, the figures above re-taken, and the CI fast-lane render gap as an `## Unpinned sites` disposition (or add jinja2 to a lane that runs `manual_plan.py`, which is a CI requirements change outside this seam).
4. Hand off by `seat/body_push.sh` and the handoff branch per `fixer.md` step 6.
