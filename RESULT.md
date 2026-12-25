# ciproxy-d2-abl-leak: D2 ablation `leak`

- Repository: tvofi/heatpump_optimizer
- Probe ref fetched: probe/r12-d2-abl 5b3849d4adf67e2b28244bf2f596b2a112cb62be
- Checked out (detached): c158aae3f4da39f8004b8ca97910cedf7f108eb4
- Command: `bash d2_late/run.sh abl python3 TI 2 leak leakidle` (run from repository root, detached, PYTHONPATH=tests/hastub)
- Exit code: 0
- Python: 3.14.7
- numpy: 2.5.5
- Log: d2_late/out/run.log
- Outputs: d2_late/out/ (abl-leak.txt, rows-base.jsonl, rows-leak.jsonl, rows-leakidle.jsonl)
- Run duration: about 17 minutes (under the 25-minute partial-push threshold, so no partial push was made)
- Traceback: none
- FAIL lines: none
- Setup note: the canonical environment as `.github/workflows/ci.yml` sets it up was not separately re-verified on this box; the run used the interpreter and numpy listed above.

VERDICT: PASS
