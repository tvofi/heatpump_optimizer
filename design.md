# Design: R11-MUTATION-SURVIVOR-ROUTING (L)

Base: `004f30d3f57ac9e9c82076b3eeba6d30821c2e62` (origin/main). Predecessor R11-CI-MUTATION-BUDGET has no handoff head (stage not-started on `handoff/audit-r11-roster` at `da119727c4fa2a905926e9a674cc0dcc09b8f09d`), so code was read at the base. Roster read: that roster-branch commit. D12: nothing under `custom_components/**` or `www/**` is touched, so no combination matrix is owed.

## 1. Owning seam

**Owner: `tests/mutation_table.py`** (test seam) — it already owns both inputs: the register (`SURVIVORS_REL`, `load_survivors`, `record_survivors`) and the verdict rows (`read_rows`, `triage_problems`). Callers only: `.github/workflows/nightly.yml` (`mutation-ledger-push` calls `record_survivors`; gains one step that calls the new check), `tools/audit/enumerate.py` (`d3-sites` reads the routed debt rows), `tests/entities.py` (self-tests). One owner; no split concern.

## 2. Shape

**The field.** One key, `owner`, a string, identical on a register row (`tests/mutation_survivors.json`) and on a `verdict: gap` row under `tests/mutation_ledger/survivor_triage/`. Allowed values, one grammar (a single regex in the module):

| value | meaning | offline validity (PR lane and nightly) | liveness (nightly only) |
|---|---|---|---|
| `group:<ID>` | a roster group owes the killing check | ID matches `R<n>-[A-Z0-9-]+` | ID is a group on the live round roster that `roster_lib.carry_receivable` accepts |
| `issue:<N>` | an open issue owes it | N a positive integer | none in this group (no `issues: read` grant in Nightly; see alternatives) |
| `debt:D3-s<k>` | test debt for the next round's D3 finder seat `s<k>` | `s<k>` is a seat of `D3` in `dev/audit/config/scopes.json` **and** that seat's `files` globs (or `rest`) cover the row's module | same as offline (scopes never close) |

The register row also gains `since`, a UTC date `YYYY-MM-DD`: the date of the nightly run that first recorded it. Neither key exists on an `equivalent` row; an `owner` there is refused (an equivalent mutant owes nobody).

**Invariants kept.** `owner` and `since` are never read by `unpinned_sites`, `disposition_matches`, `completeness_problems` or `drain_pool`: routing changes no count and no draw. A gap row's `anchor`, `old`, `reason`, `verdict` are byte-identical before and after routing (routing is assignment, not triage; ci-autofix.md). Every existing reader tolerates an extra row key — `_row_entry` and `row_text` pass unknown keys through; `ledger_merge.py`, `budget_raise_gate.py`, `ci_predict.py` key on map and anchor only — so the restoring jobs that run the **base** copy (tests.yml pin shards and autofix, `git show "$PINNED":tests/mutation_table.py`) are unaffected: **no p1/p2 split**. The grading lane (tests.yml `python3 tests/mutation_table.py --scope changed`) runs the head copy, so the new refusal binds in the routing PR itself, which must therefore route every gap row in the same commit set.

**The writer** (`record_survivors`). It already keeps a retained row's whole entry (`record = {a: e ...}`), so `owner` survives a re-record today by accident; make it deliberate and pinned: a retained row keeps `owner` and `since` unchanged; a new row gets `since` from the run date (passed in from nightly.yml as `date -u +%F` beside `GITHUB_RUN_ID`) and **no** owner. A row retired by a pin, a triage or a line edit loses its owner with it (a new line text is a new site).

**The check** — a new function beside `triage_problems` returning one sentence per problem, each naming the anchor:
1. a `gap` verdict row with no `owner`, or an invalid one (offline grammar) — **refused everywhere**, including the PR lane in `main()` right after `triage_problems`, since a gap verdict is written by hand in a PR and its author routes it;
2. an `owner` on an `equivalent` row, or a malformed `owner`/`since` on a register row — refused everywhere;
3. a register row with no `owner` and `since` older than **3 days** before the reference date — **refused only by the nightly step and the explicit routing command**, never by the PR lane. Reference date: an explicit flag (nightly passes the run date); default the committer date of HEAD, so a given head always reads the same.
4. nightly only, with a live-group list file passed in: an `owner: group:` naming a group not live — refused (a closed group's unkilled rows are its residual and must be re-routed, by finding-propagation's live-owner rule).

**Age bound: 3 days.** Basis: the register gained one night's rows per scheduled run (the `run` values in the file — enumerator below), and routing is a beat seat's daily pass; 3 days tolerates two missed passes before red, and a fresh row (age 0) is never red. Days, not runs, because R11-CI-MUTATION-BUDGET's second deliverable skips nights with nothing moved, and a run count would then stall the clock.

**Where it runs.** Nightly: a new step at the tail of `mutation-ledger-push`, after "Report whether the slice reached main", on a fresh `origin/main`: build the live-group list (`python3 -I` over `roster_lib.load_roster_file` + `carry_receivable` on `git show origin/handoff/audit-r11-roster:...` — the round number read from the roster dir, never hard-coded), then run the routing command. It runs **after** the push so a routing red never blocks the night's kills. Its red fails the Nightly run, which `tests/nightly_status.py` surfaces as a red, non-blocking check on every PR and the tick board already prints under "non-required red (nightly/record class)". PR lane: items 1–2 only.

