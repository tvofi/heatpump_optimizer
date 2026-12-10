Fix review: blocked 8b76c243e97affc01ae95c95bc593ba0ea444e18 introduced-red: governance / wave-script is red on this diff, because the new bugclasses.json class R11-SELFTEST-LIVE-CAP-RACE is missing from audit-find.js's class_guess enum

bus-nonce: 74a9c879af2a0a11c6111b7a2ac354b8

Round: 1 (first review of #4212).

## Block

- `governance / wave-script` is a required, owed check (`merge_train.py owed-reds` lists it). It concluded failure at the head (job 148796046028), and this diff caused it. `tools/policy/check-wave-script.mjs:864` asserts that `class_guess`'s enum is exactly the bugclasses.json ids plus `new`. This PR adds the class `R11-SELFTEST-LIVE-CAP-RACE` to `dev/audit/config/bugclasses.json` but does not add it to the enum in `.claude/workflows/audit-find.js:323` (`CLASS_GUESS`) and the `FINDING_REPORT`/`class_guess` schema. Measured locally with `node tools/policy/check-wave-script.mjs`: at base `44bcd60824` it prints `302 passed, 0 failed`, and at the head it prints `301 passed, 1 failed` on `FAIL class_guess is exactly the tools/audit/bugclasses.json ids plus "new"`. The enum it prints ends at `R11-SELFTEST-TABLE-ADDITIONS`, `new` (ev/wave-script-base.txt, ev/wave-script-head.txt). The body says `## Red checks: none expected`. To fix: add the id to the audit-find.js enum(s) in the same PR, as the check's comment requires ("added to bugclasses.json and to this enum in one pull request"), then let CI re-run.

## Findings

- Note: root-cause-detectable: governance / wave-script. The same failure reproduces locally in about 1 minute with `node tools/policy/check-wave-script.mjs`, a cheaper detector than CI, before the handoff. Carry: dismissed: resolved by the fixer's re-cut of this head; the block above carries the repair

## Evidence

- Merge with main: `git merge-tree --write-tree origin/main 8b76c243` exits 0, so there is no conflict.
- Mutation proof (step 1), from `check_scopes.py --self-test --repo .` at the head tree (ev/mutants.txt, ev/selftest-*.txt):
  - Head: rc 0, `SELF-TEST passed`, printing `D5 at its cap True, one under refuses s10 True`.
  - m1 sets `committed, scopes = scopes, scopes`, the shape that has no hermetic caps. It gives rc 1. These arms go False: `null control: the live D5 and D6 pass the cap and the line`, `the verdict's plant in .claude/workflows/ is a D5 unit`, `the default verdict passes the live scopes` and `the default invocation exits 0 on the live scopes`. These are the four arms the body names. So the base tree's committed cap is still breached at this head (the re-cut has not landed), and the hermetic line is what turns the job green. Killed.
  - m2 sets the `hermetic_caps` margin from `+ 1` to `+ 0`. It gives rc 1, with `the verdict's plant in .claude/workflows/ is a D5 unit` False. Killed, so the plus-one is load-bearing as the body states.
- `vacuous_probe.py`: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- No `custom_components/` or `www/` diff, so D12 does not apply. No golden or claim file is touched. `VERSION`, the manifest and the release-notes heading are untouched.
- The race table in `race_demo.out` was not re-run here. It needs the historical commits and roughly a 200 s cold unit pass per commit. The head-tree mutants above re-derive the same OLD FAIL / NEW pass contrast at a tree over cap.
- CI at verdict time: `gate` failure (job 148798175196: `FAIL run(s) [48441696936] at this head are still being judged`, i.e. it is waiting on the wave-script red). `tests / nightly-status` is red, but it is not in the owed set. `instrument-self-tests`, `fast`, `closures`, `coverage`, `briefs`, `browser` and `arch-instrument` were still pending, and `merge_train.py classify` printed `WAIT ... pending: gate red: none`. The new tracked files under `dev/audit/rca/instrument-selftest-main-red/` will be classified by `tests/entities.py` in `tests / fast`, which was still pending.
- `seat_comms.sh` init printed nothing.
