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
HPO_SEAT_KEY: role=fixer group=r12-decouple-envmatrix-delivery model=pro
- Role/Topic: `fixer` / `r12-decouple-envmatrix-delivery`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-decouple-envmatrix-delivery`, `refs/heads/handoff-body/r12-decouple-envmatrix-delivery`

---

You are a Round 12 fixer (low priority) decoupling `governance / env-matrix`'s `since-ref` check from missing `dev/programme/delivery/<N>.md` rows on `origin/main` so a non-required delivery-row red cannot fail required `governance / env-matrix` / `gate`.

Context:
- On `origin/main` (`89df4c1b29`), `governance / env-matrix` (`tools/policy/policy_lint_envmatrix.mjs`) ran its `since-ref` arm:
  `since-ref / a ref that DOES resolve over an empty window still measures, unmarked -- rc=1 (want 0) marker=false; 4 ERROR line(s), first: ERROR [record] dev/programme/plan-2026-09-open-issues.md: no disposition in the plan of record or the living handover for merged pull request #4802`
- Even though `governance / record` and `governance / delivery-status` are non-required checks, `policy_lint_envmatrix.mjs`'s `since-ref` arm failed the required `governance / env-matrix` check (and thus `gate`) whenever any recent merge lacked a delivery row on `origin/main`.

Task:
1. Fetch `origin/main` and inspect `tools/policy/policy_lint_envmatrix.mjs` (and its tests) in a dedicated worktree branched from `origin/main`.
2. Design the smallest, cleanest, sound fix that preserves the `since-ref` contract (verifying a resolved empty window still measures unmarked rather than claiming unmeasurable/skipped) WITHOUT failing `env-matrix` merely because `origin/main` is between `record/autofix` batches — e.g. seeding a temp repo fixture or testing the empty-window behaviour in isolation from unrelated missing `dev/programme/delivery/*.md` rows on live `main`. Do NOT weaken the `record` check itself (`policy_lint.mjs --record` must still catch missing rows on `governance / record`!).
3. Add a mutation/negative-control proof confirming that breaking the `since-ref` empty-window behaviour still fails `env-matrix`, while missing delivery rows on `origin/main` do not.
4. Run `node tools/policy/policy_lint_envmatrix.mjs` (or its self-test), `node tools/policy/policy_lint.mjs`, and `tests/structure.py`.
5. Push to `refs/heads/handoff/r12-decouple-envmatrix-delivery` and complete `BODY.md` to `refs/heads/handoff-body/r12-decouple-envmatrix-delivery`. Never touch `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or include literal host home paths.
