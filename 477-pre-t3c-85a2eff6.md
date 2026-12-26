Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Review: the T3c heads (batch/r12-t3c 85a2eff633)

You are the Fix Reviewer. Read `CLAUDE.md`, `dev/governance/roles/fix-review.md` and `dev/governance/rules/` and follow them.
Repository tvofi/heatpump_optimizer. `git fetch --unshallow origin; git fetch origin batch/r12-t3c pull/4854/head pull/4859/head`. Call the owner tvofi.
Change nothing in any pull request and post no comment.

| PR | new head (in batch/r12-t3c) | scope |
|---|---|---|
| #4854 | a1f7a189d92bab067bd0b42a51561971c582be04 | the conflict resolutions over the PR's current head, plus every open finding of refs/heads/verdict/4854 (its stress reading is refs/heads/probe/r12-stress-main-r2, RESULT.md: HOST on both rows) |
| #4859 | 8eddad6c2393cb122a28d68a87776ccbd1f54b7b | its FIRST review: the PR's whole patch and the resolutions |

Return per pull request, as each is done: an orphan commit holding verdict.md and ev/ (no host paths) on refs/heads/probe/pre-<pr>-<first 8 of the new
head>. verdict.md's first line is exactly `Fix review: merge <new head>` or `Fix review: blocked <new head> <class>: <why>`; every finding item carries
its `Carry:` line. A gate that is red or absent because its run was cancelled in the drain is not a block: state `pending-ci: gate`.
Then sign: check your inbox (topic pre-t3c) every 10 minutes for up to 3 hours. On `NONCE <pr> <32 hex>`: add `bus-nonce: <hex>` as the third line of
that verdict.md, change nothing else, push it with ev/ as an orphan commit to refs/heads/probe/rev-<pr>-<first 8 of the hex>.

---

## T3c

**#4859**
- `tests/features_model.py`: both sides add sections at the same place. All kept, the ones from T3a first. The closing bracket the two blocks shared is written twice.
- Merged by git, worth a look: `heat_price.py`. #4842 splits out `raw_heat_prices`, which divides a price by a COP. #4859 changes which COP goes in: the part-load factor at the combined
  level of space heat and hot water, floored at 1. The two do not touch the same step.
- A check of every import and of every direct call to a module function, over all 129 modules of the merged package, finds nothing missing.

**#4854**
- `pump_arbiter.py`: one import line, with both `log_latch` (#4854) and `manual_plan` (#4857). Both are used.
- `tests/entities.py`, the list of allowed log lines: #4854 removes five entries and #4860 two. All seven are gone; `circulation.command` and `disinfection.release` remain.

## #4831 (tooling, not in the production stack)

Resolved head be04001e97984e912d519e97ac780aefd1b265ef: the handoff head 55a4c0b4 with main 6502411cdb merged in.
- `tools/audit/product_reads.py`: both sides add self-test arms at the end. Both kept; the self-test passes, 634 arms.
- `dev/audit/rounds/round12/product-reads/operation-symbols.json`: **18 records removed**, 204 before and 186 after. Not a conflict: the self-test refuses a record whose code site is gone.
  All are `kind: hold` in `heatpump_optimizer.coordinator`, and every one has the verdict `not_run`. They are these three functions, each in the six states
  `boost`, `dhw_only`, `error_exit`, `idle`, `partial` and `post_upgrade`:

  | Function | Records |
  |---|---|
  | `HeatPumpOptimizerCoordinator._async_first_refresh_light` | 6 |
  | `HeatPumpOptimizerCoordinator._async_update_data` | 6 |
  | `_fail_update_held` | 6 |

  To check: before #4860 (733cc7fc7f) the site census finds a hold in each of the three. On main 6502411cdb it finds none there, 31 sites in all, and each has its records.




End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `pre-t3c`

A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).