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
Repairs, all on origin in the branch history:

- `173ac014d8`: `tools/plan/replan.py` imports `gh_calls.STAMP` as `_ISO_IN_TEXT` instead of re-declaring the `\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ` pattern, so the agreement step sees one reader of that grammar. The same commit removed the `--roster-ref` default that named round 11.
- `7d28869eee`: D5's `tools/plan/**` re-cut from s6 to s10. It is now on main, so it is not in this pull request's three-dot diff.
- `52075e094a`: `self-tests-outside-seat` re-recorded after merging origin/main.
- `b52fed57e2`, `05e4e2b2ce`, `03e6ab65fe`, `922bec38ae` (this repair, over `4c01523a`). The fix review at `4c01523a` found that `group_costs.py` did not have these repairs; they had been lost from the branch, and these commits rebuild them:
  - The roster is `roster_lib.reader_ref`/`roster_path`/`show_roster`'s answer. `--repo`, `--roster-ref` and `--roster-path` override it. A roster that cannot be found is refused with `group_costs: REFUSED: ...`, never replaced by a fallback.
  - The default state paths are `<state>/r<N>/capacity/{capacity,group-costs}.json`. `<N>` comes from `--round`, or else from the roster's name (`roster_lib.roster_round`). A `--roster` fixture with neither `--round` nor both `--capacity` and `--out` is refused with rc 2, never written under a guessed round. No path in the file names a round.
  - `simulate`'s `carries-open` arm drew `dist.get("S") or dist.get(size)` with no default. On a sparse history, with no closed group of size S or of the group's own size, `random.choice(None)` raised a TypeError. It now falls back to `ONE_SEAT_POOL` (one fixer and one reviewer), which the other arm already used.
  - New `--self-test` arms cover these. A throwaway repository whose `side` branch alone carries a round-7 roster over main's round 6 checks roster resolution: `--roster-ref`, `--roster-path`, `--round`, and the refusal on a path the ref does not carry. Two state-path arms drive `main` itself: one with `--round` writes under `r7/capacity`, and one with a fixture and no round is refused. A sparse-history arm checks the carries-open fallback.

Production code (`custom_components/`, `www/`) is untouched, so no D12 matrix is owed.

## Head

`922bec38ae33d1d51fe6bb657ec4838882785d45`: the PR head `4c01523a86935868cd79ce6da5ce900ed49502a4` plus the four `group_costs.py` commits above. `git merge-tree --write-tree origin/main HEAD` is clean (rc 0), so origin/main was not merged. Measured 2026-12-09.

## Mutation proof

Each mutant was applied to `tools/plan/group_costs.py` at the head, followed by `python3 tools/plan/group_costs.py --self-test`. The self-test passes at the head (rc 0). Every mutant gives rc 1:

- `capf` default reverted to `os.path.join(S, "r11/capacity/capacity.json")`: `FileNotFoundError ... /r11/capacity/capacity.json`.
- `out` default reverted to `os.path.join(S, "r11/capacity/group-costs.json")`: `FileNotFoundError ... /r11/capacity/group-costs.json.tmp`.
- The no-round guard set to `if False:`: `FileNotFoundError ... /rNone/capacity/capacity.json`.
- The fixture round set to `11`: `FileNotFoundError ... /r11/capacity/capacity.json`.
- The roster round set to `11`: `AssertionError: the newest roster at --roster-ref, and its round`.
- `--round` ignored (`return roster, rl.roster_round(path)`): `AssertionError: --round overrides`.
- The `REFUSED` raise replaced by an empty roster: `AssertionError: a roster path the ref does not carry was read`.
- `--roster-ref` ignored (`reader_ref(args.repo, None)`): `group_costs: REFUSED: cannot list dev/programme/rosters/ at origin/main` in the throwaway repository.
- `--roster-path` ignored (`roster_path(args.repo, ref, None)`): `AssertionError`, raised by the `wave-r6-groups.json` path arm.
- `or ONE_SEAT_POOL` deleted from the carries-open arm: `TypeError: object of type 'NoneType' has no len()`.

No mutant survived.

Reviewer's harness (`verdict/4172:evidence/repro_sparse.py`, run unchanged):

- At `4c01523a`: `carries-open group -> RAISED TypeError: object of type 'NoneType' has no len()`, `ONE_SEAT_POOL in source: False | REFUSED in source: False | hard-coded r11 state path: True`.
- At the head: `carries-open group -> OK, 2 groups`, `ONE_SEAT_POOL in source: True | REFUSED in source: True | hard-coded r11 state path: False`.
- The control (no carries-open group) prints `OK, 1 groups` at both.

The PR's own mutation proofs (re-run by the reviewer at `4c01523a`; `replan.py` and `plan_page.py` are unchanged since):

- `replan.py --self-test`, mutation `capacity-warp` (`left -= room` to `pass` in `wall_minutes`): rc 1, with three capacity checks red.
- `replan.py --self-test`, mutation `capacity-defer` (`if waits_for_window(n, now) is not None:` to `if False:` in `build_plan`): rc 1, `capacity-aware order: naive ordering misses a closure deadline the aware order meets` red.
- `replan.py`: putting back the re-declared `_ISO_IN_TEXT = re.compile(...)` makes `node tools/policy/agreement.mjs` print `unregistered=1` (measured at `e97887ba`, where that line stood).

