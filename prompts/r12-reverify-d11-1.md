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
HPO_SEAT_KEY: role=fixer group=audit-r12-reverify-r12v-d11-1 model=pro
- Role/Topic: `fixer` / `audit-r12-reverify-r12v-d11-1`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- Expected return ref(s): `refs/heads/handoff/audit-r12-reverify-r12v-d11-1`, `refs/heads/handoff-body/audit-r12-reverify-r12v-d11-1`

---

# Round 12 Intake Re-verification: `R12V-D11-1` (26 findings)

Re-verify every r12pre intake finding listed below by running its own harness against the clean, unplanted Round 12 baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (owner ruling 2(a)).

## Setup & Return Protocol
1. Fetch the baseline (always `--no-tags`): `git fetch origin --no-tags 3b7bae2f984dbdc4b29666e326816db30af4c2ce`.
2. Create a clean detached worktree at `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (do NOT edit production code, tests, or baseline files).
3. Fetch harness source refs (`--no-tags`): `git fetch origin --no-tags refs/heads/r12pre/find/D11-k1 refs/heads/r12pre/find/D11-k2 refs/heads/r12pre/find/D11-k3 refs/heads/verdict/ refs/heads/prework/r12/4595 refs/heads/prework/r12/4596 refs/heads/prework/r12/4598`.
   Extract any harness scripts referenced via `<ref ...>` (or missing from the baseline checkout) from the fetched ref into a temporary scratch directory outside the repo worktree. Treat any `prework/r12/<n>` ref's `PREWORK.md` strictly as a lead, NEVER as the R12 baseline reading.
4. Run each issue's harness (replacing `<HOME>/wt` with your detached baseline worktree path and `<ref ...>` with the extracted ref directory) using `PYTHONPATH=tests/hastub` (and `tools/audit/seat/seat_venv.sh` if the interpreter lacks pins).
   Run perturbation / `--null` controls when listed so you distinguish real open defects from broken/stale harnesses.
5. Classify every row into exactly one status:
   - `STILL_OPEN`: harness reproduced the finding at baseline `3b7bae2f98` with a measured number.
   - `FIXED`: harness ran cleanly at baseline `3b7bae2f98` and showed the defect is gone (include measured number).
   - `HARNESS_BROKEN`: harness failed to import/run or its ref/script was missing/incompatible (include exact error line).
6. Write TWO files (orphan commit, ZERO host-absolute paths, ZERO private entity IDs, ZERO `Co-Authored-By` trailers):
   - `REVERIFY-REPORT.json`: JSON object `{"seat": "R12V-D11-1", "baseline": "3b7bae2f984dbdc4b29666e326816db30af4c2ce", "counts": {"STILL_OPEN": N, "FIXED": N, "HARNESS_BROKEN": N}, "results": [{"issue": int, "dimension": str, "severity": str, "finding_ids": str, "status": str, "command": str, "exit_code": int, "measurement": str, "perturbation": str, "notes": str}]}`.
   - `REVERIFY-REPORT.md`: summary counts + compact Markdown table covering all 26 issues with verbatim key measurements.
7. Push the orphan commit holding `REVERIFY-REPORT.json` and `REVERIFY-REPORT.md` to `refs/heads/handoff/audit-r12-reverify-r12v-d11-1`.
8. Push a concise `BODY.md` (seat, baseline, counts) to `refs/heads/handoff-body/audit-r12-reverify-r12v-d11-1`.
9. Remove your detached worktree and temp extracted harness directory (`WT_EXISTS=no`).

## Findings to Re-verify (26 rows)

| #issue | sev | finding_ids | prework | harness_source | harness |
|---|---|---|---|---|---|
| #4595 | high | D11-k1-3,D11-k3-1,D11-k1-1 | prework/r12/4595 | refs/heads/r12pre/find/D11-k1 refs/heads/r12pre/find/D11-k3 | `python3 -I $SCRATCH/harness/G2_3.py   (from tree root; also a variant over every tracked file named in CLAUDE.md's 'Where the policy is' section gives one policy file unowned: dev/governance/roles/COMMON.md, the other unowned names being README.md, HANDOVER.md, RULINGS.md which CLAUDE.md itself excepts, and tests/entities.py, a tool) ;; python3 -I $SCRATCH/out/AE/harness/policy_owner_gap.py [CODEOWNERS path]   # from the tree root ;; bash $SCRATCH/harness/G1_1.sh   (run from the tree root with PYTHONPATH=tests/hastub and TMPDIR set; works on a throwaway clone; drives tools/policy/budget_raise_gate.py on two commits plus tests/structure.py and codeowners_gap.covered)` |
| #4596 | high | D11-k2-11 | prework/r12/4596 | refs/heads/r12pre/find/D11-k2 refs/heads/verdict/ | `python3 dev/audit/rounds/round12/D11/s2/conformance.py` |
| #4597 | medium | D11-k2-6 |  | refs/heads/r12pre/find/D11-k2 | `python3 dev/audit/rounds/round12/D11/s2/accountability.py` |
| #4598 | high | D11-k3-20 | prework/r12/4598 | refs/heads/r12pre/find/D11-k3 | `python3 -I tools/audit/seat/tmp_paths.py --check   # after planting STATE = "/private/tmp/audit-7/x" in a committed dev/audit/harnesses file; enumerate the unscanned hits: sed -i 's\|"tools", "tests", ".claude"\]\|"tools", "tests", ".claude", "dev/audit/harnesses"]\|' tools/audit/seat/tmp_paths.py && python3 -I tools/audit/seat/tmp_paths.py --check` |
| #4599 | medium | D11-k2-13,D11-k2-15 |  | refs/heads/r12pre/find/D11-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/dup_clusters.py --finding F1 ;; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/dup_clusters.py --finding F3` |
| #4600 | low | D11-k2-16,D11-k2-17,D11-k2-18,D11-k2-19,D11-k2-20,D11-k2-21 |  | refs/heads/r12pre/find/D11-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/dup_clusters.py --finding F4 ;; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/dup_clusters.py --finding F5 ;; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/dup_clusters.py --finding F6 ;; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/dup_clusters.py --finding F7 ;; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/dup_clusters.py --finding F8 ;; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/dup_clusters.py --finding F9` |
| #4601 | low | D11-k2-22 |  | refs/heads/r12pre/find/D11-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/dup_clusters.py --finding F10` |
| #4602 | low | D11-k2-14,D11-k2-27 |  | refs/heads/r12pre/find/D11-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/dup_clusters.py --finding F2 ;; python3 dev/audit/rounds/round12/D11/s2/decision_status.py` |
| #4603 | low | D11-k2-23 |  | refs/heads/r12pre/find/D11-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/dup_clusters.py --finding RF1` |
| #4604 | medium | D11-k2-12 |  | refs/heads/r12pre/find/D11-k2 | `python3 dev/audit/rounds/round12/D11/s2/conformance.py` |
| #4605 | medium | D11-k2-25 |  | refs/heads/r12pre/find/D11-k2 | `python3 dev/audit/rounds/round12/D11/s2/recurrence_rca.py` |
| #4606 | low | D11-k2-26 |  | refs/heads/r12pre/find/D11-k2 | `python3 dev/audit/rounds/round12/D11/s2/recurrence_rca.py` |
| #4607 | low | D11-k2-29 |  | refs/heads/r12pre/find/D11-k2 | `python3 dev/audit/rounds/round12/D11/s2/trap_liveness.py` |
| #4608 | low | D11-k2-1 |  | refs/heads/r12pre/find/D11-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/scorecard_checks.py --check Token-Permissions -v` |
| #4609 | low | D11-k2-2 |  | refs/heads/r12pre/find/D11-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/scorecard_checks.py --check Code-Review -v` |
| #4610 | low | D11-k2-3,D11-k2-8 |  | refs/heads/r12pre/find/D11-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/scorecard_checks.py --check Signed-Releases -v ;; python3 dev/audit/rounds/round12/D11/s2/slsa_asset.py` |
| #4611 | low | D11-k2-4 |  | refs/heads/r12pre/find/D11-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/scorecard_checks.py --check Branch-Protection -v` |
| #4612 | medium | D11-k1-2 |  | refs/heads/r12pre/find/D11-k1 | `bash $SCRATCH/harness/G1_3.sh $SCRATCH   (run from the tree root; a fake  ;;  on PATH serves the saved live rulesets and a branch-rules view built from them; drives counts.mjs liveRequiredContexts + requiredContextsDrift; no network)` |
| #4613 | medium | D11-k1-4,D11-k3-2,D11-k3-3,D11-k3-4 |  | refs/heads/r12pre/find/D11-k1 refs/heads/r12pre/find/D11-k3 | `node $SCRATCH/harness/G2_2.mjs (class->mutant map); node $SCRATCH/harness/G2_9.mjs (pin+check removal vs lane arm); node $SCRATCH/harness/G2_1.mjs none checkCitations checkNoGh checkSunset (hand-emptied arms); bash $SCRATCH/harness/G2_10.sh (full lane with one pin deleted) -- all from tree root ;; policy_lint.mjs --list ;;  is capped at 999./' dev/governance/roles/judge.md; node tools/policy/policy_lint.mjs; python3 -c "s=open('tools/policy/policy_lint.mjs').read();o='  return [...checkCitations(rel, text), ...checkCounts(rel, text, derived), ...checkNoGh(rel, text)]\n}\n\nfunction lintFileGuarded';assert s.count(o)==1;open('tools/policy/.policy_lint.hand-lintfile.mjs','w').write(s.replace(o,'  return [...checkCitations(rel, text)]\n}\n\nfunction lintFileGuarded'))"; node tools/policy/.policy_lint.hand-lintfile.mjs ;;  is capped at 999./' dev/governance/roles/judge.md; node tools/policy/policy_lint.mjs; python3 -c "s=open('tools/policy/policy_lint.mjs').read();o='    if (!recorded.has(k)) {\n      out.push(...group)\n      continue\n';assert s.count(o)==1;open('tools/policy/.policy_lint.hand-akb2.mjs','w').write(s.replace(o,'    if (!recorded.has(k)) {\n      continue\n'))"; node tools/policy/.policy_lint.hand-akb2.mjs ;; cd <tree copy>; node $MYDIR/h/replace_drive.mjs $PWD nogh_lossy $MYDIR/mut/nogh_lossy.old $MYDIR/mut/nogh_lossy.new; node $MYDIR/h/replace_drive.mjs $PWD nogh_general $MYDIR/mut/nogh_general.old $MYDIR/mut/nogh_general.new` |
| #4614 | medium | D11-k3-5 |  | refs/heads/r12pre/find/D11-k3 | `./' dev/governance/roles/judge.md; node tools/policy/policy_lint.mjs; node tools/policy/policy_lint.mjs --record-known-bad; node tools/policy/policy_lint.mjs; git commit -qam plant; python3 -I tools/policy/budget_raise_gate.py --base HEAD~1 --head HEAD --pr 1` |
| #4615 | medium | D11-k1-5 |  | refs/heads/r12pre/find/D11-k1 | `MODE=null bash $SCRATCH/harness/G3_1.sh; MODE=mutant bash $SCRATCH/harness/G3_1.sh   # from a baseline tree root; throwaway worktree, two plants committed locally, nothing pushed` |
| #4616 | low | D11-k1-6 |  | refs/heads/r12pre/find/D11-k1 | `for m in null mutant control; do MODE=$m bash $SCRATCH/harness/G3_2.sh; done   # from a baseline tree root` |
| #4617 | medium | D11-k1-7 |  | refs/heads/r12pre/find/D11-k1 | `PYTHONPATH=tests/hastub python3 $SCRATCH/harness/G4_1b.py   (single site: bash $SCRATCH/harness/G4_1.sh)` |
| #4618 | low | D11-k1-8,D11-k1-9 |  | refs/heads/r12pre/find/D11-k1 | `bash $SCRATCH/harness/G4_2.sh ;; PYTHONPATH=tests/hastub python3 $SCRATCH/harness/G4_3.py tools/pr/approve_held_runs.sh tools/pr/app_comment.sh` |
| #4619 | low | D11-k1-10 |  | refs/heads/r12pre/find/D11-k1 | `bash $SCRATCH/harness/G4_4.sh` |
| #4620 | medium | D11-k3-6 |  | refs/heads/r12pre/find/D11-k3 | `PYTHONPATH=tests/hastub python3 $SCRATCH/out/C1/h/gate_missing.py   (copy at scratchpad $SCRATCH/out/C1/h/gate_missing.py; stubs vector_at so the head lacks hub_solve_writes)` |
