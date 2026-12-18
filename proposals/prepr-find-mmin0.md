# prepr-find-mmin0

Raised by fix-3812-r2 on 2026-11-21. The coordinator accepted the overlay the same day.

Symptom: `bash tools/pr/prepr.sh --self-test` on macOS finishes 566 passed and 4 failed. All four failures are in the ancestry-reds arm (P351 rows: "reds_arm refuses a body that leaves an ancestry red unanswered", "the refusal is the red gate's own sentence", and the skip-line rows). Linux CI passes the same arm: main's `governance / instrument-self-tests` prints `ok an ancestry no commit...`. A refused self-test writes no `Prepr:` receipt, so `app_push.sh --reuse`, `open_pr.sh` and `update_pr.sh` fall back to the full prepr and refuse in turn.

Cause: the ancestry cache check is at `tools/pr/prepr.sh:1458`. It reads `find "$f" -mmin "-$((ttl / 60))"`. The self-test isolates each arm with `PREPR_ANCESTRY_TTL_S=0`, which makes the test `-mmin -0`. GNU find matches nothing for `-mmin -0`. BSD find (macOS `/usr/bin/find`) matches a file modified within the current minute. The self-test then reads the ancestry row an earlier arm cached, and the four rows that expect a fresh read fail. This refines `prepr-selftest-ancestry.md`, which attributed the same four rows to a missing token. A token-less run on Linux would still pass the cache arm, so the token hypothesis does not explain macOS alone.

Overlay: `~/hpo-orch/r10s6/r11/proto/prepr-find-mmin0/find`, placed first on PATH. It exits 0 with no output for a `-mmin -0` pair and execs `/usr/bin/find` for every other call. With it, the self-test passes on macOS, and the tracked tool is unedited. Minutes lost before the overlay: roughly 60 to 90, in fix-3812-r2's prepr run on #3812.

Countermeasure proposal for round-end triage: at `prepr.sh:1458`, treat `ttl <= 0` as never fresh before calling find, for example `[ "$ttl" -gt 0 ] && [ -n "$(find ...)" ]`. Alternatively, compare `stat` mtimes in seconds against `ttl`, which also removes the minute rounding that makes any TTL under 60 s read as 0. Add a self-test row that runs the cache check with TTL 0 on a file written that second and expects a miss. Cost: one line and one row. Every macOS seat that runs prepr's self-test (fixers, openers, relays) is affected.

## Folded in 2026-11-22: PREPR-SELFTEST-P351 (5th rebuild, hotfix seat)

Same defect, fifth independent local fix. Source: r11/proto/PREPR-SELFTEST-P351/CAUSE.md. Alias: PREPR-SELFTEST-P351 and P-R11-PREPR-SELFTEST-P351 -> prepr-ttl0-find. Rebuilds so far: this file's PATH shim, overlay-find, the legacy registry row prepr-ancestry-ttl0, the ancestry patch, and prepr-ancestry-ttl.patch below.

Additional facts from that seat (at origin/main e3cb5c019b, macOS 27.2): the cache code dates from ab718eafd1 (2026-11-15). On macOS `/usr/bin/find -mmin -0` matches a file written within the minute (99 of 100 trials; still matches after 1 s), so every fixture row sharing the throwaway repo's two SHAs reads the previous row's kept runs; which rows fail shifts between runs. Any TTL under 60 s reads as kept on macOS too. Their overlay prepr-ancestry-ttl.patch reads the age in seconds (stat -c %Y || stat -f %m) and keeps nothing when TTL <= 0; apply with `apply.sh <worktree>`.

Null control: unpatched main with PYTHONPATH=tests/hastub gives 567 passed, 4 failed (the same four rows), patched gives 571 passed, 0 failed. PYTHONPATH is not the cause.

Count: five rebuilds is past the third-instance bar for root-cause.md; the cost is each rebuild's local prepr time plus the diagnosis. Countermeasure is the one-line tracked fix above, to be built at round-end triage.
