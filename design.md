# Design note: R11-CI-CASE-SELECT-P2 (plan, selection, fail-safe, run.sh wiring), revision 2

- Base, and the code read: `origin/main` b0a4ae22dee63f1cd7a93e14f299e21f4df8e5ba. There is no predecessor handoff
  (R11-OUTSIDE-CI-3885 is done). P1 merged as #3896 (658fcae30b).
- This revision answers `design-verdict/R11-CI-CASE-SELECT-P2` 9fa2194501, which was revise at ae96c033fb. It replaces
  that note's sections 1-3. It extends the approved `design/R11-CI-CASE-SELECT` 25fa1f76 (verdict b7e7f57f): rules
  (i)-(v), the fail-safe list, P3 and both verdict carries stand, except where section 2 says otherwise.
- **No finder harness: owner report** (tvofi, 2026-11-25, quoted in the approved note). The probes in section 6 are
  the harness. None is committed, and the fixer lands them as `stats` arms.

## 1. The answers to the revise points

**R1: the run-time forward-closure gate is cut.** The reviewer's measurement was made per F-row, at the base. It
reads the static binders (`static_effects`) of each (i)-only span, against the static reads of each span in
`full` minus `lean`. Each name was then classed by the value it holds after the header, `Platform registration`
and `Sensors` have run (probe 6b).
- docs/configuration.md row (only `Sensors` is in (i)): later spans outside `lean` read G1 names that `Sensors`
  binds. Of those, G2 hold no plain data (`ENTRY` FakeEntry, read by 20 spans; `sensors` and `room_sensors`, lists of
  entities; `by_name`, a dict of entities; `empty` FakeCoordinator; `entity`; two `re.Match`). Another G3 needs
  edges carry no static name, so they are dynamic (`@state`, `mods` or a fingerprint). P(escalate) is therefore 1.
  The row's cost is the share of `lean` plus that of `full`, which is G4 against FULL's 1.00.
- governance.yml row: the gate saves at most G5 (lean against full). const.py row: G6 spans are in (i), so every one
  of them would have to digest as plain.
- A restricted digest cannot help, because the names that block it are exactly the ones read outside `lean`. If a
  gate is ever revived, a def digests by its code identity (co_code, co_consts and co_names, recursively), and a
  module by its name plus the @state families. The two routed carries (digest-baseline, logging-ids) apply only to
  that gate. Both are dismissed below.
- **Where the F1 saving actually comes from.** It is 3885-rest's P2a (C1, splitting the omnibus span). The
  configuration.md block, tests/entities.py:871 "_cfgref_hay", binds `_automations_hay`, `_cfgref_hay`, `_hra_tariff`
  and `_unnamed_fields`. `grep -cw` finds each of these G7 times after `Sensors` ends. So once that block is its own
  span, its static fwd set is empty and back*(i) needs no gate. **The fixer of P2a measures this. P2 does not.**

**R2: answered by R1.** With no gate there is no binds map, so a `mods` move cannot bypass one. The condition is
carried to #3885 for any revival: a span with a non-empty `mods` move digests as opaque. The self-test row for it:
S monkeypatches M.f, R calls M.f, S is (i)-only, and the result is ESCALATED. Its mutant drops `mods`.

## 2. A finding the verdict did not name: C5, the table is stale at the base on every arm

- C4 stands. In `git rev-list --first-parent 658fcae30b..b0a4ae22de -- <script>`, the two scripts together count
  G8 commits.
- **But the header arm the previous note kept also fires at this base.** For both scripts, the base's
  `header_hash` differs from the table's. Since `recorded_at` f184477ba8, an ancestor of the base, the header moved
  in G9 first-parent commits, and spans were edited G10 times (probe 6c). A plan that compares the table with the
  head therefore prints `FULL` for both scripts today. It stays `FULL` until a Linux `--cases` re-record, and nothing
  in CI runs one: `git grep -n -- --cases .github` is empty.
