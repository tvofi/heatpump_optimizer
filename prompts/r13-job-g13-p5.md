## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=R13-RECORDS-ONE-READER-p5 model=pro
- Role/Topic: `fixer` / `R13-RECORDS-ONE-READER-p5`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `8f3e2766fc2307bee9cf8b0bd7a1b2dcde7e3348`
- Expected return ref(s): `refs/heads/handoff-wip/r13-records-one-reader-p5`

---

# G13, second addition of 2 January: two more parts

Same base, rules and refs as the order and its first addition. Point 6 first if you can, point 5 last; each a commit of its own.

## 5. E13-ESCAPE-FIELDS, its second part (accepted the same day; same file as card 4)
The owner judged seven groups of round 12 missed bugs. Their fields `found_by` and `owned_by` go onto round 12's roster from our side, but `loop_ledger.py` would still print `escapes 0`: it counts only `source: outside`, a HOTFIX name or kind `bug`/`hotfix`, and these have `source: user` and kind `defect`, `fix` or none.
Asks: a group of a user that touches the product and carries an admissible `found_by` of `owner` or `outside` is an escape; while a group of kind `defect` or `fix` from a user carries neither that field nor a recorded "no escape", the row reads `escapes unread (N groups of kind defect or fix from a user carry no found_by)` and not a number. The test of what is an escape stays in one place (`scorecard.py`, `escape_sets`), which line E reads too. The owner has ruled the other groups on the card no escapes (new behaviour or process work); give the roster one way to say so, and no list of names in code.
Enumerator: `R tools/audit/seat/loop_ledger.py --repo . --roster-ref <roster>`, round 12. Before: `escapes 0 by found_by {} by owned_by {}`, also with the fields filled in. After, on a made-up roster until the fields have landed: the seven counted; `R12-OWNER-COMBI-LAYERED` has no owning dimension from the owner and prints as unread, never guessed.
Null control: a group of kind `feature` from a user stays out either way; rounds 10 and 11 still print `unread`; the self-test holds.
Files: `tools/audit/seat/loop_ledger.py`, `tools/audit/seat/scorecard.py`, their pages.

## 6. One grammar for a group's name: the record pull request has been stuck on it since 1 January
`record_row.py` writes a row with the group's name as its tail and then refuses its own row: `GROUP_TAIL` (line 636) allows capitals only, and the groups `R13-LOOPS-end` and `R13-POLICY-standin` have small letters. So #5080 is refused at every run (`AUTOMERGE REFUSE #5080: #5038: the row is not the API's facts`). `roster_lib.GROUP_NAME` already states the grammar.
Asks: the guard builds its tail from `roster_lib.GROUP_NAME`; no second grammar.
Failing check first: a generated row with the tail ` (R13-LOOPS-end).` passes the guard. Before: refused. After: accepted.
Null control: a tail that is no group name (` (see notes).`) and an edited title are still refused; all old rows of `record_row.py --self-test` hold.
Files: `tools/audit/seat/record_row.py`. A commit of its own, and the first to push: it may be taken out alone.

## Scope for this job
- Implement **Section 5 (`E13-ESCAPE-FIELDS`)** ONLY (Point 6 is handled separately on `handoff-wip/r13-records-one-reader-p6`).
- Base: `8f3e2766fc2307bee9cf8b0bd7a1b2dcde7e3348`. Return ref: `refs/heads/handoff-wip/r13-records-one-reader-p5`. Probe ref: `refs/heads/probe/agy-g13-p5` (push `PROGRESS` within 10 min of claim and every 30 min; `RESULT.md`, `BODY.md`, `TITLE.txt`, `logs/`).
- Whole: `loop_ledger.py --self-test`, `scorecard.py --self-test`, `tests/structure.py`, `tests/entities.py`, `tests/doc_claims.py`, `selftest_wiring.py --check`.
