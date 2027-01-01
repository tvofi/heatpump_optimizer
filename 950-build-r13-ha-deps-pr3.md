Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# build-r13-ha-deps-pr3

Model: opus because a frozen typing rule changes and about 70 type errors in product code are repaired without a change in behaviour.
Decision: the third and last Home Assistant dependency change is ready for its fix review, so that it can land before round 13's finders.

tvofi/heatpump_optimizer, full history, every head and tag. You are a fixer: dev/governance/roles/fixer.md at main. Work from refs/heads/handoff-wip/r13-ha-deps-pr2 (fb51262cbed2f7413317d38fb6cb98457ffbe910) joined with main at d04c3bef186f3f4df0bc8d4eead12773a32b869c (v12.0.0): this change follows that one. The spec below was written on 29 December against an older tree; check each statement of it at your base and say which no longer hold.
First, within 20 minutes, a checkpoint with three measurements: how many errors `mypy --strict` prints with Home Assistant's own types and without the stubs package, by code and by file; whether the locked Home Assistant version ships py.typed; which other places name the stubs package (all of them, by git grep: the design review found this list incomplete).
Then:
1. Tests first; then parts 1 and 2 of the spec.
2. The errors are repaired in the types: annotations, narrowing by a check that already holds, a typed helper. No `type: ignore`, no cast that hides a wrong type, no `Any` put in to be quiet. A real defect the types show is not repaired here: it goes into RESULT.md with file, line and case.
3. Proof of no change in behaviour: tests/env_drift.py --all against your base is identical, the entity and golden tests pass, and the diff of the product files with annotations removed (compare the syntax trees by script) shows only what you list by hand, each line with its reason.
4. structure.py, the typing census, closure check, tests/entities.py, policy_lint with --budgets. A budget that would rise: stop and name it.
If the count is far above 100, or item 3 cannot hold, stop at the checkpoint and say what a smaller first step would be.
Push the head to refs/heads/handoff-wip/r13-ha-deps-pr3; RESULT.md, BODY.md and TITLE.txt on refs/heads/probe/pre-t-build-r13-ha-deps-pr3, first line INCOMPLETE until done, then `Fix done: <sha40>`. No pull request, no comment, no attribution lines; the repository variable HA_TYPING_AUTOMERGE stays untouched.

## The spec
### PR 3 — Strategic Platinum Follow-Up (`@tvofi`-reviewed)

1. **Retire `homeassistant-stubs==2026.9.3` onto HA Core native PEP 561 `py.typed` (preserving auto-merge!):**
   - Update `tests/typing_budgets.json["ruler"]` (`(("ruler", "**"), FROZEN)` in `tools/policy/budget_raise_gate.py:226`): **remove `"homeassistant_stubs"`**, keep only `"mypy"`, `"python_min"`, `"python_version_flag"`, and unversioned `"third_party"` (adding **`"homeassistant"`** unversioned, removing stale **`"threadpoolctl"`** dropped from `manifest.json` in `f3a8cd8d8d4`). Never store a versioned `"homeassistant"` inside `ruler` so routine HA bumps never touch `tests/typing_budgets.json`!
   - Update `tests/typing_ruler.py` (`requirement_lines`, `check_pins`, `measure`): guard 2 asserts `installed_version("mypy") == ruler["mypy"]` AND `installed_version("homeassistant") == lock_pins(LOCK.read_text())["homeassistant"]` (exact parity with the lockfile, zero `typing_budgets.json` churn on future bumps).
   - Remove `homeassistant-stubs` from `tests/requirements-typing.txt` and `.github/dependabot.yml` `ignore:`; recompile cleanly on Linux `x86_64` (dropping the `homeassistant-stubs` override!).
   - Burn down all newly exposed `mypy --strict` errors in `custom_components/heatpump_optimizer/` (est. ~70 as of 2026-11-01) to **`errors: 0`, `by_code: {}`, `type_ignores: 0`** with zero runtime behavior change (`tests/env_drift.py --all` byte-identical).
2. **Advisory `nightly-ha (beta)` arm (outside `REQUIRED_LANES`, zero changes to `action.yml`):**
   - Add standalone `.github/workflows/ha-beta.yml` (`schedule: [{ cron: "23 3 1-7,24-31 * *" }]` + `workflow_dispatch`), `permissions: { contents: read }`, calling `./.github/actions/nightly-ha` with `image: beta`.
   - **Zero changes to `.github/actions/nightly-ha/action.yml`:** line 127 already gates the `--stable-ha` step on `inputs.image == 'stable'`, so `image: beta` skips it automatically with no redundant input flag.
   - Keeping beta in `ha-beta.yml` keeps `_NHA_MATRICES` (`["floor", "stable"]`, `tests/entities.py:27745`) and `REQUIRED_LANES` (`tests/entities.py:33696`) untouched so HA beta churn never reddens PR `nightly-status`.

---

## What the design review said of it
1:**`Design review: revise 55c2b7f00858 architecture-unsound`** *(plus `class-open` on PR 3 sibling sites)*
25:5. **`architecture-unsound` — PR 3 `tests/typing_budgets.json` `FROZEN` ambiguity breaks future auto-merge:**
26:   - **Evidence:** §2 PR 3 item 1 proposes replacing `homeassistant_stubs` in `tests/typing_budgets.json` with `"homeassistant": "<current-stable>"` *or* reading from `tests/requirements-typing.txt`. `tools/policy/budget_raise_gate.py:226` marks `(("ruler", "**"), FROZEN)`: putting a versioned `"homeassistant"` inside `ruler` forces every future HA patch bump to edit `tests/typing_budgets.json`, triggering `budget-raise-gate` (`@tvofi` required) and violating `verify-automerge` Clause 2 (`only tests/requirements-typing.txt`) — breaking auto-merge permanently.
29:6. **`class-open` / `architecture-unsound` — PR 3 missed sibling sites & spurious `skip-typing-pin` input on `nightly-ha/action.yml`:**
30:   - **Evidence:** (a) §4 missed `tests/run.sh:670` and `tests/typing_budgets.json:42` (`ruler.homeassistant_stubs` itself; §4 only listed `9,26,30,60`). (b) §2 PR 3 item 2 adds a new `skip-typing-pin: "true"` input to `.github/actions/nightly-ha/action.yml` for `ha-beta.yml` (`image: beta`), even though `.github/actions/nightly-ha/action.yml:127` **already** gates that step on `inputs.image == 'stable'` (unreasoned special case violating `design-review.md` step 6).
31:   - **Fix wanted:** Add `tests/run.sh:670` and `tests/typing_budgets.json:42` to §4 sibling sites, and drop the redundant `skip-typing-pin` input from PR 3 (`ha-beta.yml` simply calls `./.github/actions/nightly-ha` with `image: beta`).


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `build-r13-ha-deps-pr3`