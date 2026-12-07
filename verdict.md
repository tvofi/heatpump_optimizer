Fix review: blocked 2b5e6275251debe0177140d413fe558453eec59e mutation-vacuous: group_anchor_off issue_anchor_off debt_anchor_off routing_cli_off cli_today_invalid_off report_overdue suggest_live_off nonstr_owner_off fetch_fail_off triage_nondict_off

bus-nonce: c691329308484599295c10319a80a695

## Block

Round 1 of review for this PR; no earlier verdict exists (no probe ref, comment or review on #4130).

The body says the mutation spec "holds the design's §6 targets plus every other added predicate". It does not. My driver (`ev/driver.py`) runs, verbatim from the head's `tests/entities.py`, the survivor-writer check and every check from `_sv_main_src = ...` up to the token-mask block. I ran it over 31 hand mutants of the added lines in `tests/mutation_table.py` (`ev/spec1.json`, `ev/spec2.json`, using `tools/audit/seat/mutant_run.py --spec`, NULL SURVIVED). 21 were KILLED and these 10 SURVIVED:

- `group_anchor_off`, `issue_anchor_off`, `debt_anchor_off`: the `\Z` dropped from `OWNER_GROUP`, `OWNER_ISSUE` and `OWNER_DEBT`. With the anchor gone, the offline grammar accepts `R11-X junk`, `issue:42abc` and `debt:D3-s2x`; the last resolves to seat `s2`. That is a real weakening on every lane. No grammar row in check "every accepted gap and survivor row is owned and dated" has a valid prefix followed by trailing text.
- `routing_cli_off` (`if args.routing:` -> `if False:`) and `cli_today_invalid_off` (the `--today` refusal): no check runs the `--routing` board read, the deliverable the body's own figures come from. With the first mutant, `--routing` falls through to a full mutation-table run.
- `report_overdue` (the "past 3 d" count in `routing_report`) and `suggest_live_off` (`suggest_owner`'s live-group arm): nothing pins `routing_report`'s summary line or the `-> <suggested owner>` proposal.
- `nonstr_owner_off`, `fetch_fail_off`, `triage_nondict_off`: under each, the input stays red, but by a different path (a TypeError, or a `no roster readable` message instead of `fetching ... failed`). Each is equivalent in verdict and differs only in the message. Answer each with a survivor_triage or delete the guard.

To repair: in `tests/entities.py`, add grammar rows with a valid prefix and trailing text for each of the three owner forms. Add one `main(["--routing", "--today", ...])` check over a temporary ledger that asserts the summary line, an `UNROUTED ... -> <owner>` line from a live group, an `EXPIRED` line, the exit code, and exit 2 on a bad `--today`.

## Findings

- Residual: none outside this block. D12: the diff changes nothing under `custom_components/**` or `www/**`, so no combination matrix is owed and no kernel run applies. Carry: dismissed: no production or card change in this diff

## Evidence

- CI: `merge_train.py classify 2b5e6275 --pr 4130` prints `GREEN 2b5e6275251debe0177140d413fe558453eec59e pending: none red: none`, rc 0, read twice; the live PR head is still 2b5e6275. `tests / nightly-status` is red, but it is not in the `owed-reds` set, so it owes no answer.
- Packet: `review_packet.py` refused `head-ready` because classify was unreadable over GraphQL (403); classify over REST read GREEN, as above.
- Merge: `git merge-tree --write-tree origin/main(578ebe43) 2b5e6275` rc 0, with `LEDGER-MERGE: resolved tests/closures.json`. On that merged tree, `tests/mutation_table.py --routing --today 2026-12-07` prints `MUTATION ROUTING @2026-12-07: 130 open, 130 routed, 0 unrouted (0 past 3 d), 66 gap, 0 gap unowned, 0 gap past due`, rc 0. So main's newer commits add no unrouted row.
- Role currency: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty.
- Driver at the head: 6 checks ok, `DRIVER: 0 red`.
- Revert control: the base `tests/mutation_table.py` and `nightly.yml` under the head's `tests/entities.py` give `DRIVER: 6 red` (TypeError from `record_survivors`, AttributeError for `live_groups`, wiring text absent). This matches the body's revert claim.
- Fixer's claimed kills that I re-ran, all KILLED: age_ge, age_bound, gap_branch_off, expiry_le, scopes_true, writer_no_since, empty_live_off, nightly_empty_off, lowest_round, receivable_off, no_since_off, future_off, issue_zero, dash_off, main_unwired, equiv_off, reg_live_off, brief_anchor_off, reg_since_malformed_off, reg_owner_off, report_rc (`ev/mutants1.log`).
- `tools/audit/enumerate.py`: the `--self-test` run prints `SELF-TEST passed (167 arms)`, and governance.yml runs it. The mutant `enum_debt_state_off` is KILLED by it (`ev/mutants_enum.log`). `d3-sites --state debt` prints 224 lines, matching the body.
- `vacuous_probe.py --head HEAD`: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`. This PR's lines sit under `tests/` and `tools/`, outside the probe's reach, which is why the hand mutants above were owed.
- Version: `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched. No golden fixture or claim file is in the three-dot diff, and no `*_budgets.json` moves. The only budget-adjacent move is `tests/closures.json` +3, the recorded reads of the three new `INERT_EXCEPT` files, which `tests/entities.py` now reads.
- Null control (design §5): the body's pipelines re-run at the head print 0 for `survivor_triage` (excluding `"owner"` and `"due"`) and 0 for `mutation_survivors.json` (excluding `"owner"`), so routing changes only the routing keys.
