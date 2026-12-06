Survivor routing for the mutation ledger (R11-MUTATION-SURVIVOR-ROUTING; approved design `design/r11-mutation-survivor-routing` 70340a1e, revision 2, verdict 8084d566). Owner ruling 2026-12-05: the target is every site classified; an accepted gap is time-boxed debt with an owner and a date. Before this PR no register row in `tests/mutation_survivors.json` and no `gap` row under `tests/mutation_ledger/survivor_triage/` named an owner, and nothing read one back.

What lands, all in the owning seam `tests/mutation_table.py`:

- **Grammar** (`OWNER_GROUP`, `OWNER_ISSUE`, `OWNER_DEBT`, `owner_problem`). `owner` is a roster group's bare ID (`R[0-9]+-[A-Za-z0-9-]+`), `issue:<N>` with N > 0, or `debt:D3-s<k>`. A `debt:` owner is valid only when D3 seat `s<k>` of `dev/audit/config/scopes.json` covers the row's module. `debt_seat_covers` answers that with `check_scopes.py`'s own `resolver`, `rest` included, loaded once. A gap row also carries `due` and a register row carries `since`, both strict `YYYY-MM-DD` (`_iso_day`). Its two dash positions refuse the basic (`20261209`) and week (`2026-W50-1`) forms that `date.fromisoformat` alone accepts. It checks dash positions rather than a second copy of the date pattern, because the agreement lane flags a duplicate pattern literal.
- **Check** (`routing_problems`, beside `triage_problems`):
  - Every lane, wired into `main()` right after `triage_problems`:
    - a gap row with no owner, a bad owner, or a missing or malformed `due`;
    - `owner`, `due` or `since` on an equivalent row;
    - a malformed `owner` or `since` on a register row.
  - On a reference date (Nightly and `--routing` only):
    - an unowned register row more than `ROUTING_AGE_DAYS` = 3 days past `since`;
    - an unowned register row with no `since`, or a `since` after the date, because its age is unknowable (fixer.md step 16);
    - a gap row past its `due`.
  - Against the live list:
    - a group owner that no live group holds;
    - the empty list itself.
- **Writer.** `record_survivors(pins, run, since, unpinned)` keeps a retained row whole, `owner` and `since` included. A new row gets `since` (the run date, `RUN_DAY`) and no owner. A row retired by a pin, a triage or an edit leaves with its owner.
- **Nightly.** `mutation-ledger-push` gets a new step, "Grade the survivor routing on main", after "Report whether the slice reached main". It resets to a fresh `origin/main` and calls `nightly_routing(<run date>)` in the same `python3 -I -c 'import mutation_table as m; …'` form as the job's other steps. The job's existing check "mutation-ledger measures without a write grant and mutation-ledger-push writes only rows" refuses any `mutation_table.py --` invocation there. `nightly_routing` first calls `live_groups`, which resolves the round as the highest `refs/heads/handoff/audit-r<N>-roster` from `git ls-remote` (verdict note 2), fetches that ref, and keeps its newest roster's `carry_receivable` groups. It then calls `routing_report` on the run date. An unreadable ref and an empty live list each exit red with their cause.
- **Board read.** `python3 tests/mutation_table.py --routing [--today D] [--live-groups F]` prints the summary line, one `UNROUTED … -> <suggested owner>` or `EXPIRED …` line per row, then every refusal. `tools/audit/enumerate.py d3-sites` gains the state `debt:D3-s<k>`: an accepted gap or a recorded survivor routed to that seat. `--state debt` selects all seats, `--state debt:D3-s2` selects one, and `--by-file` now prints four counts.
- **Routing (deliverable 4).** I chose an owner for each of the 130 register rows and 66 gap rows at the merge base:
  - The register anchors that a live MUTPIN brief names for this field go to that group: `drift.py:Cusum.update CMP_BOUND 6f85c405` to R11-MUTPIN-drift and `name_match.py:score_name GUARD_OFF 9f3c78a6` to R11-MUTPIN-name-match. The two other such anchors, `frontend.py:_www_dir RETURN_DEL d3737df2` and `pump_arbiter.py:hold CMP_BOUND 7549b59b`, were killed on main (201727cd, 3ba5aa31) and have left the register.
  - Every other row goes to the D3 seat covering its module. No other live group owes test debt for these sites. The live groups whose `files` name these modules are production fixes. R11-D3-PINS-solver-p3 owns judged finding ids, not these anchors.
  - The issues that gap-row reasons cite (2819, 1736, 2261, 2229, 1217, 1425, 1410, 1437, 1524, 1718, 363, 1396, 2282) all read state `closed` (`gh api repos/tvofi/heatpump_optimizer/issues/<N> --jq .state`). Every group a gap row's reason cites is closed or absent from the live roster (R9-*, R10-*, R11-OUTSIDE-HONEST-STARTS-RUNS[-P2], R11-SEAM-wallclock-dst). So no gap row is routed to an issue or a group.
  - **How each `due` was chosen (verdict note 3).** All 66 gap rows are `debt:D3-*`, so each gets `2027-01-11`, the expected close of round 12, whose D3 finder receives the debt. That date is the round-11 closure (2026-12-11, stated in the MUTPIN briefs) plus one round length. The round length is 31 days, measured as the first `dev/audit/rounds/round10` commit (2026-10-15) to the first `round11` commit (2026-11-15), each from `git log --reverse --format=%cs -- dev/audit/rounds/round1N | head -1`.
  - The `--routing` suggestion was the proposal, and I wrote the decisions above. No `verdict`, `reason` or `old` changes, and no site moves between the register and a verdict (control in `## Null control`).

