# Design: R11-MUTATION-SURVIVOR-ROUTING (L) — revision 2

Base: `004f30d3f57ac9e9c82076b3eeba6d30821c2e62` (origin/main at dispatch; origin/main is now `3f27f27d600a4427b574d282377658979ecb700f`, re-measured below). Predecessor R11-CI-MUTATION-BUDGET has no handoff head (not-started), so code was read at the base. Roster read: `origin/handoff/audit-r11-roster` at `2e16f98b7283bb70808e0da14ad9464754466659`. D12: nothing under `custom_components/**` or `www/**` is touched, so no combination matrix is owed.

## Changes against `Design review: revise d20030ba` (delta review from d20030ba)

- **Point 1 (gap date).** A `gap` row gains `due`, a calendar date `YYYY-MM-DD`: the **due date** of the time box, not the acceptance date. Check item 1 refuses a missing or malformed `due`; new item 5 refuses an expired one, in Nightly and `--routing` only, beside item 3. §5's control admits `"due"` beside `"owner"`. New failing test (vi) and two new mutation targets in §6.
- **Point 2 (sibling grammar).** The group form of `owner` is the **bare group ID** the R11-MUTPIN-* briefs already state (`R11-MUTPIN-pump-arbiter`), not `group:<ID>`; the regex admits lower case, which the old `R<n>-[A-Z0-9-]+` refused for `R11-MUTPIN-binary-sensor`. §7 names the exact keys and lists a forward-carry into every live group whose brief writes a `gap` row (four, one more than the verdict counted: R11-MUTPIN-services was appended after `4b178e44`, and R11-D3-MUTANT-SURVIVORS writes gap rows too).
- The verdict's three notes for the fixer are folded into §2 and §6 as design.
- Unchanged: §1, §3 (one alternative added), §4, the age bound, the writer, the PR-lane/Nightly split.

## 1. Owning seam

**Owner: `tests/mutation_table.py`** (test seam) — it already owns both inputs: the register (`SURVIVORS_REL`, `load_survivors`, `record_survivors`) and the verdict rows (`read_rows`, `triage_problems`). Callers only: `.github/workflows/nightly.yml` (`mutation-ledger-push` calls `record_survivors`; gains one step that calls the new check), `tools/audit/enumerate.py` (`d3-sites` reads the routed debt rows), `tests/entities.py` (self-tests). One owner; no split concern.

## 2. Shape

**The keys.** `owner` on a register row (`tests/mutation_survivors.json`) and on a `verdict: gap` row under `tests/mutation_ledger/survivor_triage/`; `due` on a gap row only; `since` on a register row only. One grammar module-level in `tests/mutation_table.py`:

| `owner` value | meaning | offline validity (PR lane and Nightly) | liveness (Nightly and `--routing --live-groups`) |
|---|---|---|---|
| bare group ID, regex `R[0-9]+-[A-Za-z0-9-]+` | a roster group owes the killing check | matches the regex | ID is a group on the live round roster that `roster_lib.carry_receivable` accepts |
| `issue:<N>` | an open issue owes it | N a positive integer | none (see Carries) |
| `debt:D3-s<k>` | test debt for the next round's D3 finder seat `s<k>` | `s<k>` is a seat of `D3` in `dev/audit/config/scopes.json` **and** that seat's `files` globs (or `rest`) cover the row's module | same as offline |

The three forms are disjoint by first character (`R` digit, `i`, `d`). `due` and `since` are `YYYY-MM-DD`, valid by `datetime.date.fromisoformat`. `since` is the date of the nightly run that first recorded the register row. `due` is the last day the accepted gap may stand (owner ruling 2026-12-05: "an owning group and a date (time-boxed debt)"); the seat that writes or routes the gap row picks it — for a group owner, that group's due date (R11-MUTPIN briefs: the round-11 closure, 2026-12-11). No key of the three exists on an `equivalent` row.

