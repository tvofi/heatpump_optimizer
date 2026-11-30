Measurement-only group R11-D3-JUDGE-RETAKE, roster `handoff/audit-r11-roster` at db492eae. It carries both of the group's carries out against the D3 wave judge record `dev/audit/rounds/round11/D3/wave-judge/JUDGE.md` at a826f55f8c. The diff adds evidence under `dev/audit/rounds/round11/D3/judge-retake/` and changes no production or test file. The 36 raw gate logs are stored gzipped (checked to `zcat` to their pre-compression sha1; `RESULT.md`, Storage): uncompressed they were 582960 of the 584525 added lines (`git diff -M -w --numstat`), which `machinery_ratchet.py` refused as churn, and the verdicts are read from the `.json` records stored as written. Two fixer seats ran this topic at once, on two Linux x86_64 cloud boxes, and split the keys on the step ref (`judge-retake/COORD.md`).

- **Carry 0, R11-D3-JUDGE-GATE:** the full gate re-taken on a green null for one key per production file and gap kind (32 strata, plus db9b59ec). Verdict: 33 of 33 SURVIVED. No key is a non-finding, and no stratum is owed a further re-take.
- **Carry 1, R11-D3-JUDGE-LINUX:** all three sysid exact-float boundary probes move on x86_64. None is void, and each is carried to R11-D3-PINS-sysid.

## Head

51bdc442172c3f8c9cae9034bc98cefef77b879b: the evidence head e48f4bedab284484cf5b16777b4726109189fc08 merged with origin/main da9dee363da26fbce2711517275e13be426ffbda (2026-11-29T22:46Z), the merge adding no evidence file. Gates ran on a `git worktree` of the D3 baseline 92d38ecb640bd462f2e19c0814d0f0b7df1ee692.

## Mutation proof

n/a: no production or test line changes; there is no fix to break. The gate's power to kill on this box is shown by the positive control under `## Null control`.

## Null control

- Gate null: `fullgate.py null` (a comment-only marker on `tariff.py`) at the unstripped baseline printed gate_rc 0, `ALL TEST SCRIPTS PASSED` (`judge-retake/gates/null.json`). Seat B's box printed the same (`judge-retake/gate/null.json`). A first null on seat A's box went red on `harness_headers.py` (1 of 115). The cause was that box's own overlay: copies of the `s1/wave/D3-g35` probes, which main does not carry. With them removed, the script alone printed `ALL 115 HARNESS HEADER CHECKS PASSED`, and the full null re-run is the green one above (`judge-retake/null-overlay-red/null.json` keeps the red one).
- Positive control: 8e82d7a0b3617003 (`sysid.py:1549`), KILLED on main's D3-s1 gate record. It was re-run by the same command on the same box: KILLED, gate_rc 1, by `tests/features.py` and `tests/harness_headers.py` (`judge-retake/control/8e82d7a0b3617003.json`). So a SURVIVED verdict here is the gate being green, not the gate being unable to go red.
- Sysid probes: each probe runs every case under the baseline line and the mutant in one process. The 29 off-boundary cases are its null and do not differ on any of the three.

## Figures

- 33 of 33 sampled keys SURVIVED, gate_rc 0: `for k in $(awk '{print $1}' dev/audit/rounds/round11/D3/judge-retake/gate/keys.txt); do jq -r '[.verdict,.gate_rc]|@tsv' dev/audit/rounds/round11/D3/judge-retake/gates/$k.json; done | sort | uniq -c`. The key set is the rule "the first verified or weakened verdict per file and `gap_kind` in JUDGE.json's order", run as `jq` over `wave-judge/JUDGE.json` at a826f55f8c (`judge-retake/keys.tsv`), plus db9b59ec36304943.
- Null green: `jq -c '{gate_rc,summary}' dev/audit/rounds/round11/D3/judge-retake/gates/null.json dev/audit/rounds/round11/D3/judge-retake/gate/null.json`.
- Positive control killed: `jq -c '{verdict,gate_rc,killed_by}' dev/audit/rounds/round11/D3/judge-retake/control/8e82d7a0b3617003.json`.
- Sysid, each `differing_cases=1` of 30 on x86_64 (0 on the judge's arm64 host, `wave-judge/rerun/<key>.json`): `grep -H -E 'hunt_hit|key_tapped|differing_cases' dev/audit/rounds/round11/D3/judge-retake/sysid/*.out`. Probe command: `PYTHONPATH=tests/hastub OPENBLAS_NUM_THREADS=1 python3 dev/audit/rounds/round11/D3/s1/wave/D3-g35/probes/probe_<key>.py`, run from the baseline with `s1/wave/D3-g35` from `handoff/audit-r11-verify-D3W`. Its sha1s are in `judge-retake/RESULT.md`.
- Gate scope of this diff: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` printed `MODE: SCOPED -- 0 script(s) run`. Every changed path is under the INERT `dev/audit/` prefix.

## Red checks

none

## Forward-carry

- 64f3ef1feaaf7bc9 (`sysid.py:2223`, `0.01 <= ua` -> `0.01 < ua`) moves on x86_64: a hunted ua=0.01000000000032415 completes at the baseline and is refused under the mutant. The precondition: the hit is per-architecture. It lands on x86_64 OpenBLAS-Haswell and not on the judge's arm64 host, so a pin must be shown killing on CI's runner class, not argued from this box. Re-measure: `judge-retake/sysid/64f3ef1feaaf7bc9.out`'s command. Carry: #3921
- d661d68f54982097 (`sysid.py:2223`, `tau <= 200.0` -> `tau < 200.0`) moves on x86_64: key_tapped_tau is exactly 200.0 here, against 200.00000000000887 on arm64. A completed fit is refused under the mutant. Same precondition and re-measure (`sysid/d661d68f54982097.out`). Carry: #3921
- 4da9d281d4714565 (`sysid.py:2246`, `> 0.10` -> `>= 0.10`) moves on x86_64: a hunted x=1.3920022034486481 completes at the baseline and is refused under the mutant ("sensor drift collapsed into heat-loss"). Same precondition and re-measure (`sysid/4da9d281d4714565.out`). Carry: #3921
- The gate re-take changes no later stage: 0 of 33 keys killed, so nothing returns to the judge. Carry: dismissed: no stage's work changes on a 33-of-33 survivor confirmation.

## Friction

- two-seats-one-topic: contradiction: two fixer seats with one seat key ran R11-D3-JUDGE-RETAKE at once, on separate boxes, and met on `handoff-wip/r11-d3-judge-retake`. They split the 33 keys there by `judge-retake/COORD.md` (seat A forward, seat B backward, skip what is on the ref), so no gate ran twice. Carry: dismissed: resolved on the ref; this line puts the double dispatch in front of the orchestrator.
- stale-index-lock: unclear: after key 473508040d23cc21's gate, `fullgate.py`'s `git reset` hit an `index.lock` created mid-gate (23:47:14Z) that no live git process held. The key was re-run in full. One occurrence, cause not measured. Carry: dismissed: one instance, recorded in `judge-retake/RESULT.md`.
- carry-group-case: unenforced: `tools/audit/carry_audit.py`'s `GROUP_TOK` (`\A[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+\Z`) refuses a lowercase group, so `Carry: R11-D3-PINS-sysid`, which prepr's own carry-targets line lists as valid, routed nothing; the three sysid items route by #3921, which only R11-D3-PINS-sysid lists. Carry: dismissed: worked around by issue routing; recorded for carry_audit's owner.