Departure from the design, forced by the ledger's canonical form (fixer.md step 17, raised here): `layout_problems` refuses a row whose bytes are not `row_text`, which sorts keys. So `owner` and `due` sit in sorted position (`due` after `anchor`, `owner` after `old`), not after `verdict`. The effect is that the §5 reviewer control prints nothing at all, rather than the one comma the design predicted. The forward-carry text says "sorted position" for the same reason.

D12: nothing under `custom_components/**` or `www/**` changes, so no combination matrix is owed and no golden moves. No D12 gap was found outside scope.

## Head

`59ed6b0ede0bed0aff93de2abf5a016932628c58` is this PR's head. Merge base f119b8260f172ada43f46066512adedd7e5537af (origin/main at this repair, `date -u` 2026-12-06T20:25Z).

Delta from 30b672d1, the PR head when this seat started, for re-review of that delta alone: the repair2 merge 89dcd8e8b9 (main at 0718b3c629, no resolution; `tests/closure.py` and `tests/closures.json` taken whole from 30b672d1), then three commits of this seat:

- 116ba1fc91 merges origin/main f119b826. `git merge-tree --write-tree --name-only origin/main 89dcd8e8` printed `CONFLICT (content): Merge conflict in tests/mutation_survivors.json`, on two hunks: the rows `frontend.py:_www_dir RETURN_DEL d3737df2` and `pump_arbiter.py:hold CMP_BOUND 7549b59b`, which this branch had routed (`owner`) and main deleted as killed (201727cd, 3ba5aa31). Resolution: both rows dropped, every other row keeps this branch's routing. Main added no register row (`set(main) - set(merge base)` is empty; main removed exactly those 2). `tests/closures.json` was merged by the ledger driver, which unioned only `closures["tests/entities.py"]` (both sides moved it; every other key is main's).
- 567129edc5 routes the four gap triages main added without `owner`/`due` (9430256445, 081fcfa0e2): `approach.py:_levels CLAMP_DROP b9e48136`, `runs.py:_mean_excess CLAMP_DROP 2642504f`, `runs.py:_mean_excess CMP_BOUND c3a928c9`, `runs.py:_entry_action GUARD_OFF f0975153`, each `debt:D3-s3` (`debt_seat_covers` returns only s3 for `approach.py` and `runs.py`), due 2027-01-11, the rule above. Null control: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py` at 116ba1fc91 exits 1 with those four rows' 8 refusals (`no owner`, `due None`); at 567129edc5 it exits 0.
- 59ed6b0ede routes 24 register rows that 8a9c9a5e54 (main's `ci: record nightly kills`) added and that reached this branch unowned, with no `since`, through the repair2 merge: `nightly_routing` would have refused each as unrouted of unknowable age once this merged. Each takes the `--routing` suggestion, the D3 seat covering its module: `debt:D3-s1` 6, `debt:D3-s2` 3, `debt:D3-s3` 15. Control: `--routing --today 2026-12-06` at 567129edc5 reads `130 open, 106 routed, 24 unrouted (24 past 3 d)`; at the head `130 routed, 0 unrouted`.

Assignment, not triage, over this seat's delta: `git diff 116ba1fc91 HEAD -- tests/mutation_ledger/survivor_triage tests/mutation_survivors.json | grep '^[-+] ' | grep -v -e '"owner"' -e '"due"' | wc -l` prints 0. The merge itself: `git diff 89dcd8e8 116ba1fc91 -- tests/mutation_survivors.json | grep '^[-+] '` prints 12 lines, all deletions (the two killed rows; 0 added lines), and `diff <(git diff 89dcd8e8 116ba1fc91 -- tests/mutation_ledger/survivor_triage) <(git diff $(git merge-base 89dcd8e8 origin/main) origin/main -- tests/mutation_ledger/survivor_triage)` prints nothing: the merge's triage delta is main's own.

Closures: `./tests/derive_closures.sh --single tests/entities.py --record-only --out-dir D` at 59ed6b0ede finished `exit 0` (2251 s); `python3 tests/closure.py check --in-dir D --partial` prints `closure: committed closures cover every file this run touched`, with 3 committed files untouched (over-scoped, safe); `closure.py merge --in-dir D --partial` keeps them and leaves `tests/closures.json` byte-identical, so no closure commit. `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. Scope: `python3 tests/closure.py select --diff f119b8260f` prints `MODE: FULL` (`.github/workflows/nightly.yml changes the gate itself`), so CI runs the full suite. `vacuous_probe.py --head HEAD`: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

