Fix review: merge 8949256d92da21e6d286cf44377036530081c370

bus-nonce: 615d33f3a459a3eaea2628bb6d7e65d8

## Evidence

- Round: first (no prior verdict on this PR).
- Role drift: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty: contract current.
- Merge: `git merge-tree --write-tree origin/main 8949256d92da21e6d286cf44377036530081c370` exit 0 (tree 942fc48ed5583ebb69d4cca5a6379150e5c55f70), no conflict.
- Head: PR head read live is 8949256d92da21e6d286cf44377036530081c370, the SHA measured; its last commit adds only `dev/programme/delivery/4047.md`, as the body states.
- Mutation proof, re-run at the head against `--self-test` (ev/mutants.txt): RESULT M1 `bundle = doc` rc=1 (synthetic-download and synthetic-wrapper FAIL `REFUSED=not-a-bundle`), RESULT M2 replay-half predicate `if True:` rc=1 (synthetic-wrapper FAIL `REFUSED=None`), RESULT M3 top-level replay test `if False:` rc=1: the body's two mutants reproduce exactly as quoted, plus one of mine killed.
- Null control at both ends (ev/null-control.txt): RESULT base 2bccf085 synthetic-download `steps=0 distinct_c=0 fit=none`, synthetic-wrapper the same line (the defect); RESULT head synthetic-download `steps=4 distinct_c=4 gain_kw_per_k=0.1 max_resid_kw=0.0`, synthetic-wrapper `steps=0 REFUSED=no-replay-half`. Committed fixtures at the head: owner-2026-10-30-away.json `steps=1 distinct_c=1 fit=none`, synthetic-dhw-only.json `steps=0 distinct_c=0 fit=none`, as quoted.
- Other configurations the harness accepts (ev/null-control.txt): RESULT gzipped download `dl.json.gz` reads the 0.1 kW/K line through `read_download`; RESULT bare bundle (schema at top) reads the same line; RESULT over-cap bundle (`inline: false`, as `debugger.capped` writes it) prints `steps=0 REFUSED=bundle-not-inline`.
- Figures re-derived at the head: `--self-test` three `ok` lines, exit 0; `tests/closure.py select --diff 2bccf085...` prints `MODE: SCOPED -- 0 script(s) run, 38 scoped out.`; `tests/structure.py` prints `STRUCTURE RATCHET PASSED`.
- Finder's harness: none committed by a finder; the instrument under change is the harness itself, and its self-test controls are the fixer's: disclosed as the builder's. Step (2) of #3106 (owner download measurement) is stated as not taken; the carry's owner-bundle figures are stated as not re-taken, and I could not re-derive them either (owner bundle not in tree).
- Class (step 6): enumerated every `states` reader under `dev/audit/harnesses/` and `dev/audit/rounds/`; the only other harness accepting an owner-supplied download is `dev/audit/harnesses/r11_owner_step_kick.py`, which already unwraps `data.debug` itself (one of the copies the body cites); the round-folder readers load fixed in-tree replay fixtures and take no download. One-seam class: this harness.
- Claims/version (steps 4, 5): the diff touches no golden fixture, claim file, `VERSION`, manifest or `RELEASE_NOTES.md`; no production line (`custom_components/`) changes.
- Metrics (step 14): no budget, closure, INERT, ledger or score file moves.
- Red checks: `tests / nightly-status` failure is outside `merge_train.py owed-reds`, so unowed. `gate` read failure at render while `tests / closures` and `governance / instrument-self-tests` ran; classify decides (CI line below).
- CI: `merge_train.py classify 8949256d92da21e6d286cf44377036530081c370 --pr 4047` rc=0: `GREEN 8949256d92da21e6d286cf44377036530081c370 pending: none red: none` (ev/classify.txt); live PR head re-read after it: 8949256d92da21e6d286cf44377036530081c370, unchanged.

## Findings

- Residual: two refusal-reason branches of `replay_half` are unpinned by `--self-test`: mutant M4 (`if bundle.get("inline") is False:` to `if False:`) and M5 (`if "schema" not in bundle:` to `if False:`) both survive with rc=0 (ev/mutants.txt). Under either, the wrapper is still refused (`steps=0 REFUSED=no-replay-half` instead of `bundle-not-inline` / `not-a-bundle`), so no fit is ever printed from a wrapper; only the reason label is unguarded, and the over-cap path reads correctly at the head (ev/null-control.txt, overcap.json). Not a block: the PR's claim (no `fit` line from a wrapper without a replay half) is pinned by the synthetic-wrapper control. Carry: dismissed: the refusal itself is pinned; only the reason label is unguarded, on a dev harness with no consumer keyed on the label
- Note: style: `repo_root` repeats `from pathlib import Path` already imported at module top, and `_ingest()` re-executes `debug_ingest.py` once per document read; harmless at fixture counts. Carry: dismissed: cosmetic, no behaviour change
