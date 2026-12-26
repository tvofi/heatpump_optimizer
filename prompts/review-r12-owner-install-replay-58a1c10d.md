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
HPO_SEAT_KEY: role=fixer group=review-r12-owner-install-replay-58a1c10d model=flash
- Role/Topic: `fixer` / `review-r12-owner-install-replay-58a1c10d`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `58a1c10d0c072911b93a259113092c1e6f05e98d`
- Expected return ref(s): `refs/heads/handoff/review-r12-owner-install-replay-58a1c10d`, `refs/heads/handoff-body/review-r12-owner-install-replay-58a1c10d`

---

# Delta Fix Review (Round 3): `R12-OWNER-INSTALL-REPLAY` (`58a1c10d0c072911b93a259113092c1e6f05e98d`)

Role: adversarial round-3 delta `fix-review` (`dev/governance/roles/fix-review.md`).
Target ref: `refs/heads/handoff/r12-owner-install-replay`
Body ref: `refs/heads/handoff-body/r12-owner-install-replay` (`bd55953f7fcabee34220d293181d2ea42eb453bf`)
Pinned head SHA: `58a1c10d0c072911b93a259113092c1e6f05e98d`
Base (`origin/main`): `d8f38327b87267b91f14ac81d5583ce166e986e0` (`v11.3.1`)
Prior verdict: `refs/heads/probe/pre-owner-install-replay-2c66c285-local` (`6dac454c`), which verified both Round 1 blocking findings resolved at `2c66c285b6f67ec67b465182f107980aa577986d` and blocked only on `head-moved` to `58a1c10d0c`.
Verdict return ref: `refs/heads/probe/pre-owner-install-replay-58a1c10d-local` (override any generic fixer return ref; orphan commit containing `verdict.md` and `ev/HEAD.txt`).

Check out a FULL detached checkout (`--no-tags`, never shallow) at `58a1c10d0c072911b93a259113092c1e6f05e98d`.

## Delta scope (`2c66c285b6..58a1c10d0c`, 1 file: `tools/replay/install_replay.py`, +19/-6)

Verify independently on Linux:
1. Confirm `git diff 2c66c285b6f67ec67b465182f107980aa577986d..58a1c10d0c072911b93a259113092c1e6f05e98d` touches ONLY `tools/replay/install_replay.py`, and confirm `git ls-remote origin refs/heads/handoff/r12-owner-install-replay` is still `58a1c10d0c072911b93a259113092c1e6f05e98d` right before pushing the verdict.
2. Verify `_entry_config(doc)` in `proved_row` and `bundle_row`:
   - Malformed entries (`entry` missing / non-dict, `data` missing / non-dict, `options` non-dict) refuse cleanly with `NOT RUN: settings not read: entry is missing or malformed` BEFORE `run_row`.
   - Empty `data` / `options` refuses cleanly with `entry holds no stored settings`.
   - Valid `data` + `options` (and `options=None`) still passes.
3. Run:
   - `python3 -I tools/replay/install_replay.py --self-test`
   - `python3 tests/class_ratchet.py` (confirm zero `N-silent-zero` regressions)
   - `git merge-tree --write-tree origin/main HEAD` (must exit `0`)
   - `python3 -I tools/audit/seat/ref_privacy.py guard --ref HEAD --commits HEAD --over origin/main --strict` (plus body check on `bd55953f7fcabee34220d293181d2ea42eb453bf`)
   - Confirm zero diff vs `origin/main` on `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`.

## Output requirements

- Orphan commit pushed to `refs/heads/probe/pre-owner-install-replay-58a1c10d-local` containing:
  - `ev/HEAD.txt` holding exact `58a1c10d0c072911b93a259113092c1e6f05e98d` (no case-colliding `ev/` files).
  - `verdict.md` whose line 1 is exact:
    `Fix review: merge 58a1c10d0c072911b93a259113092c1e6f05e98d`
    or:
    `Fix review: blocked 58a1c10d0c072911b93a259113092c1e6f05e98d <reason>`
- Every finding item (notes included) MUST carry `Carry: <group>`, `Carry: #<issue>`, or `Carry: dismissed: <reason of 2+ words>` (`Carry: none` refused).