- So C4 alone ships an inert plan, and so would any rule keyed to the recording. **P2's value depends on the table
  being re-recorded on main.**

## 3. Shape (owner: tests/case_select.py; callers tests/run.sh, tests/closure.py, and the CI workflow that records)

tests/seam_map.json maps package seams only, and no concern needs two owners.

1. **What this pull request changed** is read from the merge base against the head, never from the table.
   - The header differs between them: the script runs `FULL`.
   - (ii) is the set of spans whose text differs between merge base and head.
   - The blob arm is deleted. `blob` stays in the table as data.
2. **Whether the table is valid for the merge base** is a separate arm. If `recorded_at` is not an ancestor of the
   merge base, or if the merge base's header differs from `header_hash`, the script runs `FULL` with
   `CASES: FULL <script> -- table stale: <arm> since <recorded_at>`. A span the table lacks, or whose hash at the
   merge base differs, runs and is treated as (ii). `CASES: SCOPED` adds `<k> spans stale`.
3. **Selection** is the approved rule, with the full forward closure: `back*(i ∪ ii ∪ fwd(i ∪ ii) ∪ pick(rest))`.
   The fail-safe is FULL for the script. Composition with case_sample is a union of the sets.
4. **Freshness.** A main push whose first-parent range changes a script's header or a span re-records that script
   on Linux (`derive_closures.sh --cases --single`, without `--union`) and commits the table, as `closures-autofix`
   does today for `tests/closures.json`.
   - Cost: G11 script-seconds per recording, times the measured recorder overhead, times G8 pushes over the window.
   - **Stop rule.** The fixer replays the window's pull requests (evidence 5) and ships item 4 only if the seconds
     it saves on pull requests exceed what the recording costs on main. Otherwise the figures go to the
     orchestrator and items 1-3 do not ship either.

```
main push touching a script -> CI recorder (Linux) -> tests/case_closures.json @ main
PR: run.sh -> closure.select -> case_select plan(merge_base, head, table)
      -> stale arm?  yes: CASES: FULL -- table stale
      -> header moved in the PR?  yes: CASES: FULL
      -> back*(i ∪ ii ∪ fwd(i ∪ ii) ∪ pick(rest)) -> CASES: SCOPED k of n, s stale
```

5. **Order:** 3885-rest's P2a (C1) and P2b (C2) come first, then this group. Item 4 is new to the approved part
   list. Whether it rides here or ahead as a part of its own is the orchestrator's decision (section 7).

## 4. Alternatives, and why they lost

- **The run-time digest gate** (the previous note). Measured P(escalate) is 1 on the headline row (R1).
- **A taint gate**: digest only the names the changed file's bytes flow into. It needs a new recorder arm. It is
  also unsound through opaque objects: an entity can read a file inside production code. The split (P2a) gets the
  same row statically, with no run-time arm.
- **Keep the table-versus-head comparison** and let autofix union `files`. C5 shows that this is FULL at the base,
  and the union never repairs `header_hash`.
- **Trust a stale header**, using static files from the head's AST. This is unsound: a header helper that starts
  opening a file adds it to every caller's `files`, and no table records that.

## 5. Sibling sites

- The scripts under the approved 300 s floor are out of scope: `for f in tests/*.py; do grep -cE '^R\.section' $f;
  done` shows dst_checks, optimality, rolling and wood_advisor.
- `git grep -n '"blob"' -- tests tools` finds the readers: tests/case_select.py (`merge_tables`, `entry`) and the
  plan. tools/ci/shards.py reads only span `seconds`.

## 6. The evidence, by file

- **Failing first:** new rows in tests/case_select.py `--self-test`.
  - (C4) Blob neither base nor head, header equal, one span edited: SCOPED with that span. Mutant: restore the blob
    arm.
  - (C5) The merge base's header differs from the table's: FULL `table stale: header`. The head's header differs
    only from the merge base's: FULL. Mutant: compare the table with the head.
  - Null: a fresh fixture table gives SCOPED, with no FAIL.