**The board read.** A command, `python3 tests/mutation_table.py --routing [--today D] [--live-groups F]`, printing one summary line `MUTATION ROUTING: <open> open, <routed> routed, <unrouted> unrouted (<overdue> past 3 d), <gap> gap, <gap_unowned> gap unowned`, then one `UNROUTED <anchor> since <date>` line per row, exit 1 on any refusal. The same command is the before/after enumerator. `enumerate.py d3-sites` gains state `debt` (rows routed `debt:D3-s<k>`, filterable per seat), which is how the test-debt destination is consumed: the D3 finder's universe already comes from that command (D3.md pre-screen), so routed debt reaches the seat that writes killing checks without a policy edit.

```
nightly shards --survived.json--> mutation-ledger-push
   record_survivors(pins, run, date, unpinned)  -- keeps owner/since, stamps new rows since=date
   push "ci: record nightly kills"
   [new] live groups <- roster branch (roster_lib.carry_receivable)
   [new] mutation_table.py --routing --today date --live-groups F  -> red Nightly -> nightly_status red (non-blocking)
PR lane: mutation_table.py main() -> triage_problems -> [new] gap/owner grammar -> refuse
seat: --routing prints UNROUTED lines -> seat writes owner -> PR
```

## 3. Alternatives (each lost on the code)

- **Writer auto-assigns `debt:D3-*` at record time** (the resolver is deterministic). Lost: every row is owned at birth, so the age check can never refuse and the routing seat's choice of a live group is never made — the same no-consumer state the brief measured. The resolver is kept as a proposal printed by `--routing` (a suggested owner per UNROUTED line); the write stays a seat's.
- **Age check on the PR lane.** Lost: the register is written on main by the ledger App, so an overdue row would redden every unrelated PR (it is no diff's fault), and the head copy grades.
- **Age from `run` id via the Actions API.** Lost: `tests/mutation_table.py` is a stdlib file run under `python3 -I` with no network; a stored `since` is offline and reproducible.
- **Issue liveness in Nightly.** Lost: needs `issues: read` against the workflow's `contents: read` floor (`nightly_status.py` records that floor as deliberate). `issue:` liveness is left to `carry_audit.py`-style seats; Carry below.
- **Owner on a sidecar map instead of the gap row.** Lost: two files per site re-creates the modify/delete conflict the per-row layout removed (`ledger_relpath` docstring).

## 4. Sibling sites (enumerated)

`git grep -l -e mutation_survivors -e survivor_triage -e load_survivors -e triage_problems -- ':!dev/audit/rounds' ':!tests/mutation_ledger'` at the base: covered — `tests/mutation_table.py`, `nightly.yml`, `tests/entities.py`, `tools/audit/enumerate.py`; read and unaffected (pass extra keys through or key on anchor) — `tools/merge/ledger_merge.py`, `tools/policy/budget_raise_gate.py`, `tools/pr/ci_predict.py`, `tests/closure.py`, `tests/case_select.py`, `tools/audit/seat/mutant_run.py`; out of scope (archives, harnesses, decisions, rosters, prose) — the rest. `tests/mutation_budgets.json` keeps no caps-file triage rows today (`layout_problems` refuses them), so no third location. The check over structured input is registered in `field_coverage.mjs` (defect-root-cause.md).

## 5. Routing (deliverable 4)

Resolution per row: (a) a live, carry_receivable roster group whose `files` name the row's module → `group:`; (b) else `debt:D3-s<k>` by the scopes.json seat owning the module. The seat reviews each suggestion; it never writes `verdict`/`reason`/`old`, never moves a site between register and verdict. Reviewer control: `git diff <base>...HEAD -- tests/mutation_ledger/survivor_triage | grep '^[-+] ' | grep -v '"owner"'` prints nothing.

## 6. Evidence plan

- Failing tests first, in `tests/entities.py` beside the survivor-record block (`_SV_ARGS`): (i) a gap row without owner refused by name; (ii) a 4-day-old unowned register row refused, a 0- and 3-day row not; (iii) `debt:D3-s1` on a module only `s2` covers refused; (iv) `record_survivors` on a re-recorded row keeps `owner` and `since`, stamps `since` on a new row only; (v) a `group:` absent from the live list refused, present accepted.
- Null control: with every row owned, `--routing` exits 0 on unmutated main; with one owner deleted it exits 1 naming that anchor. Equivalent-only and empty register: exit 0.
- Mutation targets: the `> 3` comparison (both `>=` and bound ±1), the gap-verdict branch, the scopes-coverage predicate, the owner-keep line in `record_survivors`, the `since` stamp on new rows only, the live-group membership test. Run `vacuous_probe.py` per the round note.
- Before/after, from `--routing` at the fixer's own merge base: open, routed, gap, gap-unowned (and overdue). Goldens: none move.

## 7. Hot files, serial position, carries

Hot: `tests/mutation_table.py`, `.github/workflows/nightly.yml` (shared with R11-CI-MUTATION-BUDGET — fixer starts from its merged head and re-reads its diff of `record_survivors` and the push step); `tests/mutation_survivors.json` (the ledger App writes it nightly — rebase onto the latest night before handoff, then re-route the new rows). Roster `files` must add `tests/entities.py` and `tools/audit/enumerate.py`. No new tracked file. Structure ratchet: the module grows; pay by sharing the gap/owner grammar with `triage_problems`, else ask the owner before push.

## Figures (base 004f30d3, re-measure, never carry)

Register rows 108 (`--routing`'s open count; today `python3 -c "import json;print(len(json.load(open('tests/mutation_survivors.json'))))"`), routed 0 (no `owner` key exists), from 3 distinct `run` values; triage rows 229, gap 62, gap with an owner field 0; gap rows whose reason cites no `#N`/group/PR by regex 29 (the brief's 30 used another matcher).

## Carries

- `issue:` destinations get no liveness check here. Carry: dismissed: format is checked offline and the issue's disposition is already tracked by delivery-status-tracking.md's open-issue rule.
