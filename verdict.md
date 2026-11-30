Fix review: merge 684eae8e35970157e8515613158c3ed00011cd07

bus-nonce: df210ee6013cdc65147e71293710b884
pending-ci: gate

## Scope

Round 1, full review (no prior verdict). Three-dot diff `$(git merge-base origin/main H)...H`: 14 files, all under `dev/audit/` and `dev/programme/delivery/`; no `custom_components/`, `tests/`, `.github/`, `tools/` or policy file. Role contracts unchanged between merge base and origin/main (`git diff MB...origin/main -- dev/governance/roles/` empty).

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main 684eae8e35` exits 0, tree 8998b3f1ca (ev/merge-tree.out). No conflict; no claim-file driver involvement.
- RESULT versions/claims: `VERSION`, manifest, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt` untouched in the three-dot diff (step 4/5); env_drift has nothing to compare.
- RESULT mutation (step 1): the diff writes no production or test line, so no production mutant exists; the PR's `n/a` holds. Targeted mutants on the record's own instruments: `census.py` with the 120 window's cap moved to 140 drops that window's `capped` from 35 to 0 (ev/census.mutant.out); `p1_shadow.py` with its trigger path renamed fires on 0 of 16 instead of 1 (ev/p1_shadow.rerun.out). Both harnesses move under their own perturbation, so neither is void.
- RESULT census (step 8): `python3 -I census.py jobs.tsv` at the head reproduces `census.out` byte-for-byte (ev/census.rerun.out). 35 of 81 (120 window) and 56 of 148 (75 window) read directly; 30 of 39 re-derived from the by-day table as capped 6+3+9+4+8 over full 4+1+3+1+0 for 2026-11-25..2026-11-29; null control line `capped 0`. jobs.tsv spot-checked against the Actions API for jobs 141716591608, 141716422850, 141720450998, 139978198098: sha, conclusion, start and end match.
- RESULT phases: `phases.out` holds 14 rows reading `6/52`, the count the body quotes; the three 165-window jobs sit 107.4, 107.6, 108.4 min after query 6 (body: 107-108); features extraction 3197-3299 s on those three. extract_vs_lines.out: four jobs at 104,116 lines with 1882, 2196, 2920, 3258 s; 3258/1882 = 1.73. Logs not committed (stated in the record), so phases.py itself was not re-run; the extraction/line join was checked by reading its output only.
- RESULT p1_shadow (step 3): at the record's stated measurement SHA 91dff0fd91, `91dff0fd91~20..91dff0fd91` fires 1 of 16 (#3966) and `6cc15e9b8f..91dff0fd91` 4 of 415; at current origin/main the same commands print 1 of 17 and 4 of 416, the body's figures (ev/p1_shadow.rerun.out). The firing set (#3467, #3828, #3888, #3966) is identical at both ends.
- RESULT cost arithmetic: 1/3 x (17.6 + 3) = 6.87 h; 2026-11-29T17:46Z to 2026-11-30T11:25Z = 17.65 h; 4 x 162 = 648; 10.8/4 = 2.7. The 3 h seat estimate and P = 1 in 3 (n=3) are the record's own estimates, disclosed as such.
- RESULT fold_ledger: `python3 -I tools/audit/fold_ledger.py check` at the head: 185 rca entries, 0 violations. New files are under `dev/audit/`, an INERT prefix in `tests/closure.py`, so `entities.py` classification holds (entities.py itself needs homeassistant, absent here; CI's lane covers it).
- RESULT carry (step 10): the one forward-carry routes to #3885, open; review packet carry_audit: 1 routed, 0 unrouted.
- RESULT harness (step 9): the record's instruments (`census.py`, `phases.py`, `p1_shadow.py`, `extract_vs_lines.sh`, `fetch_jobs.sh`) are committed in the PR; they are the root-cause seat's own, not a finder's.
- RESULT CI: `merge_train.py classify 684eae8e35970157e8515613158c3ed00011cd07 --pr 3982` polled 13:28-13:58Z, every run `WAIT 684eae8e35970157e8515613158c3ed00011cd07 pending: gate red: none` (exit 3); returned with `pending-ci: gate` per the brief; `tests / nightly-status` red at the head is outside `merge_train.py owed-reds`, so it is neither answered nor a block.

## Notes

- Note: figure-unpinned: the body's and record's null-control figures (1 of 17, 4 of 416) are taken against `origin/main~20..origin/main` and `..origin/main`, which move with main; at the record's own stated SHA 91dff0fd91 they read 1 of 16 and 4 of 415. The conclusion (fires only on #3966 among the last 20; the same 4 merges overall) is unchanged. Carry: dismissed: paperwork in a record-only PR, conclusion unchanged at both ends
- Note: body-imprecise: the body says "30 of 39 from 2026-11-25"; the figure is for 2026-11-25 to 2026-11-29, as the record states (including 2026-11-30's 120-window jobs gives 34 of 43). The record's section 5 also dates the 165 cap "11-29", while #3966 merged 2026-11-30T06:27Z. Carry: dismissed: paperwork, the record's own text carries the correct range
