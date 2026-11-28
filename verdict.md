Fix review: merge bae5435043852d56f3827acadaa8afdb4604d182

bus-nonce: 2031fd0670cf2bad442712a6f75fb8d2
pending-ci: gate

## Summary

Round 2. Delta scope over the reviewed head a1fa38896bc5d82c4b30e72575a5244a865a64e1. `review_carry.py a1fa3889 bae54350` printed `FRESH-REVIEW`. The delta is `git diff a1fa3889 bae54350`: one commit, 5411fd2bb0, which replaces `replay_timeout_minutes`'s regex with a line-by-line read and adds one control clause, plus a clean merge commit. It touches only `tests/replay.py`. Nothing in `custom_components/` changes, so the review does not widen. VERSION, the manifest version, the notes heading, the claim files and the budgets are untouched: the three-dot diff names only `tests/replay.py` and `dev/programme/delivery/3941.md`. Both of the previous verdict's findings are resolved (Evidence).

## Evidence

- Previous findings:
  - The ` {0,2}` narrowing survivor is moot, because the regex it mutated is gone.
  - On the CodeQL residual: check run 141094816389 (`CodeQL`) concluded `success` at this head, titled "No new alerts in code changed by this pull request". At a1fa3889 it reported one new high alert.
- Contract: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- Merge: `git merge-tree --write-tree origin/main bae54350` rc 0, clean (ev/merge-tree.txt).
- Mutation proof: I re-ran it with my own driver (ev/drv.py), output in ev/mutants.txt, ending `RESTORED`. The unmutated head gives `42 checks 0 failed`, which matches the body.
  - Old backtracking regex put back first: `FAIL control:headroom:cap_read_is_linear read None in 0.891 s`.
  - `and line.strip(" \t")` deleted: `FAIL control:headroom:reads_the_replay_job read None`. The corpus disagrees on 22547, as the body says.
  - First header only (`start = -1`): `FAIL ... reads_the_replay_job`. The corpus disagrees on 21436, as the body says.
  - My own extra mutants that the controls kill:
    - `strip(" ")`: corpus 14660.
    - `fullmatch` → `search`: 34870.
    - `break` → `pass`: 20452.
  - Survivors are listed under Findings.
- Equivalence corpus: I re-typed the body's driver (ev/equiv.py) and ran it at the head. It printed `corpus 254400 strings, base matched 55785; head disagrees on 0; null control disagrees on 14660`, rc 0, which equals the body (ev/equiv-head.txt).
- Real input: on `tests.yml`, the head reads 60 and the base regex reads 60 at span (78958, 79176), which matches the body (ev/figures.txt).
- Null control, on this host, for the base regex at n blank four-space lines with no cap:
  - The base took 0.007 s at 16, 0.026 s at 18, 0.112 s at 20 and 0.428 s at 22, about 2x per line. That is the body's shape; its absolute times are host-dependent.
  - The head took under 25 µs at each n.
  - The head took 0.031 s at 200000 lines, and 0.017 s over 2000 capless headers of 50 lines each. The read is linear.
- Callers: `git grep replay_timeout_minutes` names only `tests/replay.py` (controls and line 3269, `main()`'s headroom check), which matches the body.
- Scope: `closure.py select --diff 98541868ad` at the code head 5411fd2 printed `MODE: SCOPED -- 4 script(s) run, 30 scoped out`. At this head against the current merge base, the result is the same (ev/scope.txt). Against 98541868ad at bae54350 it prints 27, because main's newer commits are counted two-dot. That is not the body's figure.
- I did not re-take the full scripts at the first cut, which the body reports from a scratch dir. Per the contract I cite CI's gate and fast lanes.
- CI: classify polled 31 times from 20:08 to 20:41 UTC (ev/classify-poll.log); last run in ev/classify-last.txt.
- Red checks: `tests / nightly-status` is red at this head. It is not in the `owed-reds` set (ev/owed-reds.txt), so it is neither answered nor a block.

## CI

`merge_train.py classify bae5435043852d56f3827acadaa8afdb4604d182 --pr 3941` still printed `WAIT bae5435043852d56f3827acadaa8afdb4604d182 pending: gate red: none` (rc 3) after about 33 minutes of polling, so this verdict is returned with `pending-ci: gate`. No required check is red at this head.

## Findings

- Residual: four mutants of the line-wise read survive `replay.controls()`. Each one changes the read only on a workflow that is not well-formed YAML, or on a cap line the real `tests.yml` does not spell:
  - `fullmatch` → `match`, which accepts `    timeout-minutes: 45  # cap`. The corpus disagrees on 18265.
  - `startswith("    ")` → `startswith("   ")`, which lets a three-space content line continue the job. The corpus disagrees on 4525.
  - `strip(" \t")` → `strip()`, which treats `\r` lines as blank. The corpus disagrees on 4525.
  - `start + 1` → `start + len(header)`, which misses a second `  replay:` header immediately after the first. The corpus has no such string; base and head both read 5 on `"\n  replay:\n  replay:\n    timeout-minutes: 5\n"` (ev/survivor-inputs.txt).

  The body's equivalence corpus kills the first three, but it is a scratch driver, not a committed control.

  `\d+` → `\d*` also survives. It is equivalent except on an empty cap, where `int("")` raises, a loud failure.

  Carry: dismissed: test-strength gap in a test instrument; on the real `tests.yml` every survivor reads the same 60, and a misread surfaces as the headroom check's own red or a crash, not a silent pass

## Friction

none