## Null control

- With the fix reverted (`4c01523a`), the reviewer's harness raises, as shown above. At the head it passes.
- At `4c01523a`, `group_costs.py --self-test` passes, but it has none of the new arms, so it pins nothing about these repairs. At the head, it passes with all of them.
- The plan is unchanged without a capacity file: `replan.py` is unchanged by this repair, and `replan.py --self-test` (REPLAN_MUTATION_CHILD=1) prints `0 failed`. Its arm `capacity null control: no pause, the same plan (order, instants, critical path)` holds.
- `plan_page.py --self-test` prints `163 checks, 0 failed`. Its arm `capacity null control: a plan without capacity draws no band, strip or allocation` holds.
- In `group_costs.py`, zero new samples change nothing (the self-test's `zero-sample stability` arm).

## Figures

At the head:

- `group_costs.py --self-test`: `ok (null control, zero-sample stability, spike isolation, clamp, min samples, roster resolution, state paths)`.
- `roster_lib.py --self-test`: `135 checks, 0 failed`.
- `agreement_py.py` + `agreement.mjs`: `divergent=0 unregistered=0 dead=0 refused=0`, `AGREEMENT ok`.
- `replan.py --self-test`: `0 failed`.
- `plan_page.py --self-test`: `163 checks, 0 failed`.
- `selftest_scope.py static`: `133 gated step(s), 0 problem(s)`.
- `check_scopes.py --repo .` D5: ok, with `s6:115f/0loc/3858u` and `s10:439f/0loc/4461u`, under the 4500 cap.
- The r11-roster closure figures above (2026-12-14T07:05Z against 2026-12-12T00:20Z, 52.75 h, 36 cut) were measured by the authoring seat and not re-derived here. `replan.py` is unchanged by this repair.

## Red checks

CI at `4c01523a` was GREEN (`merge_train.py classify`: `pending: none red: none`). `tests / nightly-status` is not a required context and is unrelated to this diff.

The fix review blocked `4c01523a` on code, not on a red check: `group_costs.py` did not have the repairs the body described. This head repairs that. The cheaper detector is the reviewer's own check: grep the head for the sites the body's mutation proof names. The relayed `vacuous_probe.py` reads only production files, so it printed PASS at `4c01523a`. The previous seat's repair commits existed only as a format-patch in `handoff-body/r11-plan-capacity-pauses-4172-red:RESUME.md` and never reached the branch.

Earlier heads of this pull request were red, and every one of those reds is repaired by a commit on origin:

- At `a1b0fa37`, `governance / instrument-self-tests` was red: `STALE tools/ci/selftest_closures.json ... ['self-tests-outside-seat']`. Repaired in `52075e094a`. The detector is `python3 tools/ci/selftest_scope.py static`, which runs in seconds and which `prepr.sh` already runs. No new detector is owed. At `a1b0fa37`, `tests / closures` was `cancelled` (superseded), so it measured nothing.
- Run 47726729534 at `e97887ba`:
  - `governance / wave-script`: the agreement step refused an `UNREGISTERED` ISO-timestamp grammar, because `replan.py` re-declared `gh_calls.STAMP`. Repaired in `173ac014d8`. The cheaper detector already exists: `node tools/policy/agreement.mjs`, which takes 13 s here and is forecast by `prepr.sh`'s `ci predict` step. No new detector is owed. At this head it prints `AGREEMENT ok`.
  - `governance / instrument-self-tests` failed on three causes:
    - The same grammar failed five `ci_predict` arms.
    - `roster_lib`'s `no tools/ default ... names a round` failed on `group_costs.py`'s `--roster-ref` default. Repaired in `173ac014d8`. The state paths that still named `r11/` are repaired in `b52fed57e2` (this repair).
    - `selftest_scope` STALE. Repaired in `52075e094a`.
    - The detectors are each instrument's own `--self-test`, which run in seconds.
  - `tests / fast (3.14, 1/3)`: `tests/entities.py` failed on the same `roster_lib` arm, with the same cause and detector.
  - `gate` judged that run while it was still running, and owes nothing of its own.

## Forward-carry

none

## Friction

- fixer.md: cost: prepr ran with `PREPR_SKIP_CLOSURES=1 PREPR_SKIP_CODE=1` (owner ruling 2026-12-05, scoped prepr only); closures-autofix covers the pull request. Carry: dismissed: the ruling sets this mode, nothing to route
- fixer.md: cost: the previous repair head `9ae9441f52` never reached origin; this seat rebuilt it by applying `git am -3` to the `RESUME.md` patches 2, 4, 5 and 7 over `4c01523a`. Patches 1, 3 and 6 were already on the branch as `173ac014d8`, `7d28869eee` and `52075e094a`. Carry: dismissed: the seat's return refs now carry the code, nothing to route

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