The production delta, mutation proof and null control below were measured at aef5e4af and are unchanged by this delta: it changes no line of `tests/mutation_table.py`, `tests/entities.py` or `nightly.yml`. The routing figures are re-taken at this head.

## Mutation proof

The added lines are under `tests/` and `.github/`, which `mutant_run.py --diff` does not draw, so I mutated them by hand. Command: `python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'python3 <driver> .'`. The driver `exec`s the tracked `tests/entities.py` routing blocks verbatim, from "# Survivor routing (R11-MUTATION-SURVIVOR-ROUTING" to "# The token never reaches a log unmasked", with that file's own imports and an `R.check` that counts reds. The spec holds the design's §6 targets plus every other added predicate. Run at the head aef5e4af:

```
SURVIVED NULL
KILLED age_ge                 (days > ROUTING_AGE_DAYS -> >=)
KILLED age_bound_plus1        (ROUTING_AGE_DAYS 3 -> 4)
KILLED age_bound_minus1       (3 -> 2)
KILLED gap_branch_off         (verdict != "gap" -> False)
KILLED gap_branch_all         (-> True)
KILLED due_presence_off       (gap `if day is None` -> False)
KILLED expiry_le              (day < today -> <=)
KILLED expiry_off
KILLED scopes_cover_true      (debt_seat_covers -> True)
KILLED writer_drops_owner     (retained rows lose owner)
KILLED writer_restamps_kept   (re-record a retained row)
KILLED writer_no_since        (new row without since)
KILLED live_member_gap_off
KILLED live_member_reg_off
KILLED empty_live_off         (routing_problems on an empty live list)
KILLED write_empty_off        (nightly_routing on an empty list)
KILLED lowest_round           (rounds[-1] -> rounds[0])
KILLED receivable_off         (drop carry_receivable)
KILLED unowned_age_off
KILLED no_since_off
KILLED future_since_off
KILLED grammar_lower_refused  ([A-Za-z0-9-] -> [A-Z0-9-])
KILLED equiv_keys_off
KILLED reg_owner_grammar_off
KILLED main_unwired           (main() without routing_problems)
KILLED issue_zero_ok          (issue:[1-9] -> issue:[0-9])
KILLED owner_none_ok          (owner_problem's None arm -> False)
KILLED date_dash_off          (_iso_day without the dash test)
KILLED date_dash4_only        (only the first dash tested)
```