**Invariants kept.** `owner`, `due`, `since` are never read by `unpinned_sites`, `disposition_matches`, `completeness_problems` or `drain_pool`: routing changes no count and no draw. A gap row's `anchor`, `old`, `reason`, `verdict` are byte-identical before and after routing (assignment, not triage; ci-autofix.md). Every existing reader tolerates an extra row key — `_row_entry` and `row_text` pass unknown keys through; `ledger_merge.py`, `budget_raise_gate.py`, `ci_predict.py` key on map and anchor only — so the restoring jobs that run the **base** copy (tests.yml pin shards and autofix) are unaffected: **no p1/p2 split**. The grading lane runs the head copy, so the new refusal binds in the routing PR itself, which must give every gap row present at its merge base an `owner` and a `due` in the same commit set.

**The writer** (`record_survivors`). A retained row keeps `owner` and `since` unchanged (deliberate and pinned, not by accident of `record = {a: e ...}`); a new row gets `since` from the run date (nightly.yml passes `date -u +%F` beside `GITHUB_RUN_ID`) and **no** owner. A row retired by a pin, a triage or a line edit loses its owner with it.

**The check** — a new function beside `triage_problems`, one sentence per problem, each naming the anchor:
1. a `gap` row with no `owner`, an `owner` outside the offline grammar, no `due`, or a malformed `due` — **refused everywhere**, including the PR lane in `main()` right after `triage_problems`: a gap verdict is written by hand in a PR and its author owns and dates it;
2. an `owner`, `due` or `since` on an `equivalent` row, or a malformed `owner`/`since` on a register row — refused everywhere;
3. a register row with no `owner` and `since` older than **3 days** before the reference date — Nightly and `--routing` only;
4. Nightly and `--routing --live-groups F` only: a bare-ID `owner` (register or gap row) not in the live list — refused (a closed group's rows are its residual and are re-routed to a live owner, finding-propagation.md);
5. a `gap` row whose `due` is before the reference date — Nightly and `--routing` only, never the PR lane (an expiry is no diff's fault, and would redden every PR on the day it passes).

**The expired time box's consumer.** Item 5's red is a Nightly red, which the orchestrator fixes on main ("nightly-status grades main, where the orchestrator fixes its lane", defect-root-cause.md): by a pin that kills the site, or a re-route PR writing a new `owner` and `due` and nothing else. Whether a re-route may keep the same owner and only move `due` forward: **decision: orchestrator**. Nothing in this design depends on it; the check grades only the date.

**Reference date.** `--today D` (Nightly passes the run date); default the committer date of HEAD, so a head always reads the same. The summary line prints it, so a board read on a stale checkout shows which date it graded.

**Age bound: 3 days.** The register gains one night's rows per scheduled run, and routing is a beat seat's daily pass; 3 days tolerates two missed passes, and a fresh row (age 0) is never red. Days, not runs, because R11-CI-MUTATION-BUDGET skips nights with nothing moved.

**Where it runs.** Nightly: a new step at the tail of `mutation-ledger-push`, after "Report whether the slice reached main", on a fresh `origin/main`. It **fetches `refs/heads/handoff/audit-r<N>-roster` explicitly** (the job's checkout does not carry it), takes the round as the highest `wave-r<N>-groups.json` under `dev/programme/rosters/` on that ref, builds the live list with `python3 -I` over `roster_lib.load_roster_file` + `carry_receivable`, and runs the routing command. A failed fetch, no round file, or an empty live list prints its cause and exits red: item 4 never passes vacuously. It runs **after** the push, so a routing red never blocks the night's kills; `tests/nightly_status.py` surfaces it as a non-blocking red. PR lane: items 1–2.

**The board read.** `python3 tests/mutation_table.py --routing [--today D] [--live-groups F]` prints `MUTATION ROUTING @<date>: <open> open, <routed> routed, <unrouted> unrouted (<overdue> past 3 d), <gap> gap, <gap_unowned> gap unowned, <gap_expired> gap past due`, then one `UNROUTED <anchor> since <date> -> <suggested owner>` or `EXPIRED <anchor> due <date> owner <owner>` line per row; exit 1 on any refusal. It is the before/after enumerator. `enumerate.py d3-sites` gains state `debt` (rows owned `debt:D3-s<k>`, filterable per seat), which is how the test-debt destination reaches the D3 finder (D3.md pre-screen).

```
nightly shards --survived.json--> mutation-ledger-push
   record_survivors(pins, run, date, unpinned)  -- keeps owner/since, stamps new rows since=date
   push "ci: record nightly kills"
   [new] git fetch origin handoff/audit-r<N>-roster || red; live groups <- carry_receivable; empty -> red
   [new] mutation_table.py --routing --today date --live-groups F  -> items 1-5 -> red Nightly (non-blocking)
PR lane: mutation_table.py main() -> triage_problems -> [new] items 1-2 -> refuse
seat: --routing prints UNROUTED / EXPIRED -> seat writes owner (+ due) -> PR
```

## 3. Alternatives (each lost on the code)

- **Writer auto-assigns `debt:D3-*` at record time.** Lost: every row is owned at birth, so item 3 can never refuse and a live group is never chosen. Kept as the suggestion `--routing` prints; the write stays a seat's.
- **Age or expiry check on the PR lane.** Lost: the register is written on main by the ledger App and dates pass without a diff, so an overdue row would redden every unrelated PR.
- **Age from `run` id via the Actions API.** Lost: the module is stdlib under `python3 -I`, no network; a stored date is offline and reproducible.
- **Acceptance date instead of a due date on the gap row.** Lost: an acceptance date boxes nothing unless the check also fixes a duration, which would then be one number for every owner; a due date is the box itself and is what the MUTPIN briefs already state ("Due inside the round-11 closure").
- **`group:<ID>` prefix.** Lost: four live briefs already state the bare form; a prefix forces their rows to be re-keyed or refused, and the bare ID is already disjoint from the other two forms.
- **Issue liveness in Nightly.** Lost: needs `issues: read` against the workflow's `contents: read` floor.
- **Owner on a sidecar map.** Lost: two files per site re-creates the modify/delete conflict the per-row layout removed (`ledger_relpath` docstring).

## 4. Sibling sites (enumerated)

`git grep -l -e mutation_survivors -e survivor_triage -e load_survivors -e triage_problems -- ':!dev/audit/rounds' ':!tests/mutation_ledger'` at the base: covered — `tests/mutation_table.py`, `nightly.yml`, `tests/entities.py`, `tools/audit/enumerate.py`; read and unaffected — `tools/merge/ledger_merge.py`, `tools/policy/budget_raise_gate.py`, `tools/pr/ci_predict.py`, `tests/closure.py`, `tests/case_select.py`, `tools/audit/seat/mutant_run.py`; out of scope (archives, harnesses, decisions, prose) — the rest. Sibling **stages** that write gap rows: the roster groups whose brief matches `survivor_triage|mutation_survivors` and is not closed (§7). The check over structured input is registered in `field_coverage.mjs`.

## 5. Routing (deliverable 4)

Resolution per row: (a) a live, carry_receivable roster group whose `files` or brief name the row's module (the MUTPIN briefs list their register anchors) → bare ID; (b) else `debt:D3-s<k>` by the scopes.json seat owning the module. A gap row gets a `due` beside its owner. The seat reviews each suggestion; it never writes `verdict`/`reason`/`old`, never moves a site between register and verdict. Reviewer control: `git diff $(git merge-base origin/main HEAD)...HEAD -- tests/mutation_ledger/survivor_triage | grep '^[-+] ' | grep -v -e '"owner"' -e '"due"'` prints only the comma a JSON key insertion moves onto the preceding `"verdict"` line (the fixer writes the two keys after `verdict` so that line is the only other change, and states it).

## 6. Evidence plan

- Failing tests first, in `tests/entities.py` beside the survivor-record block (`_SV_ARGS`): (i) a gap row without owner refused by name; (ii) a 4-day-old unowned register row refused, a 0- and 3-day row not; (iii) `debt:D3-s1` on a module only `s2` covers refused; (iv) `record_survivors` on a re-recorded row keeps `owner` and `since`, stamps `since` on a new row only; (v) a bare-ID owner absent from the live list refused, present accepted, and `R11-MUTPIN-binary-sensor` accepted by the offline grammar; (vi) a gap row with no `due`, and one with `due: "2026-13-01"`, refused by item 1 on the PR lane; a `due` one day before `--today` refused by item 5, equal to it accepted, and the same row not refused by `main()`'s PR-lane path; (vii) the Nightly live-list step with an unfetchable roster ref and with an empty list exits red with its cause.
- Null control: with every row owned and dated in the future, `--routing` exits 0 on unmutated main; with one owner deleted it exits 1 naming that anchor; with one `due` set to yesterday it exits 1 naming that anchor. Equivalent-only and empty register: exit 0.
- Mutation targets, each killed by a test that fails on the mutated line for the stated reason: the `> 3` age comparison (`>=`, bound ±1); the gap-verdict branch; the `due` presence/format test in item 1; the `<` expiry comparison in item 5 (`<=`); the scopes-coverage predicate; the owner-keep line in `record_survivors`; the `since` stamp on new rows only; the live-group membership test; the empty-live-list refusal. At the fixer head, before handoff, run `vacuous_probe.py` per the round note (`git fetch origin proto/vacuous-probe`) and answer each rule A/B/C line in the body.
- Before/after, from `--routing` at the fixer's own merge base: open, routed, gap, gap unowned, gap past due (and overdue). Goldens: none move.

## 7. Hot files, serial position, carries

Hot: `tests/mutation_table.py`, `.github/workflows/nightly.yml` (shared with R11-CI-MUTATION-BUDGET — fixer starts from its merged head and re-reads its diff of `record_survivors` and the push step); `tests/mutation_survivors.json` (rebase onto the latest night before handoff, then re-route new rows); `tests/mutation_ledger/survivor_triage` (shared with every group below — rebase onto main before handoff and give every gap row then present an `owner` and `due`, including rows a sibling merged first). Roster `files` must add `tests/entities.py` and `tools/audit/enumerate.py`. No new tracked file. Structure ratchet: pay by sharing the grammar with `triage_problems`, else ask the owner before push.

**Forward-carries, landed by this group's fixer into each live group's roster `brief` on `handoff/audit-r11-roster` by this PR's merge** (finding-propagation.md: narrows a not-started stage). Text, identical for each: *A `gap` row under tests/mutation_ledger/survivor_triage carries two more keys after `verdict`: `"owner"` — a live roster group's bare ID (e.g. `R11-MUTPIN-pump-arbiter`, never this group's own ID: it closes at merge and Nightly then refuses the row), `issue:<N>`, or `debt:D3-s<k>` for a D3 seat in dev/audit/config/scopes.json covering the module — and `"due"`, the time box's last day as `YYYY-MM-DD`. tests/mutation_table.py refuses a gap row missing either once R11-MUTATION-SURVIVOR-ROUTING merges; a row written before that is routed by that group. Control: `python3 tests/mutation_table.py --routing` exits 0 on your head after that merge.*
- R11-MUTPIN-binary-sensor (3 surviving sites) — Carry: R11-MUTPIN-binary-sensor
- R11-MUTPIN-pump-arbiter (3 sites, 1 register row) — Carry: R11-MUTPIN-pump-arbiter
- R11-MUTPIN-services (3 sites) — Carry: R11-MUTPIN-services
- R11-D3-MUTANT-SURVIVORS (brief permits `gap` with a reason only) — Carry: R11-D3-MUTANT-SURVIVORS
- R11-MUTPIN-climate: no carry. Its PR #4121 is open (frozen at handoff) and writes no triage row; its brief lists 0 survivors. Carry: dismissed: no gap row to shape.
- A group appended to the roster after `2e16f98b` with a brief matching `survivor_triage`: the fixer re-runs the §4 stage enumeration at its merge base and carries the same text to each.

## Figures (re-measure, never carry)

Enumerator for triage rows: count of `*.json` under `tests/mutation_ledger/survivor_triage` by `verdict` and by key set; for register rows: `len(json.load(open('tests/mutation_survivors.json')))`. Base 004f30d3: register 108, routed 0; triage 229 (equivalent 167, gap 62), every row keyed exactly anchor/old/reason/verdict. origin/main 3f27f27d: register 108; triage 230 (equivalent 168, gap 62), same key set.

## Carries

- `issue:` destinations get no liveness check here. Carry: dismissed: format is checked offline and the issue's disposition is already tracked by delivery-status-tracking.md's open-issue rule.
- Same-owner `due` extension on an expired gap row. Carry: dismissed: decision: orchestrator, no part of this design depends on it.
