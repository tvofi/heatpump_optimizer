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
HPO_SEAT_KEY: role=fixer group=review-r12-owner-assistant-guide-1a-534d2626 model=flash
- Role/Topic: `fixer` / `review-r12-owner-assistant-guide-1a-534d2626`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `534d26267a065ffa8ce6522a1f40103e19ff28d0`
- Expected return ref(s): `refs/heads/handoff/review-r12-owner-assistant-guide-1a-534d2626`, `refs/heads/handoff-body/review-r12-owner-assistant-guide-1a-534d2626`

---

# Delta Fix Review (Round 3): `R12-OWNER-ASSISTANT-GUIDE` Part 1a (`534d26267a065ffa8ce6522a1f40103e19ff28d0`)

Role: adversarial delta `fix-review` (`dev/governance/roles/fix-review.md`).
Target ref: `refs/heads/handoff/r12-owner-assistant-guide-1a`
Body ref: `refs/heads/handoff-body/r12-owner-assistant-guide-1a` (`68c416c0f2`)
Pinned head SHA: `534d26267a065ffa8ce6522a1f40103e19ff28d0`
Base (`origin/main`): `d8f38327b87267b91f14ac81d5583ce166e986e0` (`v11.3.1`)
Prior verdict: `refs/heads/probe/pre-owner-assistant-guide-1a-8bc3ccc0-local` (`ef498938`, blocked solely on `tests/golden/claimed_drift.txt` dropping active base claims and `may-drift` entries).
Verdict return ref: `refs/heads/probe/pre-owner-assistant-guide-1a-534d2626-local` (orphan commit containing `verdict.md`).

Check out a detached FULL checkout (`--no-tags`, never shallow) at `534d26267a065ffa8ce6522a1f40103e19ff28d0`.

Required verification on Linux:
1. `git diff --stat 8bc3ccc0dd890ca77448a4701cfa52f45a581b35..534d26267a065ffa8ce6522a1f40103e19ff28d0` — confirm it touches ONLY `tests/golden/claimed_drift.txt`.
2. `git merge-tree --write-tree origin/main HEAD` — must exit `0`.
3. `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main` — must exit `0`.
4. `GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) PYTHONPATH=tests/hastub python3 tests/golden.py` — must exit `0`, confirming the 20 claims cover every fixture moving against `origin/main`, none are stale/uncovered, and the omitted `coord_*` + `summer_dhw_only` really have 0 diffs vs `origin/main`.
5. Confirm `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `tests/golden/card_claimed_drift.txt` are byte-identical to `origin/main`.
6. Run `python3 -I tools/audit/seat/ref_privacy.py` and emit zero absolute home directory paths or local usernames.

Output requirements:
- Line 1 of `verdict.md` must be exact:
  `Fix review: merge 534d26267a065ffa8ce6522a1f40103e19ff28d0`
  or:
  `Fix review: blocked 534d26267a065ffa8ce6522a1f40103e19ff28d0 <reason>`
- Push orphan commit with `verdict.md` to `refs/heads/probe/pre-owner-assistant-guide-1a-534d2626-local`.