Earlier passes on this branch left survivors that later commits removed. At 9bea76b6 there were three. `live_member_gap_off` is now pinned by a gap-row liveness case. `gap_owner_missing_off` was a branch that only duplicated `owner_problem`'s refusal; it is folded in, and `owner_none_ok` kills it. `due_format_loose` was equivalent because `fromisoformat` already refuses one-digit fields; the regex it mutated is gone. At 8e211d78 the length test `len(value) == 10` survived (`date_len_off`): the dash test already implies the length that `fromisoformat` accepts. It is deleted. The dash test now slices, so a stub like `2026` is refused rather than raising IndexError, and a test row pins that.

The fix's own revert: the same four checks run against the merge base's `tests/mutation_table.py` and `nightly.yml`, with the head's `tests/entities.py`. All four go red: `routing_problems` and `nightly_routing` are absent, `record_survivors() takes from 3 to 4 positional arguments but 5 were given`, and the Nightly step is missing.

Workflow lines (`RUN_DAY`, the routing step, `set -euo pipefail`) cannot run locally. The `R.check` text pins them ("the nightly ledger push grades survivor routing on main after its report", and the wired check that now requires `os.environ["RUN_DAY"]`). CI's Nightly is their behavioural check.

## Null control

- Routing changes no count. `len(unpinned_sites(load_budgets(), inventory()))` reads 989 at the merge base and 989 at the head. `completeness_problems`, `ledger_form_problems` + `layout_problems`, `triage_problems` and `routing_problems` (offline) are each `[]` at the head.
- Design §6 null control, on the head tree with `--today 2026-12-05`: rc 0 with every row owned. Delete one owner (`accuracy.py:AccuracySample.from_dict GUARD_OFF bc58bfe0`, `since` 2026-11-30): rc 1, `…: unrouted since 2026-11-30, past 3 days`. Set one gap's `due` to 2026-12-04 (`boost.py:space_learning_frozen CMP_BOUND ad026ebf`): rc 1, `…: gap past due 2026-12-04 (owner debt:D3-s3)`. An empty register or an equivalent-only triage set passes: the routed tree's own equivalent rows carry no key.
- Assignment, not triage (design §5 reviewer control): `git diff $(git merge-base origin/main HEAD)...HEAD -- tests/mutation_ledger/survivor_triage | grep '^[-+] ' | grep -v -e '"owner"' -e '"due"' | wc -l` prints 0. The same pipeline over `tests/mutation_survivors.json` with only `"owner"` excluded also prints 0.

## Figures

