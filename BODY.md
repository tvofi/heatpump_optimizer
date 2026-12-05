Main's required `governance / instrument-self-tests` is red on one `prepr.sh --self-test` arm, not on the codeowners pin verdict. The 11 pin-verdict arms (`unclassified .github/workflows/release.yml:release`, from 326b7dc3ec's `git show "${GITHUB_SHA}:..."`) were fixed by #4095 (6290ef7733). Main's run 47443200354 is on that merge commit, 659e9bd5d7. It reads `601 passed, 1 failed`, and the one failure is:

`FAIL a bound under a minute keeps a read made seconds ago: the age is whole seconds (find -mmin's whole minutes made 30 s a bound of 0) (got 0:closures:520, wanted 0:closures:1)`

Cause: the arm's kept reads were written by the TTL-0 pass just before it, so their age when the 30 s pass read them was that pass's wall-clock duration (520 stub `gh` calls). On a loaded runner it took over 30 s, so every kept read had expired and all 520 were read again. The arm depended on how fast the host was. This change sets the age instead of waiting for it. A `date` stub on `PATH` answers `+%s` from `FAKE_NOW`, and every kept read's mtime is set 5 s before that clock. A second arm sets the mtimes 40 s before it and expects all 520 read again under the same bound, which shows the bound still applies. Only the self-test changes; `ancestry_reds` and `file_age_s` are untouched.

## Head

7dea7aaa2816cf61153f1dd0739adf946a259e0f

## Mutation proof

Run in `/private/tmp` scratch copies of `tools/pr/prepr.sh`, from the repository root. The stub `gh` sleeps 0.07 s per call to stand in for a loaded runner (`GH_STUB_SLEEP`, a scratch-only line):
- origin/main's prepr.sh, slow stub: `FAIL a bound under a minute keeps a read made seconds ago: ... (got 0:closures:520, wanted 0:closures:1)`. This is main's CI line, reproduced.
- this head, the same slow stub: `ok   a bound under a minute keeps a read made seconds ago ...` and `ok   and a read 40 s old is read again under the same bound and clock (null control: the bound bites)`.
- mutant: `ancestry_reds`'s keep test bound rounded down to whole minutes (`-lt "$(( ttl / 60 * 60 ))"`), the `find -mmin` regression the arm names: `FAIL a bound under a minute keeps a read made seconds ago: ... (got 0:closures:520, wanted 0:closures:1)`. Killed.

## Null control

This head, unmodified stub, full `bash tools/pr/prepr.sh --self-test` on macOS: both arms `ok`, as are the existing `null control: with the keeping off (TTL 0) every commit is read` arm and the 40 s arm above. On this host, the same run on origin/main and on this head also fails `this repository's own wired hooks pass (null control)` (`.claude/hooks/session-start.sh`). That arm is local to macOS, is identical before and after, and is green on main's CI run.

## Figures

none

## Red checks

`governance / instrument-self-tests` on main (run 47443200354): the failing arm above, which this head fixes.
Root cause: a self-test arm took its file ages from the wall-clock duration of the pass before it, so its result depended on how fast the runner was. Process state (d): the arm was sound while that pass ran well under 30 s, and the runner's load (parallel `bg_start` self-tests in one job) grew past that. Cheaper detector: none. The self-test is the cheapest place this shows, and it showed only under load; no static check names an arm whose expectation depends on elapsed time, and one instance does not pay for building one (recorded refusal). Carry: none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
