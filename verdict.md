Design review: revise d20030ba4269a91615200b3556119fd6766eca1b class-open

Reviewed design.md at d20030ba42 from a detached worktree, against base 004f30d3f5 and roster origin/handoff/audit-r11-roster@4b178e4486f3d7a732a13257adcf8158c0827ccb. I re-read every seam claim at the base, and they hold: `record_survivors` keeps a retained row's whole entry (tests/mutation_table.py:1499-1530), `_row_entry` and `row_text` pass unknown keys through (:1754-1770), `triage_problems` is at :712 and is called from `main()` at :4009, the nightly step `mutation-ledger-push` and "Report whether the slice reached main" exist (.github/workflows/nightly.yml:311, :456), the workflow's floor is `contents: read` (:46-47), `roster_lib.carry_receivable`/`load_roster_file` exist (tools/audit/seat/roster_lib.py:713, :320), and the D3 seats s1/s2/s3 ("rest") are in dev/audit/config/scopes.json. Step 1 (owner `tests/mutation_table.py`, no new write path) holds. Step 6 (cost fits L) holds. No `design/*` ref in flight names `mutation_table.py`, `nightly.yml` or survivor rows; R11-CI-MUTATION-BUDGET has no design ref.

## Revise points

1. class-open: design.md §2, the field table and the line "The register row also gains `since`". A `gap` verdict row gets `owner` only, with no date. This group's brief quotes the owner ruling (tvofi, 2026-12-05): "a gap verdict is state (c) and so must carry an owner and a date" ("accepted gap ... an owning group and a date (time-boxed debt)"). At the base, every survivor_triage row has only anchor/old/reason/verdict (229 of 229), so nothing supplies that date. Fix wanted: give the gap row a date key in the same grammar module. State whether it is the acceptance date or a due date, which check item (1/2) refuses a missing or malformed one, and what an expired time box does: refuse in Nightly beside item 3, or name the group that consumes it (decision: orchestrator if neither is in scope). Then add a failing test in §6 and a mutation target for it. Routing still writes no verdict. A date is assignment metadata like `owner`, so §5's reviewer control must allow it beside `"owner"`.

2. class-open (step 5, sibling stages): design.md §7 and §2's `group:<ID>` grammar. The design read the roster at da119727. Since then, origin/handoff/audit-r11-roster@4b178e44 appended R11-MUTPIN-climate, R11-MUTPIN-binary-sensor and R11-MUTPIN-pump-arbiter (not-started, carry-receivable). Their briefs tell their fixers to write `gap` rows into tests/mutation_ledger/survivor_triage "naming its owning group (or issue) and a date". They also name this group's owner field as the bare `owner=R11-MUTPIN-<module>`, not `group:R11-MUTPIN-<module>`. Whichever lands second breaks: rows written before this PR in an ad-hoc shape must be re-keyed, and rows written after it are refused by item 1 on the PR lane. Fix wanted: name the exact key names and value grammar (owner and the date from point 1) that those groups must write, and add the forward-carry into each live R11-MUTPIN-* brief to §7 (finding-propagation.md: constrains a not-started stage, so it goes to its roster brief by this PR's merge). Alternatively, have the grammar accept the bare-ID form the briefs already state. Keep the existing rule that this PR routes every gap row present at its merge base.

## Notes for the fixer

- The new Nightly step reads `origin/handoff/audit-r<N>-roster`. `mutation-ledger-push` must fetch that ref explicitly, because the job's checkout does not carry it. If the fetch fails, or the roster dir holds no round, the step must say so and go red: an empty live-group list must not pass item 4 vacuously. Carry: R11-MUTATION-SURVIVOR-ROUTING (item 1)
- Round note (R11-RCA-MUTATION-VACUOUS): there is no code at this SHA, so `vacuous_probe.py` was not run here. Run it at the fixer head before handoff and answer each rule A/B/C line in the body. The §6 mutation targets (bound ±1 and `>=`, the gap branch, scopes-coverage predicate, owner-keep line, `since`-on-new-rows, live-group membership) each need a test that fails on the mutated line for the stated reason. Carry: R11-MUTATION-SURVIVOR-ROUTING (item 2)
- §2 "default the committer date of HEAD": `--routing` run by hand on a stale checkout under-reports overdue rows. Print the reference date on the summary line so a board read shows which date it graded. Carry: R11-MUTATION-SURVIVOR-ROUTING (item 3)

## Decisions routed

None open.

## D12

Nothing under custom_components/** or www/** is touched, so no combination matrix is owed. I found no D12 gap outside scope.

Seat token count: not reported by this harness.
