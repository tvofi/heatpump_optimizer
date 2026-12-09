Owner orders (tvofi, 2026-12-06 ~23:50Z to 2026-12-07 ~00:05Z): the plan page should show any gaps that the weekly token limits cause, and account for them. Where feasible, the replan should order groups to make the best use of the two limits and their resets. It should recalibrate to recent spend per group type and size. The page layout should put the swimlanes first and give the tables a more polished finish.

- `tools/plan/replan.py --capacity FILE` (or `$HPO_CAPACITY`) reads run and pause windows by account.
  - The schedule is drawn in seat time. A pause cuts every running seat, and each cut costs `straddle_resume_minutes` (default 60, not measured).
  - A group not yet started that a pause would cut waits for the next window when that wait costs no more than the cut. Its slot goes to the next group in priority order, so short work fills the window's tail.
  - Every instant is then moved past the pauses before it. The slack is restated in wall hours, and the plan records the closure without pauses.
- `--group-costs FILE` (or `$HPO_GROUP_COSTS`) adds a per-run-window allocation: estimated p50 and p90 cost, overhead, budget and what is left, in % of account A's week. The file is written by the new `tools/plan/group_costs.py`; replan reads the JSON and never imports it.
- `group_costs.py` recalibrates each run:
  - an EWMA with a 24 h half-life;
  - a floor of 4 samples;
  - a rescale to the measured change in account %;
  - a ±30% clamp per run.
- `.github/workflows/governance.yml`: one line runs `group_costs.py --self-test` in `instrument-self-tests` beside `replan.py --self-test` (CI predict named it UNWIRED).
- `tools/audit/seat/plan_page.py`:
  - Layout: a compact header first (the closure with and without pauses, and the critical path with its slack), then the capacity strip, then the swimlanes with each pause shaded and labelled with its reason. The counts, phases, issues chart, flow and all tables come after.
  - Capacity allocation: a section listing the groups each pause cuts, the groups that wait for the next window, the per-window table, and the per-class prior, recent and blended cost with sample counts and the scale.
  - Self-contained: system fonts only, with no external font link.
  - Tables: sticky headers, zebra and hover rows, numbers right-aligned in tabular figures.

Measured on the r11 roster (`origin/handoff/audit-r11-roster`, `--start 2026-12-07T00:40:00 --slots 20 --seats 20 --coordinator-cap 3`): closure 2026-12-14T07:05Z with pauses against 2026-12-12T00:20Z without; 52.75 h of pause before close; 36 groups cut by a pause (mostly working fixers, which cannot wait); 0 deferred.

Red repair for run 47726729534. It is red on three required jobs for three causes, repaired here as seven commits over `e97887ba`:

- **`governance / wave-script` agreement step (UNREGISTERED ISO-timestamp grammar), and the five `ci_predict` self-test arms naming it.** `tools/plan/replan.py` now imports `gh_calls.STAMP` as `_ISO_IN_TEXT` instead of declaring the same `\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ` pattern. Both read the same concept, a UTC `YYYY-MM-DDTHH:MM:SSZ` stamp, and replan already puts `tools/audit/seat/` on `sys.path`. Sharing the reader was preferred to a `pair:` disposition because the two copies are one grammar.
- **`roster_lib` self-test `no tools/ default at this checkout's HEAD names a round` (instrument-self-tests and `tests / fast` via `tests/entities.py`).** `tools/plan/group_costs.py` no longer has the `--roster-ref` default naming `audit-r11`/`wave-r11`, nor the hard-coded `r11/capacity/` state paths. Which roster is read is now `roster_lib.reader_ref`/`roster_path`/`show_roster`'s answer: `--repo`, `--roster-ref` and `--roster-path` override, and a missing roster refuses with `group_costs: REFUSED: ...`. The default state paths take the round from that roster's name, or from `--round` when a `--roster` fixture is given. A fixture with neither `--round` nor both `--capacity` and `--out` is refused (rc 2), never written under a guessed round. This mirrors `replan.load_roster`.
- **`selftest_scope` static: STALE `self-tests-outside-seat`.** The step was re-recorded under strace on this host (Linux) with `python3 tools/ci/selftest_scope.py record --step self-tests-outside-seat`: OK in 1065.0 s, 0 failed, 0 broken traces. Only the step's `run_sha` changed.

