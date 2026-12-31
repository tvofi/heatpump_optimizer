# R12-FRICTION-CLOSEOUT: Round 12 closing re-measurement for #3313, #3369, and #4980

Closing re-measurement for the three friction keys that already have dedicated
Round 12 RCA records in `dev/audit/rca/`:

- **#3313** (`class-open`) -> follows `dev/audit/rca/R12-FRICTION-CLASS-OPEN.md`
- **#3369** (`other (untaught) (family)`) -> follows `dev/audit/rca/R12-FRICTION-UNTAUGHT.md`
- **#4980** (`dev/governance/rules/gate-scoping.md`) -> follows `dev/audit/rca/R12-FRICTION-gate-scoping.md` (#4792)

Measured from the governance cron friction ledger across
`dca835c1354b63bba7d9bed71309c0c2dea0c132..origin/main` and the trailing release
windows (`v11.0.6`, `v11.0.7`, `v11.0.9`).

## 1. #3313 (`class-open`)

- **Count**: `5` PRs / `5` entries in `dca835c1..origin/main` (down from `56/70`
  in R11 Window A); trailing windows `v11.0.6` (`1`), `v11.0.7` (`0`), `v11.0.9`
  (`1`) — three consecutive windows below threshold 3.
- **Cause & process state**: **(c)** as established in `R12-FRICTION-CLASS-OPEN.md`
  (hand-written predicate domains narrower than the stated claim).
- **Cost test**: trailing recurrence `<= 1` PR/window (`~0.67` PR/cycle) across
  unrelated syntax shapes; a generic static scanner has `0` common AST target and
  non-zero maintenance/false-positive cost, so `cost(countermeasure, recurring) >
  cost(defect) x P(recurrence)`.
- **Outcome**: recorded refusal (no additional countermeasure), proposed: close #3313 (open).

## 2. #3369 (`other (untaught) (family)`)

- **Count**: `6` PRs / `6` entries in `dca835c1..origin/main` (carried from the
  pre-fix half of the rolling window); trailing windows `v11.0.6` (`1`), `v11.0.7`
  (`0`), `v11.0.9` (`0`) — three consecutive windows below threshold 3, with two
  consecutive windows at `0`.
- **Cause & process state**: **(b)** as established in `R12-FRICTION-UNTAUGHT.md`
  (no step checked the verdict word at posting).
- **Cost test**: `R12-FRICTION-UNTAUGHT.md` landed `code-defect` + `--verdict-class`
  refusal at posting (`<0.05 s/verdict`, vs `~10 min/occurrence` triage noise
  across 37 R11 PRs).
- **Outcome**: `R12-FRICTION-UNTAUGHT.md` stated "#3369 stays open until one
  weekly window after this change reads below three." No weekly window after the
  change has been read, so #3369 stays open.

## 3. #4980 (`dev/governance/rules/gate-scoping.md`)

- **Count**: `3` PRs / `4` entries in `dca835c1..origin/main` (down from `6/11`
  in `v10.4.22..771c3df7` covered by `R12-FRICTION-gate-scoping.md`).
- **Cause & process state**: **(d)** for `derive_closures.sh --single
  tests/entities.py` outgrowing the 1800 s gate lease (and non-friction
  `PREPR_SKIP_CLOSURES` disclosures per `R12-FRICTION-gate-scoping.md` §2).
- **Cost test**: `6.3 min/cycle` wasted on lease-exceeding `--single` runs vs
  `<0.01 s/run` for `ci_predict.py` / `prepr.sh` lease-cap routing (passes);
  refusing prose disclosures fails the cost test (refused).
- **Outcome**: the proposed countermeasure from `R12-FRICTION-gate-scoping.md` §5
  is implemented in #4961 (P849: `tools/pr/ci_predict.py` + `tools/pr/prepr.sh`
  route lease-exceeding scripts to `closures-autofix`), proposed: close #4980 (open).
