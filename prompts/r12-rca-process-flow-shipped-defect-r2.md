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
HPO_SEAT_KEY: role=fixer group=r12-rca-process-flow-shipped-defect-r2 model=flash
- Role/Topic: `fixer` / `r12-rca-process-flow-shipped-defect-r2`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4797`
- Target base/head SHA: `ff8def4000`
- Expected return ref(s): `refs/heads/handoff/r12-rca-process-flow-shipped-defect-r2`, `refs/heads/handoff-body/r12-rca-process-flow-shipped-defect-r2`

---

Repair PR #4797 (branch fix/r12-rca-process-flow-shipped-defect, head ff8def4000) to address every blocking defect and note in the independent review verdict at `origin/probe/rev-4797-f5891e89:VERDICT.md`.

Check out `origin/fix/r12-rca-process-flow-shipped-defect`, read `git show origin/probe/rev-4797-f5891e89:VERDICT.md` in full, and update `dev/audit/rca/r11-process-flow-shipped-defect.md` to fix ALL 3 blocking items and ALL 6 notes:
1. Fix `tests/card_browser.mjs` line citations (`438`, `847`, `1185`) and accurately describe the real blind spot in `P9 grid` (`line 1251` skips non-`<text>` SVG geometry `<path>`, `<circle>`, `<rect>` — leaving text-vs-vessel-rim, text-vs-pipe, pipe-vs-pipe crossings, `<path>` outside `viewBox`, and degree-0 parts unchecked).
2. Fix Cause #4: cite `b22b0a739556` (not absent `d43d40bf04`) and `f44e331146` accurately as verified in the tree/PR #4359 history.
3. Fix the `RELEASE_NOTES.md` count (re-derive with the exact command, e.g. `25` matching lines, or label `P(recurrence)` explicitly as an estimate without the `82` figure).
4. Fix all 6 notes: `process_plant.py:204`, `processLabelBoxes()` at `heatpump-optimizer-card.js:18354`, `processGeometry()` at `18194` (`18245`, `18248`) and `cold` caption (`18629-18630`, not an open junction dot), split process state into two distinct failure rows (one `(c)`, one `(a)`), add induced work to the cost test, link PR #4798 (policy PR) and add rung justification per `root-cause.md` §5.

Push your updated branch to `refs/heads/handoff/r12-rca-process-flow-shipped-defect-r2` and body to `refs/heads/handoff-body/r12-rca-process-flow-shipped-defect-r2`.
