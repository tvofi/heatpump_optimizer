## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-owner-bug-cause model=flash
- Role/Topic: `fixer` / `r12-owner-bug-cause`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-bug-cause`, `refs/heads/handoff-body/r12-owner-bug-cause`

---

# Fix Round 3: `R12-OWNER-BUG-CAUSE` (`466c209d7bbad880f294b413228b90b6304adb7b`)

Model: flash because this is a single spelled-out repair from a round-2 review verdict.
Decision: clear the sole blocking finding in `probe/pre-owner-bug-cause-466c209d-local` (`cfeb4254`) before batching.

Base commit: `466c209d7bbad880f294b413228b90b6304adb7b` (on `refs/heads/handoff/r12-owner-bug-cause`).
Blocking verdict: `refs/heads/probe/pre-owner-bug-cause-466c209d-local` (`cfeb4254`).

## Required changes
1. **`tools/audit/seat/loop_ledger.py:785-787`**: In `main()`, `--propose-cause --group` currently builds `landed` via `(g.get("resume") or {}).get("pr") == pr`, bypassing the shared-file refusal on 3 of 5 round-12 batch merges whose sibling groups keep different or null `resume.pr` (e.g. `451b4804ef` `#4915` containing `R12-SEAM-plan-breach-surface` `resume.pr=4879` and `R12-SEAM-actuation-step` `resume.pr=4914`, `b3809bfe1a` `#4845`, `0a77906484`).
   Match `landed` in `main()` by landing commit (reusing `landing(g, merges)` against the resolved `head`, or `resume.commit` when `head` is not a PR merge subject, plus `resume.pr` when non-null if appropriate).
2. **Self-test & mutant**: Add a self-test and `MUTANTS` entry covering a batch merge whose sibling group keeps a different or null `resume.pr`, verifying `--propose-cause --group` refuses with the shared-file message.
3. **Instrument doc**: Update `tools/audit/seat/instruments/loop_ledger.py.md` to document matching by merge commit instead of `same resume.pr`.
4. **Optional small note**: In `tools/audit/seat/roster_lib.py:1119-1120`, disallow `..` segments in `_CONFIRM` if clean and covered by self-test.
5. **Do NOT modify** `dev/governance/roles/` or `dev/audit/rounds/round12/bug-causes.json` unless needed; re-verify `python3 -I tools/audit/seat/loop_ledger.py --self-test`, `roster_lib.py --self-test`, `roster_edit.py --self-test`, and `python3 -I tools/audit/seat/ref_privacy.py`.

## Publish
Push updated commit to `refs/heads/handoff/r12-owner-bug-cause` and updated body to `refs/heads/handoff-body/r12-owner-bug-cause`. Never emit local host paths.
