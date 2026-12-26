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
HPO_SEAT_KEY: role=fixer group=review-r12-owner-install-replay-2c66c285 model=pro
- Role/Topic: `fixer` / `review-r12-owner-install-replay-2c66c285`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `2c66c285b6f67ec67b465182f107980aa577986d`
- Expected return ref(s): `refs/heads/handoff/review-r12-owner-install-replay-2c66c285`, `refs/heads/handoff-body/review-r12-owner-install-replay-2c66c285`

---

# Delta Fix Review (Round 2): `R12-OWNER-INSTALL-REPLAY` (`2c66c285b6f67ec67b465182f107980aa577986d`)

Role: adversarial round-2 delta `fix-review` (`dev/governance/roles/fix-review.md`).
Target ref: `refs/heads/handoff/r12-owner-install-replay`
Body ref: `refs/heads/handoff-body/r12-owner-install-replay` (`f4ed0bef19545835540b5060c2310203ac990aec`)
Pinned head SHA: `2c66c285b6f67ec67b465182f107980aa577986d`
Base (`origin/main`): `d8f38327b87267b91f14ac81d5583ce166e986e0` (`v11.3.1`)
Prior verdict: `refs/heads/probe/pre-owner-install-replay-9d7b2d4c-local` (`e67639c3`, blocked on bundle settings proof and `issue-4242` duty mode).
Verdict return ref: `refs/heads/probe/pre-owner-install-replay-2c66c285-local` (orphan commit containing `verdict.md`).

Check out a detached FULL checkout (`--no-tags`, never shallow) at `2c66c285b6f67ec67b465182f107980aa577986d`.

Verify independently on Linux:
1. **Block 1 (bundle settings proof)**: `replay_all` / bundle path now runs the same `settings_proof_from` proof as `described_row`. Independently test with planted bundles built from `synthesize`:
   - valid config -> accepted
   - wrapped under `options` inside entry data -> refused (NOT silently solved as default house!)
   - misspelt key (`pv_peek_kw`) -> refused
2. **Block 2 (`issue-4242` configuration)**: verify `dev/audit/config/bundles.json` holds `issue-4242` with `pump_duty_mode: control` (and matching switch/mode select if specified), no longer producing identical figures to `issue-4239`.
3. **Prior notes 3–8** (check whether fixed or still open; report non-blocking status): default baseline via `git tag --merged HEAD`, self-test mutants, `issue-3225` buffer probe, `_doc` disclaimer on synthesized values, unknown `--install` exit code, `tests/entities.py` closure for `bundles.json`.
4. Run:
   - `git merge-tree --write-tree origin/main HEAD` (must exit `0`)
   - `python3 -I tools/replay/install_replay.py --self-test`
   - `python3 -I tools/audit/seat/ref_privacy.py` (zero host paths or local usernames in commits, `BODY.md`, or `verdict.md`)
   - Confirm zero diff vs `origin/main` on `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, and `tests/golden/card_claimed_drift.txt`.

Output requirements:
- Line 1 of `verdict.md` must be exact:
  `Fix review: merge 2c66c285b6f67ec67b465182f107980aa577986d`
  or:
  `Fix review: blocked 2c66c285b6f67ec67b465182f107980aa577986d <reason>`
- Push orphan commit with `verdict.md` to `refs/heads/probe/pre-owner-install-replay-2c66c285-local`.
