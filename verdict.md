Design review: approve 70340a1e1a47df8328ea87dc134e17827f20a304

Round 2. I reviewed design.md at 70340a1e from a detached worktree, as a delta from d20030ba, against base 3f27f27d. Roster read: origin/handoff/audit-r11-roster at 2e16f98b, the commit the note names, and at 5235ff5b, the current tip. tests/mutation_table.py at 3f27f27d still has `triage_problems` at :712, `record_survivors` at :1499 and `completeness_problems` at :1994, so the seam claims from round 1 still hold.

## Round-1 points

1. Point 1 (class-open, gap date): resolved. The design.md §2 key table and check item 1 add `due` (`YYYY-MM-DD`, the due date) to a gap row, and item 1 refuses a missing or malformed one on every lane. Item 5 refuses an expired `due` in Nightly and `--routing` only. Item 5's consumer is named: an orchestrator fix on main. §5's control now admits `"due"`, §6 adds test (vi), and expiry, `due`-format and empty-live-list mutation targets are in the list. The orchestrator's `<`/`<=` choice is pinned as a target.
2. Point 2 (class-open, sibling grammar): resolved. The group form of `owner` is the bare ID, matched by `R[0-9]+-[A-Za-z0-9-]+`. That regex accepts `R11-MUTPIN-binary-sensor`, and test (v) pins it. It is disjoint from `issue:` and `debt:`. The R11-MUTPIN-* briefs at 5235ff5b state `owner=R11-MUTPIN-<module>` and "Due inside the round-11 closure (2026-12-11)", which matches this grammar. §7 states the exact carry text: keys, grammar, the own-ID exclusion and a control command. It also keeps the rule that this PR routes every gap row present at its merge base.

## Steps 1-6

- Step 1 (seam): one owner, `tests/mutation_table.py`. Nightly only invokes it. There is no new write path.
- Step 2 (shape vs finding): every changed behaviour is one of build items (1)-(4) or the owner ruling's state (c) "owner and a date". The design writes no verdict, and the reviewer control in §5 limits a triage diff to `owner`/`due`.
- Step 3 (siblings): the §4 enumeration is unchanged from round 1, which I checked. The stage enumeration now covers four groups plus one dismissed.
- Step 4 (evidence): the failing tests (i)-(vii) all fail on the base, where no `owner`, `due` or `since` key exists. The null control moves under the perturbations the finding names: one owner removed, and one `due` set to yesterday.
- Step 5 (in-flight designs): I read every open `design/*` ref whose note names mutation_table.py, nightly.yml or the survivor files. They are R11-PRE-SHARED-FILES, R11-CI-CASE-SELECT-P3, R11-D3-PINS-fabric and R11-SEAM-comments-tests. None of them claims the survivor register, survivor_triage, `record_survivors` or the `mutation-ledger-push` tail step. They share nightly.yml and mutation_table.py only as hot files, and §7 already sequences those behind R11-CI-MUTATION-BUDGET.
- Step 6 (cost): one file grows, no new tracked file, two roster `files` additions. This fits L.

## Notes for the fixer

- The roster has moved since the note was written. At 5235ff5b, R11-D3-MUTANT-SURVIVORS is stage `done`. A carry to it is unreceivable by `roster_lib.carry_receivable` (`CARRY_DEST_CLOSED`), so carry_audit.py would refuse the §7 bullet that names it. R11-MUTPIN-climate is now `in-progress` with PR #4121. At your merge base, re-run the §7 stage enumeration and carry only to groups that are live and not handed off. Any gap rows R11-D3-MUTANT-SURVIVORS landed are routed by this PR under the merge-base rule. Carry: R11-MUTATION-SURVIVOR-ROUTING (item 1)
- Nightly round discovery (§2 "Where it runs") is circular as written. It takes the round from `wave-r<N>-groups.json` *on* the ref `handoff/audit-r<N>-roster`, which needs N first. Instead, resolve N from `git ls-remote origin 'refs/heads/handoff/audit-r*-roster'` (highest N), or from main's `dev/programme/rosters/`. Then fetch that ref. Keep the red-on-failure arms, and pin them in test (vii). Carry: R11-MUTATION-SURVIVOR-ROUTING (item 2)
- The §5 routing of the gap rows at the merge base writes `owner` and `due` per row by a seat's choice. The `--routing` suggestion is a proposal, not a bulk write. The body states how each `due` was chosen. Carry: R11-MUTATION-SURVIVOR-ROUTING (item 3)
- Round note (R11-RCA-MUTATION-VACUOUS): there is no code at this SHA, so `vacuous_probe.py` was not run here. Run it at the fixer head before handoff, and answer each rule A/B/C line in the body. Carry: R11-MUTATION-SURVIVOR-ROUTING (item 4)

## Decisions routed

- decision: orchestrator, open. design.md §2, "The expired time box's consumer": can a re-route after expiry keep the same `owner` and only move `due` forward? Nothing in this design depends on the answer, because the check grades only the date. Per design-review.md, I name it here as open at approve. Its ruling should be quoted before a fixer is dispatched.

## D12

Nothing under custom_components/** or www/** is touched, so no combination matrix is owed. I found no D12 gap outside scope.

Seat token count: not reported by this harness.
