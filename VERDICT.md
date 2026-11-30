Fix review: merge f83693efaa9d4c689c4168ff2301dbc76e2b18a3

bus-nonce: 8b69a08a41cb4b9e0382822947b0dbb8
pending-ci: gate

RESULT keys_survived=33 of 33 (gates/<key>.json, re-read at the head)
RESULT keys_rule_rederived=32 of 32 match keys.tsv (+ db9b59ec merged)
RESULT gate_logs_full=36 of 36 ran 54 scripts
RESULT sysid_probes_rerun=3 of 3 differing_cases=1, RESULT lines identical to committed
RESULT merge_tree_rc=0

## Findings

- Note: carry-missing: the three sysid per-architecture findings (64f3ef1feaaf7bc9, d661d68f54982097, 4da9d281d4714565: they move on x86_64 OpenBLAS-Haswell and not on arm64, so a pin must be shown killing on CI's runner class) are routed only by `Carry: #3921`. R11-D3-PINS-sysid's roster entry on `handoff/audit-r11-roster` at 576124696c names none of the keys and neither the x86 precondition nor `judge-retake`, in its brief or its carry, and `git grep` on origin/main `dev/programme` and `.claude/workflows` finds no carry file. So it is not yet carried to that stage's brief (finding-propagation.md). Control to carry: re-run `PYTHONPATH=tests/hastub OPENBLAS_NUM_THREADS=1 python3 .../D3-g35/probes/probe_<key>.py` and expect `differing_cases=1` on x86_64. Carry: #3921
- Note: figure: the body's gate-scope figure `MODE: SCOPED -- 0 script(s) run` is stale at this head. `tests/closure.py select` now prints `MODE: SCOPED -- 2 script(s) run, 34 scoped out.` (`tests/doc_claims.py`, `tests/entities.py`), after the bot's closures re-record and the delivery row were added. Paperwork; CI's scoped run at the head is authoritative. Carry: dismissed: stale body figure, no stage's work changes.

## Evidence

- Round: first (packet `Review scope: full (first round: no --reviewed-head)`). Roles drift: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` empty.
- Head measured: f83693efaa9d4c689c4168ff2301dbc76e2b18a3 = PR head (`gh api pulls/3976 .head.sha`), matching the body's `## Head`.
- Merge with main: `git merge-tree --write-tree origin/main f83693efaa` exit 0, no conflict, no MERGE-CLAIM marker.
- Scope of the diff: evidence under `dev/audit/rounds/round11/D3/judge-retake/`, the bot's `tests/closures.json` re-record (two INERT reads `gate/chain.sh`, `gate/retake.py` added to `tests/harness_headers.py`'s `inert_reads`, plus timing fields) and the delivery row `dev/programme/delivery/3976.md`. `VERSION`, manifest, `RELEASE_NOTES.md`, `tests/golden/` and both claim files, `custom_components/` untouched (`ev/untouched.txt`, empty).
- Step 1 (mutation proof): n/a. No production or test line is written, so there is no fix to delete; the closures.json movement is earned by the two new files the INERT reader opens (removing them removes the movement), not by the instrument.
- Step 2 (finder's harness): the packet names none. The carry's instrument is the wave gate (`s1/fullgate.py` / `gate/retake.py`, `GATE_SCOPE=full ... ./tests/run.sh`, ~45-60 min each); per the heavy-run rule I did not re-run the 36 gates. Re-derived from the records instead:
  - 33 of 33 `gates/<key>.json` read `SURVIVED`, gate_rc 0, `ALL TEST SCRIPTS PASSED`, baseline 92d38ecb (`ev/gates-rederived.txt`); key set equals `gate/keys.txt`.
  - Each of the 36 stored logs (33 keys, two nulls, the control) ran 54 scripts in one lane (`ev/log-script-counts.txt`): no SURVIVED record is a truncated gate. 35 print `ALL TEST SCRIPTS PASSED`; the control prints `2 TEST SCRIPT(S) FAILED`.
  - `retake.py`'s `apply()` refuses a mutant whose `old` line does not match the baseline line, so a SURVIVED record had its mutant applied.
  - Key-set rule re-derived independently (my own script, not the fixer's `jq`): first `verified`/`weakened` verdict per (file, `gap_kind`) over `wave-judge/JUDGE.json` at a826f55f8c gives 32 keys, identical to `keys.tsv` (`ev/keys-rederived-from-JUDGE.json.txt`); db9b59ec36304943 is `merged`, coordinator.py:10331 boundary, as the body says. JUDGE.json verdict counts: verified 393, weakened 8, merged 22, unreproduced 3.
- Step 3 (null and positive control): `gates/null.json` and `gate/null.json` both gate_rc 0, `ALL TEST SCRIPTS PASSED`; `control/8e82d7a0b3617003.json` KILLED, gate_rc 1, killed_by `tests/features.py`, `tests/harness_headers.py`.
- Sysid carry, re-run by me on this box (Linux x86_64, `OPENBLAS_CORETYPE=Haswell` pinned by `cloud-setup.sh`, python 3.14.7) from a `git worktree` at 92d38ecb with `s1/wave/D3-g35` from `handoff/audit-r11-verify-D3W` 4bf6706bf7; probe sha1s 81c55fdc72 / 5807f79bfc / 4586c6d41a and `sysid_probe_common.py` 69c3f882de match RESULT.md. All three print `differing_cases=1` of 30 cases; hunt_hit / key_tapped_tau identical to the committed `.out` files; the only differences are the `load1` line and the committed file's trailing `rc=0` (`ev/probe_*.out`, `ev/probe-compare.txt`). The arm64 "0 of 29" figures are the judge's host and not re-derived here.
- Step 4: no golden or claim file in the diff; nothing moved, nothing claimed.
- Step 6 (class): a measurement-only carry; its population is the stated rule (32 strata plus db9b59ec), and RESULT.md limits the claim to that sample. No seam open beyond it.
- Step 14: `tests/closures.json` change is the bot's re-record for the two new INERT-read files; earned by the diff.
- Scoped gate at the head: `tests/closure.py select` prints `MODE: SCOPED -- 2 script(s) run, 34 scoped out.` (RUN `tests/doc_claims.py`, `tests/entities.py`) (`ev/closure-select.txt`).
- Owed reds: `merge_train.py owed-reds` (`ev/owed-reds.txt`). The body's red-checks section names `tests / closures` (UNDER-SCOPED-class, repaired by `closures-autofix`), `tests / fast (3.14, 2/4)` (main-side, #3974) and `nightly-status` (not owed). Answered.
- carry_audit at the head (packet): `CARRY-AUDIT: 7 finding item(s): 7 routed, 0 unrouted, 0 bad destination(s)`.
- CI at this head: `merge_train.py classify f83693efaa --pr 3976` printed `WAIT f83693efaa9d4c689c4168ff2301dbc76e2b18a3 pending: gate red: none` from 08:32Z to 09:03Z (`ev/classify.txt`). The prelude finished about 08:50Z and the required lanes were still queued, so the verdict carries `pending-ci: gate`. Head re-read at 09:03Z: unchanged.