- Register rows and routed rows, base 130 / 0 -> head 130 / 130, from `python3 tests/mutation_table.py --routing --today 2026-12-06`, whose summary line is `MUTATION ROUTING @2026-12-06: 130 open, 130 routed, 0 unrouted (0 past 3 d), 66 gap, 0 gap unowned, 0 gap past due`. The base has no `--routing`, so the base figures come from `len(json.load(open('tests/mutation_survivors.json')))` and a count of rows carrying `owner` at f119b826. Gap rows, base 66 (all unowned) -> head 66 (0 unowned, 0 past due); triage rows by `verdict` under `tests/mutation_ledger/survivor_triage/**/*.json` read equivalent 170, gap 66 at both ends. The unowned count's null control is the base's 66.
- Owners at the head: `debt:D3-s3` 58, `debt:D3-s1` 51, `debt:D3-s2` 19, and one each for R11-MUTPIN-drift and -name-match. These count register rows only, by `collections.Counter(e['owner'] for e in load_survivors().values())`. The 66 gap rows are all `debt:D3-*`.
- `python3 tools/audit/enumerate.py d3-sites --state debt` gives 224 sites. Its last field reads `debt:D3-s1` 87, `debt:D3-s2` 33, `debt:D3-s3` 74, and 30 lines carry an ordinal suffix. `python3 tools/audit/enumerate.py --self-test` gives `SELF-TEST passed (167 arms)`, including the new arm that the per-seat filters partition `--state debt`.
- Live roster groups: `python3 -c 'import sys; sys.path.insert(0,"tests"); import mutation_table as m; print(m.nightly_routing("2026-12-06"))'` at the head prints `LIVE GROUPS: 57`, the summary line above, and rc 0. It read roster b85e56a065. The §7 stage enumeration covers groups whose brief matches `survivor_triage|mutation_survivors`: the receivable ones are R11-MUTPIN-climate, -binary-sensor, -pump-arbiter, -services, -frontend, -drift and -name-match, plus this group; R11-CARRY-FIXER-CONTRACT, R11-D3-MUTANT-SURVIVORS and R11-INSTR-SURVIVOR-LEDGER are closed.
- Scope: `python3 tests/closure.py select --diff 3f27f27d60` prints `MODE: FULL` (".github/workflows/nightly.yml changes the gate itself"). CI runs the full suite. Locally, `PYTHONPATH=tests/hastub python3 tests/entities.py` ran at c787b439. It printed `ok` for all six survivor-record checks, the two existing ones and the four added here, but it also printed one top-level red that my step caused: "mutation-ledger measures without a write grant and mutation-ledger-push writes only rows". At c787b439 the step called `tests/mutation_table.py --routing` inside the push job. aef5e4af replaces that call with `m.nightly_routing(...)`, and the check's three text conditions (`mutation_table.py --`, `run.sh`, `contents: write`, each absent from the job) all read absent at aef5e4af. Every other `FAIL` line in that log is a planted sub-arm of a harness (`a3:`, `a4:`, `hb:` …); `grep '^  FAIL' <log> | grep -v -E '^  FAIL [a-z0-9]+:[a-z_]+  \['` lists only that one line. A fresh run at aef5e4af had not finished when this body was written, so the whole-file result is CI's (MODE: FULL).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `python3 tools/audit/archscore/score.py --diff 3f27f27d60`: `Architecture score: dS +0.0000 NULL`. No production line changes.

## Red checks

- `tests / closures`: red at 41603df5 (job 145952155874, `INERT READS UNDER-APPROXIMATED`: `tests/entities.py` reads `tests/mutation_survivors.json`, `tools/audit/check_scopes.py` and `tools/audit/enumerate.py`, all three on INERT); closures-autofix could not merge it (`skip-merge-failed`). Repaired in this head by the `INERT_EXCEPT` entries and the re-derived `tests/entities.py` closure (252865378b, d2a996e720; `## Head`); `closure.py check --in-dir D --partial` passes on that recording. The cheaper detector exists: `tools/pr/ci_predict.py`'s self-test-reads arm, which `prepr.sh` runs, but this branch's earlier prepr runs skipped closures (`PREPR_SKIP_CLOSURES=1`, the owner's scoped-prepr ruling), so the standing cost is that a new read of an INERT file is found on CI, not before the handoff. Carry: dismissed: repaired in this head; the skip is the owner's ruling

## Forward-carry

- To R11-MUTPIN-binary-sensor, R11-MUTPIN-pump-arbiter, R11-MUTPIN-frontend, R11-MUTPIN-drift and R11-MUTPIN-name-match. These are the §7 enumeration's live groups that have not handed off. Each brief gets this text: *A `gap` row under tests/mutation_ledger/survivor_triage carries two more keys, in the row's canonical sorted position (`--normalize` writes it): `"owner"` and `"due"`. `owner` is a live roster group's bare ID (e.g. `R11-MUTPIN-pump-arbiter`, never R11-MUTATION-SURVIVOR-ROUTING, which closes at merge, after which Nightly refuses the row), `issue:<N>`, or `debt:D3-s<k>` for the D3 seat in dev/audit/config/scopes.json covering the module. `due` is the time box's last day as `YYYY-MM-DD`. Once R11-MUTATION-SURVIVOR-ROUTING merges, tests/mutation_table.py refuses a gap row missing either key on every lane; a row written before that merge is routed by that group. A register row the group pins leaves with its owner. Control: `python3 tests/mutation_table.py --routing` exits 0 on your head after that merge.* Carry: R11-MUTATION-SURVIVOR-ROUTING
- R11-MUTPIN-climate (PR #4121) and R11-MUTPIN-services (handoff-body e7197fd7) have handed off and are frozen, and neither head writes a triage row: `git diff --name-status <merge-base> handoff/<topic> -- tests/mutation_ledger/survivor_triage` is empty for both. Carry: dismissed: no gap row to shape, and a handed-off head is not a carry destination.
- R11-D3-MUTANT-SURVIVORS is `done` at roster 9fe7641d (verdict note 1). Its gap rows are on main and are routed here under the merge-base rule. Carry: dismissed: closed group, its rows routed in this PR.

## Design-review notes

- Note 1 of verdict 8084d566 asks to re-run the §7 enumeration and carry only to live groups that have not handed off. Answered in `## Forward-carry`. Carry: dismissed: answered in this body.
- Note 2 says round discovery is circular as written. `live_groups` now resolves N from `git ls-remote origin 'refs/heads/handoff/audit-r*-roster'` (highest N) and then fetches that ref. Test (vii) pins both red arms and the newest-round choice: with r9 live and r10 newest and closed, it reads EMPTY. Carry: dismissed: built in this PR.
- Note 3 says each gap row's `due` is a seat's choice. The choice and its rule are in the routing paragraph above. Carry: dismissed: answered in this body.
- Note 4 asks for `vacuous_probe.py` at the fixer head. It printed `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)`, so there is no rule A, B or C line to answer. Carry: dismissed: answered in this body.
- The open decision from design §2, whether a re-route after expiry may keep the same owner and only move `due` forward, is left to the orchestrator; nothing here depends on it. Carry: R11-MUTATION-SURVIVOR-ROUTING

- Carry 0 (from r11-ci-mutation-budget, body item 161aaefe) says the drain push does not re-record `max_unpinned_sites` down, because widening the ledger writer's grant beyond new `killed_by` rows and the survivor record is `pending owner confirmation`. Not built here. This PR leaves the grant as it is: `drain_write_set_problems` and `drain_push_problems` are unchanged, and the writer still modifies only `tests/mutation_survivors.json` in place, which now keeps `owner` and `since`. Re-recording the cap waits on that owner ruling. Carry: R11-MUTATION-SURVIVOR-ROUTING
- Carry 1 (from r11-mutpin-pump-arbiter, item 6038aa34) says a mutpin seat pins new checks in the `tests/features_<seam>.py` script its span belongs to, never in the frozen `tests/features.py`. Not built here, because this group pins no production mutant. Its checks are in `tests/entities.py`, the script that holds the survivor-record checks, and `git diff --stat 3f27f27d HEAD` names no `tests/features*.py`. `features_freeze.tree_refusals()` returns `[]` at aef5e4af. The rule binds the R11-MUTPIN-* groups that write pins, so it goes into their briefs, not this group's code. Carry: dismissed: no features script changes in this diff, and the rule binds the pinning groups
- Carry 2 (item 864d574d) is the `After: R11-CI-MUTATION-BUDGET` order. Re-measured for this fire: origin/main is still 3f27f27d, the merge base, so R11-CI-MUTATION-BUDGET has not merged. Its head `handoff/r11-ci-mutation-budget` is still 6a9531af, and `git merge-tree --write-tree 6a9531af aef5e4af` still exits 0 with no conflict. Nothing for this seat to build: whichever of the two merges second merges cleanly. The order is the merge seat's to hold. Carry: dismissed: no conflict at either order, and merge order is the merge seat's
- Carry 3 (item d660df31) is the merge order with R11-MUTPIN-pump-arbiter on the `pump_arbiter.py:hold CMP_BOUND 7549b59b` register row. Re-measured: `handoff/r11-mutpin-pump-arbiter` is still 95ab2fe8 and unmerged, and `git merge-tree --write-tree 95ab2fe8 aef5e4af` still prints `CONFLICT (content): Merge conflict in tests/mutation_survivors.json`. Not built here. This PR cannot drop the row first, because before that pin lands the row is an open survivor and deliverable 4 requires it to be routed. Dropping it here would also move a site out of the register without its pin, which the brief forbids. The resolution stays the one stated in `## Friction`: whichever PR merges second takes the pin's side and drops the row, owner included. Carry: dismissed: the conflict resolves at the second merge, by the recipe in Friction
- Carry 4 (item dcf71ffa) is the design §7 addition of `tests/entities.py` and `tools/audit/enumerate.py` to this group's roster `files`. Not built: this seat may not write the roster (dispatch brief and fire note). Both paths are in this diff (`git diff --stat 3f27f27d aef5e4af`), so a relay or the orchestrator can add them with `roster_edit.py`. Carry: dismissed: a roster write, outside a fixer seat's grant
- Carry 5 (item d3950a78) is the gap-row `owner`/`due` text. The carry fold routed it to this group as well as to the MUTPIN groups. For this group it is already built: `owner_problem`, `_iso_day` and `routing_problems` enforce exactly that text, and the mutation proof above kills every arm. Every gap row this group's diff writes carries both keys (`routing_problems` offline is `[]` at the head). The text still owed to the other groups' briefs is the `## Forward-carry` line, which stays narrowed to its one target. Carry: dismissed: built in this PR; the forward text is the Forward-carry line

## Friction

- fixer.md: cost: the brief says `After: R11-CI-MUTATION-BUDGET`, but that predecessor has not merged. Its head is `handoff/r11-ci-mutation-budget` 6a9531af, the roster reads `not-started`, and the dispatch gave base 3f27f27d. Its diff touches `tests/mutation_table.py` and `nightly.yml` but neither `record_survivors` nor the `mutation-ledger-push` steps; its nearest hunk starts at the `slow:` job, 3 lines past this PR's insertion. `git merge-tree --write-tree 6a9531af HEAD` reports no conflict at aef5e4af. Carry: R11-MUTATION-SURVIVOR-ROUTING
- fixer.md: cost: merge order with R11-MUTPIN-pump-arbiter (`handoff/r11-mutpin-pump-arbiter` 95ab2fe8). That head deletes the register row `pump_arbiter.py:hold CMP_BOUND 7549b59b`, and this PR adds `"owner"` inside the same row, so whichever merges second gets a conflict in `tests/mutation_survivors.json`; `git merge-tree --write-tree 95ab2fe8 HEAD` prints `CONFLICT (content): Merge conflict in tests/mutation_survivors.json`. Resolve it by dropping the row: the pin retires it, owner included. Carry: R11-MUTATION-SURVIVOR-ROUTING
- finding-propagation.md: cost: design §7 adds `tests/entities.py` and `tools/audit/enumerate.py` to this group's roster `files`, but the fire note forbids this seat to edit the roster. Carry: R11-MUTATION-SURVIVOR-ROUTING
- fixer.md: cost: this repair was done twice. The PR branch received the same INERT_EXCEPT repair (252865378b, d2a996e720, merged at 30b672d1, 2026-12-06 15:17Z) while this seat, dispatched for it at 41603df5, was running two `tests/entities.py` recordings of about 35 minutes each. prepr caught it only as a non-fast-forward against the PR branch. Carry: R11-MUTATION-SURVIVOR-ROUTING

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