- **Fixer's harness, under dev/audit/harnesses/:**
  - probes 6a-6c as `stats` arms;
  - the approved evidence 5 replay over the 658fcae30b..merge-base window, with both nulls;
  - the measurement table (#3875, #3887, #3596) against a FULL run on the same runner;
  - recorder overhead: a plain run and a recording run of each script on one host, interleaved, three of each.
    Budget: 10% of script seconds.
- **Probes** (out of tree, on the table and the base AST).
  - **6a.** D = the spans whose `files` hold the changed file. back* walks `needs` and fwd walks the reverse. Each
    set's share is Σ `seconds` over the set divided by Σ over the script.
  - **6b.** For D, the static binders read by each span in full minus lean (`static_effects` replayed as
    `static_needs` does). Each name's value is classed after exec of the header and lean, with
    `PYTHONPATH=tests/hastub`.
  - **6c.** For each first-parent commit since `recorded_at`, compare `split()`'s header hash and span hashes with
    the previous commit's.
- **No goldens move. No claim file changes.**

## 7. Hot files, carries, routing

- **Hot files:** tests/case_select.py, tests/case_closures.json and tests/run.sh, shared with the sampling group and
  with P2a/P2b, so all of them go in series. Item 4 adds a CI workflow file, so the main push goes FULL.
- No pinned grader in a restoring job gains a registration, so there is no p1/p2 split.
- **Decision: orchestrator.** Item 4 is new to the approved parts. Rule whether it rides in P2 or goes ahead as its
  own part. Carry: #3885
- **Decision: orchestrator**, unchanged from the verdict:
  - The stepping fixer's `handoff-wip/r11-ci-case-select-p2` 395ab196f5 keeps the blob arm and compares the table
    with the head, so C4 and C5 both make it inert. Carry: #3885
  - Plan ownership against `design/r11-ci-3885-rest` f139601cee. Carry: #3885
- #3896's three P2 carries (selectivity, recorder overhead, pin-count) are absent from
  dev/programme/carries/carry-3885.json at the base. They are received here, as section 6's arms, and the
  pin-count enumerator is `grep -rhoE '"killed_by": *"[^"]+"' tests/mutation_ledger | sort | uniq -c`.

## Figures

These are probes 6a-6c at b0a4ae22de against tests/case_closures.json at f184477ba8.

- G1 34
- G2 8 (G1 splits as 13 plain, 4 functions, 8 modules, 1 class and these 8)
- G3 17
- G4 0.00 + 1.00
- G5 0.01 (lean 0.98, full 0.99, of 1388 s)
- G6 62 of the base's 66 spans
- G7 0
- G8 22
- G9 features 1, entities 2
- G10 features 108, entities 32
- G11 entities 1388 s, features 1022 s
- **Correction disclosed.** The previous note's F3 0.85 (governance.yml, back*(i)) does not reproduce: probe 6a gives
  0.98 on the same table. The F-figures are superseded by these.

## Notes for the fixer

- Carry: R11-CI-CASE-SELECT-P2 (item stale-since) -- print the stale-span count on every `CASES:` line and the
  stale arm on every FULL, so a table that is never re-recorded shows on every pull request.
- Carry: R11-CI-CASE-SELECT-P2 (item mergebase-text) -- (ii) and the header arm read the merge base's text through
  `git show <merge-base>:<script>`. A shallow checkout lacks that text, so it is FULL, never SCOPED against the
  head alone.
- Carry: #3885 (item gate-mods) -- if a run-time digest gate is ever revived, a span with a non-empty `mods` move
  digests as opaque, with R2's self-test row and mutant.
- The verdict's item digest-baseline. Carry: R11-CI-CASE-SELECT-P2 | dismissed: the gate it constrains is cut (R1)
- The verdict's item logging-ids. Carry: R11-CI-CASE-SELECT-P2 | dismissed: the gate it constrains is cut (R1)
