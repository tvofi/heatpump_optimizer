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
HPO_SEAT_KEY: role=fixer group=audit-r12-reverify-r12v-d11-2 model=pro
- Role/Topic: `fixer` / `audit-r12-reverify-r12v-d11-2`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- Expected return ref(s): `refs/heads/handoff/audit-r12-reverify-r12v-d11-2`, `refs/heads/handoff-body/audit-r12-reverify-r12v-d11-2`

---

# Round 12 Intake Re-verification: `R12V-D11-2` (26 findings)

Re-verify every r12pre intake finding listed below by running its own harness against the clean, unplanted Round 12 baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (owner ruling 2(a)).

## Setup & Return Protocol
1. Fetch the baseline (always `--no-tags`): `git fetch origin --no-tags 3b7bae2f984dbdc4b29666e326816db30af4c2ce`.
2. Create a clean detached worktree at `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (do NOT edit production code, tests, or baseline files).
3. Fetch harness source refs (`--no-tags`): `git fetch origin --no-tags refs/heads/handoff-body/t refs/heads/handoff/t refs/heads/r12pre/find/D11-k2 refs/heads/r12pre/find/D11-k3 refs/heads/prework/r12/4645`.
   Extract any harness scripts referenced via `<ref ...>` (or missing from the baseline checkout) from the fetched ref into a temporary scratch directory outside the repo worktree. Treat any `prework/r12/<n>` ref's `PREWORK.md` strictly as a lead, NEVER as the R12 baseline reading.
4. Run each issue's harness (replacing `<HOME>/wt` with your detached baseline worktree path and `<ref ...>` with the extracted ref directory) using `PYTHONPATH=tests/hastub` (and `tools/audit/seat/seat_venv.sh` if the interpreter lacks pins).
   Run perturbation / `--null` controls when listed so you distinguish real open defects from broken/stale harnesses.
5. Classify every row into exactly one status:
   - `STILL_OPEN`: harness reproduced the finding at baseline `3b7bae2f98` with a measured number.
   - `FIXED`: harness ran cleanly at baseline `3b7bae2f98` and showed the defect is gone (include measured number).
   - `HARNESS_BROKEN`: harness failed to import/run or its ref/script was missing/incompatible (include exact error line).
6. Write TWO files (orphan commit, ZERO host-absolute paths, ZERO private entity IDs, ZERO `Co-Authored-By` trailers):
   - `REVERIFY-REPORT.json`: JSON object `{"seat": "R12V-D11-2", "baseline": "3b7bae2f984dbdc4b29666e326816db30af4c2ce", "counts": {"STILL_OPEN": N, "FIXED": N, "HARNESS_BROKEN": N}, "results": [{"issue": int, "dimension": str, "severity": str, "finding_ids": str, "status": str, "command": str, "exit_code": int, "measurement": str, "perturbation": str, "notes": str}]}`.
   - `REVERIFY-REPORT.md`: summary counts + compact Markdown table covering all 26 issues with verbatim key measurements.
7. Push the orphan commit holding `REVERIFY-REPORT.json` and `REVERIFY-REPORT.md` to `refs/heads/handoff/audit-r12-reverify-r12v-d11-2`.
8. Push a concise `BODY.md` (seat, baseline, counts) to `refs/heads/handoff-body/audit-r12-reverify-r12v-d11-2`.
9. Remove your detached worktree and temp extracted harness directory (`WT_EXISTS=no`).

## Findings to Re-verify (26 rows)

| #issue | sev | finding_ids | prework | harness_source | harness |
|---|---|---|---|---|---|
| #4621 | medium | D11-k3-7 |  | refs/heads/r12pre/find/D11-k3 | `PYTHONPATH=tests/hastub python3 $SCRATCH/out/C1/h/fold_refusals.py ; enumerator: for n in 448 451 457 466 468 471 473 489 501 504 534 545 548 564; do python3 $SCRATCH/out/C1/mutline.py tools/audit/fold_ledger.py $n 'raise SystemExit(' 'print(' -- python3 tools/audit/fold_ledger.py --self-test; done` |
| #4622 | medium | D11-k3-10 |  | refs/heads/r12pre/find/D11-k3 | `bash $SCRATCH/out/C1/h/dispatch_unread.sh   (run from tree root: payload citing PROMPT.md at a commit the temp repo lacks, --mode subagent)` |
| #4623 | medium | D11-k3-11 |  | refs/heads/r12pre/find/D11-k3 | `bash $SCRATCH/out/C1/h/compact_missing.sh   (from tree root: state dir with no corpus.txt, skips set as the self-test sets them)` |
| #4624 | medium | D11-k3-12 |  | refs/heads/r12pre/find/D11-k3 | `PYTHONPATH=tests/hastub python3 $SCRATCH/out/C1/h/pause_unread.py` |
| #4625 | medium | D11-k3-13 |  | refs/heads/r12pre/find/D11-k3 | `PYTHONPATH=tests/hastub python3 $SCRATCH/out/C1/h/probe_dispatch.py ; enumerator: F=tools/audit/seat/ci_probe.py; for n in $(grep -n 'raise Refuse(' $F \| awk -F: '$1<400{print $1}'); do python3 $SCRATCH/out/C1/mutline.py $F $n 'raise Refuse(' 'print(' -- python3 $F --self-test; done` |
| #4626 | medium | D11-k3-14 |  | refs/heads/handoff-body/t refs/heads/handoff/t refs/heads/r12pre/find/D11-k3 | `PYTHONPATH=tests/hastub python3 $SCRATCH/out/C1/h/agy_roles.py ; enumerator: F=tools/audit/seat/agy_cloud_dispatch.py; for n in 139 148 154 163 172 174 183 194 206 303 374 455 482 486 512; do python3 $SCRATCH/out/C1/mutline.py $F $n 'raise SystemExit(' 'print(' -- python3 $F --self-test; done` |
| #4627 | medium | D11-k3-15 |  | refs/heads/r12pre/find/D11-k3 | `mkdir -p /tmp/tl && printf '# T\n\nA sentence here.\n' > /tmp/tl/a.md && printf 'unit\tline\tkind\tcommand\tresult\tverdict\ttruth\na.md#5d48a79a3e\t0\tno-claim\t\t\t-\t\n' > /tmp/tl/l.tsv && (cd /tmp/tl && python3 -I $OLDPWD/tools/audit/text_ledger.py --plant --dim D5 check l.tsv a.md; echo rc=$?); python3 -I tools/audit/text_ledger.py --self-test \| tail -1` |
| #4628 | medium | D11-k3-16 |  | refs/heads/r12pre/find/D11-k3 | `python3 -c "import json;s={'ref':'a'*40,'instrument':'1'*40,'structure':{'m':1},'tripwires':{},'behaviour':{},'mutation':{'rate':0.5},'coupling':{'cochange_per_100':1}};json.dump(s,open('/tmp/fork.json','w'));s['instrument']='2'*40;json.dump(s,open('/tmp/stamp.json','w'))"; PYTHONPATH=tests/hastub python3 -I tools/audit/seat/plan_audit.py compare --fork /tmp/fork.json --stamp /tmp/stamp.json; echo rc=$?; PYTHONPATH=tests/hastub python3 tools/audit/seat/plan_audit.py --self-test \| tail -1` |
| #4629 | medium | D11-k3-17 |  | refs/heads/r12pre/find/D11-k3 | `bash tools/audit/worktree_gc.sh --self-test \| tail -1` |
| #4630 | low | D11-k3-18 |  | refs/heads/r12pre/find/D11-k3 | `python3 tools/audit/seat/r10_roster_sync_mutants.py \| grep -c 'rc=ERR'; echo exit=${PIPESTATUS[0]}; python3 tools/audit/seat/r10_disinfection_setpoint_mutants.py 2>&1 \| tail -1` |
| #4631 | low | D11-k3-19 |  | refs/heads/r12pre/find/D11-k3 | `PYTHONPATH=tests/hastub python3 tools/audit/seat/scorecard.py --self-test \| tail -1` |
| #4632 | low | D11-k3-21 |  | refs/heads/r12pre/find/D11-k3 | `PYTHONPATH=tests/hastub:custom_components:tests python3 tests/harness_headers.py` |
| #4633 | medium | D11-k3-22 |  | refs/heads/r12pre/find/D11-k3 | `python3 -I tools/audit/fold_ledger.py check; echo rc=$?` |
| #4634 | low | D11-k3-23 |  | refs/heads/r12pre/find/D11-k3 | `python3 sweep.py <tree> <list> out.jsonl   # this seat's sweep (out/D1/sweep.py): prints 'py numeric-importing: N; pin before import: M' and 'h_all', 'result' counts` |
| #4635 | medium | D11-k3-24 |  | refs/heads/r12pre/find/D11-k3 | `timeout 20 python3 dev/audit/harnesses/r11_comments_ratchet_mutants.py; git status --short -- tests/comment_ratchet.py ;; timeout 20 python3 dev/audit/harnesses/r11_comments_ratchet_mutants.py` |
| #4636 | low | D11-k3-25 |  | refs/heads/r12pre/find/D11-k3 | `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r10_hotfix_train_policy_mandate_mutants.py [SELECTOR]; echo rc=$?` |
| #4637 | medium | D11-k3-26 |  | refs/heads/r12pre/find/D11-k3 | `bash $SCRATCH/out/D2/h/rca_shape_plant.sh <private worktree at 20d2f3a9>  (sweep: python3 -I $SCRATCH/out/D2/h/rca_shape.py . ; register seams: python3 -I $SCRATCH/out/D2/h/rca_register.py .)` |
| #4638 | medium | D11-k3-27 |  | refs/heads/r12pre/find/D11-k3 | `python3 -I dev/audit/rca/inherited_red.py --self-test; python3 -I tools/audit/seat/selftest_wiring.py --check; python3 -I tools/audit/seat/beatd.py --self-test  (seam enumerator: for f in $(git ls-files 'dev/**.py' 'dev/**.sh' \| grep -v ^dev/audit/rounds/); do grep -q -- --self-test $f && git grep -lF $f -- tools .github \| grep -v '\.md$' ; done)` |
| #4639 | low | D11-k3-28 |  | refs/heads/r12pre/find/D11-k3 | `python3 -I tools/audit/check_scopes.py --repo .` |
| #4640 | medium | D11-k3-29 |  | refs/heads/r12pre/find/D11-k3 | `bash $MYDIR/bin/movers_probe.sh . ; bash $MYDIR/bin/wrap_probe.sh . ; bash .claude/hooks/pre-bash.sh --self-test \| tail -1` |
| #4641 | medium | D11-k3-30 |  | refs/heads/r12pre/find/D11-k3 | `bash $MYDIR/bin/shallow_probe.sh .claude/hooks/session-start.sh ; bash .claude/hooks/session-start.sh --self-test \| tail -1` |
| #4642 | low | D11-k3-31 |  | refs/heads/r12pre/find/D11-k3 | `git update-ref refs/remotes/origin/main HEAD (private clone only, so the branch diff is empty); bash $MYDIR/bin/stop_probe2.sh . AGENTS.md .claude/hooks/stop-selfcheck.sh ; bash $MYDIR/bin/stop_probe2.sh . CLAUDE.md .claude/hooks/stop-selfcheck.sh` |
| #4643 | low | D11-k3-32 |  | refs/heads/r12pre/find/D11-k3 | `bash $MYDIR/bin/gen_probe.sh . ; bash .claude/hooks/pre-edit.sh --self-test \| tail -1` |
| #4644 | medium | D11-k3-33 |  | refs/heads/r12pre/find/D11-k3 | `node $MYDIR/bin/stamp_gate_probe.mjs .claude/workflows/web-stamp.js` |
| #4645 | critical | D11-k2-7,D11-k2-10,D11-k3-9,D11-k3-8 | prework/r12/4645 | refs/heads/r12pre/find/D11-k2 refs/heads/r12pre/find/D11-k3 | `python3 dev/audit/rounds/round12/D11/s2/accountability.py ;; python3 dev/audit/rounds/round12/D11/s2/conformance.py ;; PYTHONPATH=tests/hastub python3 $SCRATCH/out/C1/h/admin_merge.py   (stubbed gh/git; arm 1) ;; PYTHONPATH=tests/hastub python3 $SCRATCH/out/C1/h/admin_merge.py ; enumerator: F=tools/audit/seat/agy_cloud_admin_merge.py; for n in $(grep -n 'raise SystemExit(' $F \| awk -F: '$1<300{print $1}'); do python3 $SCRATCH/out/C1/mutline.py $F $n 'raise SystemExit(' 'print(' -- python3 $F --self-test; done` |
| #4646 | medium | D11-k2-5 |  | refs/heads/r12pre/find/D11-k2 | `python3 dev/audit/rounds/round12/D11/s2/mandate_selfgrant.py` |
