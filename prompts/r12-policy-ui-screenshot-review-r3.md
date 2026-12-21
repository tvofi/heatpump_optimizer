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
HPO_SEAT_KEY: role=fixer group=fix/r12-policy-ui-screenshot-review model=pro
- Role/Topic: `fixer` / `fix/r12-policy-ui-screenshot-review`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/fix/r12-policy-ui-screenshot-review`, `refs/heads/handoff-body/fix/r12-policy-ui-screenshot-review`

---

Round 3 fixer repair of PR #4798 (`fix/r12-policy-ui-screenshot-review`, prior head `e28b419a26c03b56be5760ebfb3b7d077ec8671c`).
Two independent reviews returned `blocked` with identical core findings (`refs/heads/probe/rev-4798-dcea392d:VERDICT.md` and `refs/heads/probe/rev-4798-e28b419a:VERDICT.md`).

Resolve ALL 3 blocking findings while staying within `policy_budgets.json` caps (`design-review.md <= 778` ~tok, `fix-review.md <= 2775` ~tok — do NOT raise budgets):
1. Restore the dispatch gate in `dev/governance/roles/design-review.md:45`:
   `One still open at \`approve\` is named on the verdict, and no fixer is dispatched before its ruling is quoted there.`
2. Restore the 4 dropped constraints in `dev/governance/roles/fix-review.md:24-31` (step 6):
   - Seam definition & stopping rule (`a site or a predicate's unguarded domain: every one found, no hunt past it owed`).
   - Axis-block precondition & stated residue carve-out (`of a set the claim quantifies over that no named rule reads nor stated residue category holds`).
   - `class-rule-missing` source (`A body whose issue states more than one seam and names no rule`).
   - Anti-false-pass empty-output guard (`A rule returning nothing means a one-seam class: say so, never read the absence as compliance.`).
3. Complete the refusal contract in `dev/governance/roles/fix-review.md:115-117` (step 17):
   - State the blocking condition and `VERDICT_CLASSES` class word (`blocked <sha> <class>: ...`).
   - Clarify who produces the Chromium screenshots/contact sheets (`light/dark`, `desktop/mobile`, every supported setup combination) and align `evidence/` vs `ev/` naming with lines 7 and 124.
   - Update line 125 (`steps 1 to 16` -> `steps 1 to 17`).

Also address the non-blocking `## Red checks` note (`tests / nightly-status` cites `50715060230` at `924c213`: `mutation-ledger-plan`, `mutation-nightly`, `nightly-ha (floor)`).
Verify:
- `node tools/policy/policy_lint.mjs --budgets` exits 0
- `node tools/policy/check-wave-script.mjs` exits 0 (negative control must remain intact!)
- `node tools/policy/rules_sync.mjs --check` exits 0

Push updated branch to `refs/heads/handoff/r12-policy-ui-screenshot-review-r3` and PR body to `refs/heads/handoff-body/r12-policy-ui-screenshot-review-r3`.