Two further reds were found on the way and repaired:

- **`check_scopes.py --self-test`, in the same `self-tests-outside-seat` step, failed once the step ran.** This PR's growth put D5 seat s6 at 4547 M4 units, over `ledger.max_units` 4500. The base has s6 at 4494. The ledger rule says a seat that grows past the cap is re-cut in `scopes.json`, so `tools/plan/**` moves from D5 s6 to s10, beside `tools/policy/**` and `.claude/workflows/`, which are also orchestration instruments. s6 is now 4263 and s10 4381. Moving it to s8 (tests theme, 3559 after) or s9 (`rest`, 4418) was measured and rejected on theme.
- **`group_costs.simulate` crashed on a sparse history.** The `carries-open` arm drew `dist.get("S") or dist.get(size)` with no default, so `random.choice(None)` raised a TypeError whenever neither size had a closed group. The other arm already fell back to one fixer and one reviewer, and both now share `ONE_SEAT_POOL`. This came to light when a self-test arm drove `main` with the live roster.

Production code (`custom_components/`) is untouched, so no D12 matrix is owed.

## Head

`52075e094a00ddc74039e4d05305692857271344` is the head: the PR head `a1b0fa37a4b602441318286d1b82eae7933b415e`, a merge of origin/main at `2d1d24a48c` (no conflict; the claimnotes/ledger driver merged `tests/closures.json` as a set), and one commit re-recording the `self-tests-outside-seat` step closure. No code line of the PR changed. Measured 2026-12-09T01:02Z.


## Mutation proof

Repair commits, each reverted by hand at the head in a scratch worktree, with the killing check:

- `replan.py`: the import is replaced by the re-declared `_ISO_IN_TEXT = re.compile(...)`. `node tools/policy/agreement.mjs` then prints `UNREGISTERED "\\d{4}-..." in tools/audit/seat/gh_calls.py, tools/plan/replan.py` and `RESULT ... unregistered=1`.
- `group_costs.py`: the `--roster-ref` default naming `audit-r11-roster:...wave-r11-groups.json` is restored and committed, because the check reads HEAD. `roster_lib.py --self-test` then prints `135 checks, 1 failed` and `FAIL no tools/ default at this checkout's HEAD names a round (got: ['tools/plan/group_costs.py:622: argparse default: audit-r11', ...])`.
- `group_costs.py --self-test` runs every remaining added predicate (null at the head: rc 0). These mutants all give rc 1:
  - `capf` reverted to `S/r11/capacity/capacity.json`: FileNotFoundError on `r11/capacity/capacity.json`.
  - `out` reverted to `S/r11/...group-costs.json`: FileNotFoundError on `r11/.../group-costs.json.tmp`.
  - `build(..., load_roster(a))` reverted: TypeError (tuple indices).
  - The no-round guard set to `if False:`: FileNotFoundError on `rNone/capacity`.
  - The fixture round set to `11`: FileNotFoundError on `r11/`.
  - The roster round set to `11`: `AssertionError: the newest roster at --roster-ref, and its round`.
  - `--round` ignored: `AssertionError: --round overrides`.
  - The `REFUSED` raise replaced by an empty roster: `AssertionError: a roster path the ref does not carry was read`.
  - `--roster-ref` ignored (`origin/main`): rc 1, a refusal in the throwaway repository.
  - `--roster-path` ignored: AssertionError.
  - `or ONE_SEAT_POOL` deleted from the carries-open arm: `TypeError: object of type 'NoneType' has no len()`.
- The first cut of the resolution check used the live repository. The roster-round-literal and ignored-ref mutants survived it, because the live newest roster is round 11 and HEAD's roster equals main's. That arm was replaced by a throwaway repository whose `side` branch alone carries a round-7 roster over main's round 6, which kills both.
- `selftest_closures.json`: the table only. `selftest_scope static` at `e97887ba` prints `1 problem(s)`, and at the head `0 problem(s)`.

The PR's own mutation proofs, from its previous body:

- `replan.py --self-test`, mutation `capacity-warp` (`left -= room` to `pass` in `wall_minutes`): two checks go red. One is `capacity: seat minutes before a pause are wall minutes; ...`, which got [0, 30, 60, 241, 280]. The other is `capacity: a schedule spanning a pause shifts by exactly the pause length ...`.
- `replan.py --self-test`, mutation `capacity-defer` (`if waits_for_window(n, now) is not None:` to `if False:` in `build_plan`): `capacity-aware order: naive ordering misses a closure deadline the aware order meets` goes red (naive and aware both close at 2026-01-06T06:30Z). Both mutants are in the self-test's own mutation table.
- `plan_page.py --self-test` with the pause-band loop emptied: `capacity: a pause is a shaded band across the lanes, labelled with its reason; ...` goes red (160 checks, 1 failed).
- `group_costs.py --self-test`: the cost seat mutated the clamp, the sample floor and the waste term, and each mutant was killed.

## Null control

Every check named above, run at the PR head `e97887ba` (scratch worktree) and at `9ae9441f52`:

| check | at `e97887ba` | at `9ae9441f52` |
|---|---|---|
| `python3 -I tools/policy/agreement_py.py --out F; node tools/policy/agreement.mjs --py-json F` | `unregistered=1`, `AGREEMENT REFUSED` | `divergent=0 unregistered=0 dead=0 refused=0`, `AGREEMENT ok` |
| `python3 -I tools/pr/ci_predict.py --self-test` | `5 failed` | `0 failed` |
| `python3 -I tools/audit/seat/roster_lib.py --self-test` | `135 checks, 1 failed` | `135 checks, 0 failed` |
| `python3 tools/ci/selftest_scope.py static` | `133 gated step(s), 1 problem(s)` | `133 gated step(s), 0 problem(s)` |
| `python3 -I tools/audit/check_scopes.py --repo .` D5 | — | `s6:4263u`, `s10:4381u` |

For `check_scopes`, the head before the re-cut gave `FAIL D5 ... s6 holds 4547 units`, and the merge base `578ebe43c3` gives `ok D5 ... s6:4494u`.

The original null control (plan byte-identical without a capacity file) is unaffected: `replan.py`'s only change is the regex's source, and `replan.py --self-test` prints `0 failed`.

- Without a capacity file, the plan is byte-identical to origin/main's. The test ran origin/main's and this branch's `replan.py` on the r11 roster with the same `--start`. `plan.json` was byte-identical (sha256 272e19b25c8e9e60…) and stdout was byte-identical.
- Self-test arms:
  - `capacity null control: no pause, the same plan (order, instants, critical path)` covers unlimited capacity, which gives today's order.
  - `capacity: a schedule spanning a pause shifts by exactly the pause length` shifts by exactly L, with no resume cost and no deferral.
  - `capacity null control: a plan without capacity draws no band, strip or allocation` covers the page.
  - In `group_costs.py`, zero new samples change nothing.
- Layout: `dev/audit/harnesses/r11_plan_page_inventory.py` compared origin/main's page with this branch's page for the same plan.json. The result was missing=1, the removed external Google Fonts link, which the owner ordered removed, and added=1 (class `hero`). The page against itself gives missing=0 added=0.
- Self-test results:
  - `replan.py --self-test` (REPLAN_MUTATION_CHILD=1): 0 failed.
  - `plan_page.py --self-test`: 160 checks, 0 failed.
  - `state_docs.py --self-test`: all checks passed.
  - `group_costs.py --self-test`: ok.
- Four `plan_page.py` self-test checks were reworded to the owner's new order: the swimlanes come before the phases and the issues chart, and the tab pane starts at the hero strip.

## Figures

- The scoped gate: `D=$(mktemp -d); python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` gives `MODE: SCOPED -- 2 script(s) run, 38 scoped out`, naming `tests/entities.py` and `tests/harness_headers.py`.
  - `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 2898 ENTITY CHECKS PASSED`, rc 0.
  - `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`: `ALL 112 HARNESS HEADER CHECKS PASSED`.
  - `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh` at the head prints `MODE: FULL -- every test script runs, nothing is scoped out` with the reason `tools/ci/selftest_closures.json changes the gate itself, so every closure is suspect`. It was stopped after its first nine scripts passed, because a FULL mode is a diff the gate cannot scope and CI runs it (fixer.md step 5; owner ruling 2026-12-05). The two scripts the closure selection named before the table changed are the ones above.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, every metric at or under its budget.
