Fix review: merge 4029515d900ba9b5af5f6c93327176eaf536461c

bus-nonce: ab956612542421bc6b41d41c84aefb88
pending-ci: gate

Round 1 (first review; no `--reviewed-head`). Measurement-only PR: every changed path is under `dev/audit/rounds/round11/D3/judge-retake/` plus the PR's own `dev/programme/delivery/3976.md`; no production, test, budget, closure, golden or claim file is touched.

## Evidence

- RESULT head_reviewed=4029515d900ba9b5af5f6c93327176eaf536461c (`ev/HEAD.txt`); the body's head line names the same SHA.
- RESULT merge_tree_rc=0: `git merge-tree --write-tree origin/main <head>` exits 0, no conflict (`ev/merge-tree.txt`).
- RESULT version_manifest_notes_golden_untouched=1: three-dot diff over `VERSION custom_components/ RELEASE_NOTES.md tests/golden` is empty (`ev/untouched.txt`); with no claim file touched and no fixture moved, step 4 has nothing to compare.
- RESULT mutation_proof=n/a: the diff writes no production line, so step 1 has no mutant to plant; the body says the same.
- RESULT gate_scope: `tests/closure.py select --diff <merge-base> --workdir <fresh dir>` prints `MODE: SCOPED -- 0 script(s) run, 36 scoped out.` (`ev/closure-select.txt`), as the body says. (A first run of mine that passed the checkout itself as `--workdir` printed `MODE: FULL` because it read its own `scope.*` outputs as changes; that was my mistake, not the PR's.)
- RESULT gate_verdicts: across the 33 `gates/<key>.json` named by `gate/keys.txt`, 33 are `SURVIVED`, gate_rc 0, summary `ALL TEST SCRIPTS PASSED`, baseline 92d38ecb, no failed script; each `.log.gz` decompresses and contains `ALL TEST SCRIPTS PASSED` (`ev/figures.txt`).
- RESULT key_rule_rederived: the rule "first verified or weakened verdict per (file, gap_kind) in JUDGE.json order", run by me over `wave-judge/JUDGE.json` at a826f55f8c (426 verdicts: 393 verified, 8 weakened, 22 merged, 3 unreproduced), returns 32 strata, identical key for key to `keys.tsv`; `db9b59ec36304943` is `merged`, coordinator.py:10331 boundary, as the body says (`ev/keys-rederive.txt`).
- RESULT mutant_records_match_judge: every gate record's mutant file:line and old->new equal the JUDGE.json site and patch (0 mismatches), and the 34 mutant `old` lines (33 keys + control) equal the baseline 92d38ecb file at that line (`ev/mutant-sites.txt`); `gate/retake.py` refuses a mismatched `old` line before editing.
- RESULT null_green: `gates/null.json` gate_rc 0, `ALL TEST SCRIPTS PASSED`, wall 3716.0 s, load1 0.82 to 0.92; `gate/null.json` (seat B) gate_rc 0, wall 3005.8 s; `null-overlay-red/null.json` gate_rc 1, `tests/harness_headers.py` 1 failing check, as RESULT.md says.
- RESULT positive_control: `control/8e82d7a0b3617003.json` KILLED, gate_rc 1, killed_by features.py and harness_headers.py (6 fail lines; the log prints `6 of 115 HARNESS HEADER CHECKS FAILED`). Main's `s1/state/gates/8e82d7a0b3617003.json` reads KILLED by features.py alone, and main's `s1/state/gates/null.json` fails 5 scripts with harness_headers.py at 4, matching RESULT.md.
- RESULT sysid_probes_rerun: I re-ran the three probes on this box (x86_64, `OPENBLAS_CORETYPE=Haswell`, BLAS threads 1) from the baseline with `s1/wave/D3-g35` from `handoff/audit-r11-verify-D3W`; probe sha1s 81c55fdc72, 5807f79bfc, 4586c6d41a and common 69c3f882de match RESULT.md. Each printed cases=30 differing_cases=1 with the body's hunt inputs (0.01000000000032415; key_tapped_tau=200.0; 1.3920022034486481); RESULT lines equal the PR's `sysid/*.out` except `load1` (`ev/probes-rerun.txt`, `ev/probe_*.out`).
- RESULT arm64_column: `wave-judge/rerun/<key>.json` at a826f55f8c prints differing_cases=0 for all three, cases 29/30/29, hunt_hit 0, d661d68f key_tapped_tau=200.00000000000887, matching the table.
- RESULT raw_log_count=36: 33 gate logs + 2 nulls + 1 control `.log.gz` are present. The figure "582960 of 584525 added lines" was taken on uncompressed logs that were removed; I did not re-derive it (they were replaced by the gz files this head carries).
- RESULT instruments: `gate/retake.py` and `gate/chain.sh` are the fixer seat's own drivers (seat B), not the finder's; they reproduce the wave's `s1/fullgate.py` command, and `retake.py` refuses a red null and a mismatched mutant line. No finder harness is named (packet: none); the PR is the judge's re-take, measured with the wave's command.
- RESULT red_checks: none of the owed-reds set (`ev/owed-reds.txt`) is red at this head; the body's `## Red checks: none` stands.
- RESULT ci: classify printed `WAIT 4029515d900ba9b5af5f6c93327176eaf536461c pending: gate red: none` on every poll from 01:47 to 02:16Z (`ev/classify-polls.txt`); no red at this head, so the verdict returns with `pending-ci: gate`.

## Findings

- Note: carry-missing: the three sysid per-architecture findings (64f3ef1feaaf7bc9, d661d68f54982097, 4da9d281d4714565) and their precondition (the hit lands on x86_64 OpenBLAS-Haswell, not arm64, so a pin must be shown killing on CI's runner class) are not in R11-D3-PINS-sysid's brief on `handoff/audit-r11-roster` at 576124696c, nor in #3921's body; they are only in this PR's body and RESULT.md. The R11-D3-PINS-sysid seat must have the precondition and the re-measure command (`RESULT.md`, R11-D3-JUDGE-LINUX) written into its brief before it starts. Carry: #3921
