Fix review: merge c5e7b033b6972d48c41b729bcdf1cdb17832f1f9

bus-nonce: 91a123c7f3981e0566618f36ae002993

## Scope

Round over reviewed head dd646e6ca284219374b08615dde742eb1282248c; the packet reads `## Review scope: delta`. The previous verdict, `merge` at dd646e6ca2, had no findings, so none is owed a resolution here.

The first-parent delta is six merge commits. It brings in one branch-own commit, f18a66a35e `translations(sv): straight quotes in the flow-meter description (D4-s3-07)`, plus main merges and their resolutions. I compared the branch's own diff at each head against that head's own merge base: dd646e6ca2 against f6ac703681, and this head against 3deb75ef54 (`ev/interdiff.txt`). Of 55 paths, 51 have equal changed-line sets. Four differ:
- `translations/de.json` `boost_invalid_duration`: the resolution takes main's new wording ("ein Boost oder eine Sperre dauert") and keeps this PR's „{value}“ quotes.
- `translations/sv.json` `flow_meter_entity`: main's new text arrived with ”…” quotes. f18a66a35e switches them to straight quotes, the sv style that this PR's D4-s3-07 rule enforces.
- `tests/features_actuation.py`: one added blank line at the section join.
- `tests/structure_budgets.json`: the re-record follows main down. `class_excess_loc` goes 16985 -> 16982 and `module_excess_loc` 21669 -> 21666.

The production delta is two catalogue strings. It changes no code path, so no already-reviewed code is put at a non-obvious risk, and nothing widens the scope.

## Findings

none

## Evidence

- RESULT head: `c5e7b033b6972d48c41b729bcdf1cdb17832f1f9` (`ev/HEAD.txt`). The live PR head read through REST matches (`ev/live-head.txt`).
- RESULT classify: `GREEN c5e7b033b6972d48c41b729bcdf1cdb17832f1f9 pending: none red: none`, rc 0 (`ev/classify.txt`).
  - The packet's head-ready refusal was its own GraphQL read failing (HTTP 403). classify read the head through REST.
  - The live check-runs show one red, `tests / nightly-status` (`ev/check-runs.txt`). It is not in `merge_train.py owed-reds` (`ev/owed-reds.txt`), so no `## Red checks` answer is owed. The body names it anyway.
- RESULT merge-tree: `git merge-tree --write-tree origin/main c5e7b033b6` rc=0, no conflict, at origin/main e9e1124e73 (`ev/merge-tree.txt`). The `ledgermerge` driver printed `resolved` for `tests/structure_budgets.json` and `tests/closures.json`.
- RESULT mutation, f18a66a35e: putting the ”omfattar varmvatten” quotes back made `tests/entities.py` print `FAIL sv: every quotation uses the language's one quote style (D4-s3-07)` on exactly `flow_meter_entity`. At the head the same check reads `ok` (`ev/mut-sv_curly_back-entities.txt`, `ev/kernels-entities.log`). KILLED, for the reason the commit states.
- RESULT mutation, de.json resolution: putting the ASCII `"{value}"` quotes back made the de check FAIL on `exceptions.boost_invalid_duration.message` (`ev/mut-de_ascii_back-entities.txt`). KILLED.
  - I stopped both mutant runs once the killing FAIL line was written, so neither log has a final total.
- RESULT mutation, dropping main's "oder eine Sperre" wording: survives `tests/features_surface.py` and `tests/config_flow_steps.py` (`ev/mut-de_drop_main_sperre-*.txt`). That wording is main's own text, not this PR's, and the interdiff shows the resolution keeps it. No PR claim rests on it.
- RESULT null control: a trailing newline in de.json leaves features_surface and config_flow_steps passing (`ev/mut-null_ws-*.txt`). Mutant driver: `ev/mut.sh`.
- RESULT vacuous_probe (proto/vacuous-probe), base 3deb75ef54: `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0 (19 line revert(s), 0 hand-owed)` (`ev/vp.txt`).
- RESULT local runs at the head, `PYTHONPATH=tests/hastub`:
  - `tests/features_surface.py`: `ALL 543 FEATURE CHECKS (surface) PASSED`, the body's figure at cc64126855.
  - `tests/config_flow_steps.py`: `ALL 767 checks PASSED`.
  - `tests/features_actuation.py`: `ALL 111 FEATURE CHECKS (ACTUATION SEAM) PASSED`.
  - `tests/doc_claims.py`: `ALL 450 checks PASSED`.
  - `tests/structure.py`: `STRUCTURE RATCHET PASSED`.
  - Logs: `ev/*-head.txt`.
- RESULT kernels: `cloud-setup.sh --kernels python3 tests/entities.py` at the head read `SkylakeX exit 0` and `Haswell exit 0`, each with `ALL 2926 ENTITY CHECKS PASSED` (`ev/kernels-entities.log`).
  - A worker restart killed that run during Sandybridge.
  - I ran the remaining two classes by the same mechanism, `OPENBLAS_CORETYPE=<k>`, after confirming OpenBLAS loads that class here. Each printed `ALL 2926 ENTITY CHECKS PASSED` with exit 0 (`ev/kernel-Sandybridge-entities.log`, `ev/kernel-Nehalem-entities.log`).
  - Red on none; not run none.
- RESULT figure: `python3 tests/closure.py select --diff 0f8d28a7c2` at cc64126855 prints `MODE: SCOPED -- 35 script(s) run, 5 scoped out.`, as the body states (`ev/closure-select-cc64126855.txt`).
- RESULT step 5: `VERSION`, `manifest.json`, `RELEASE_NOTES.md` and `tests/golden/` are not in the three-dot diff against 3deb75ef54 (`ev/step5.txt`).
- RESULT D12: the delta adds no behavioural production line, only two catalogue strings, so the matrix reviewed at 3015b840ef and carried at dd646e6ca2 stands. No reachable row is missing.
- RESULT roles: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the role contract read is current.