- `python3 tools/ci/selftest_scope.py record --step self-tests-outside-seat` at `52075e094a`'s parent (the merge): `OK 797.7s self-tests-outside-seat`, `recorded 1 step(s) ... 0 failed [], 0 broken trace(s)`.
- `python3 tools/ci/selftest_scope.py static`: at the merge before the re-record, `133 gated step(s), 1 problem(s)` (`STALE ... ['self-tests-outside-seat']`, the null control); at `52075e094a`, `133 gated step(s), 0 problem(s)`.
- `python3 tests/structure.py` at `52075e094a`: `STRUCTURE RATCHET PASSED`.
- The scoped gate at `52075e094a` (`tests/closure.py select --diff $(git merge-base origin/main HEAD)`): `MODE: FULL`, reason `tests/closure.py changes the gate itself`; CI runs the full suite (fixer.md step 5).
- `python3 -I tools/audit/check_scopes.py --self-test --repo .`: rc 0 at the head, and rc 0 at the merge base.
- Self-tests at the head:
  - `group_costs.py --self-test`: ok (null control, zero-sample stability, spike isolation, clamp, min samples, roster resolution, state paths).
  - `replan.py --self-test`: 0 failed.

## Red checks

The head `a1b0fa37` was red on `governance / instrument-self-tests`: `STALE tools/ci/selftest_closures.json: run text changed since it was recorded: ['self-tests-outside-seat']`. Repaired in `52075e094a` by merging origin/main and re-recording that one step. The detector is `python3 tools/ci/selftest_scope.py static`, which runs in seconds and which `prepr.sh` already runs; the step went stale when main's self-test reads moved (#4184/#4186) after this branch recorded it, a precondition change no local run on the branch could see earlier. No new detector is owed. The `alert_list` BAD lines in that job are its own planted mutants. The gate's other red was a deferral to a run since concluded.

`tests / closures` (and `tests / closures-autofix`) concluded `cancelled` at `a1b0fa37`, not `failure`: the run was superseded, so it measured nothing and has no cause or cheaper detector to name; the finding is that none exists. At `52075e094a`, `ci_predict.py` (prepr `ci predict` step) predicts no closures red against `2d1d24a48c`; the closures step was skipped locally (`PREPR_SKIP_CLOSURES=1`), so CI's `tests / closures` is the authority.

Earlier, run 47726729534 at `e97887ba` was red on the following checks.

Run 47726729534 at `e97887ba` was red on the following checks.

- `governance / wave-script`: agreement `UNREGISTERED` ISO-timestamp grammar, repaired in `50fa979290`. A cheaper detector already exists: `node tools/policy/agreement.mjs` (0.3 s locally), which `prepr.sh`'s `ci predict` step also forecasts through `ci_predict.py`. No new detector is owed.
- `governance / instrument-self-tests`: three causes, all repaired.
  - The same grammar failed five `ci_predict` self-test arms.
  - The `roster_lib` no-round-in-a-default check failed; repaired in `3d77f9168c`.
  - The `selftest_scope` STALE step failed; repaired in `a79bca5f6d`.
  - The detectors are each instrument's own `--self-test`, run in seconds; the scope record needs strace and runs about 18 minutes.
  - Once the step ran, `check_scopes.py`'s D5 cap also failed; repaired in `9c04f91418`. Its detector is `python3 -I tools/audit/check_scopes.py --repo .`, which runs in seconds.
- `tests / fast (3.14, 1/3)`: `tests/entities.py` failed on the `roster_lib` arm. It shares that cause and detector.
- `gate` judged the run while it was still going and owes nothing of its own.
- `tests / nightly-status` is a known red unrelated to this diff.

## Forward-carry

none

## Friction

- fixer.md: cost: prepr ran with `PREPR_SKIP_CLOSURES=1 PREPR_SKIP_CODE=1` (owner ruling 2026-12-05, scoped prepr only); closures-autofix covers the pull request. Carry: dismissed: the ruling sets this mode, nothing to route

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

