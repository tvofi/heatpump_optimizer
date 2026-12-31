Fix review: merge f1eeb86d3bf1cba4b7193059913f9c1a79feb28e

# review-r13-hassfest-bump (#5046)

Round 1. The brief gave no bus nonce, so there is no `bus-nonce:` line. The upstream repository was cloned and read directly.

## In short

- **Merge.** The hassfest action's own folder is byte-identical at both pins, so this bump changes nothing that the job runs.
- **The red test shard was a slow runner.** It went green on the re-run of the same commit.

## 1. The new commit upstream

- `edeabbe599813c3fe3fedaca2291cb63968e4311` is on `home-assistant/actions` `origin/master`. It was read from the upstream repository, not a fork.
- The old pin `9e9565e68f5a70d874202871f4c4064d23814235` is its ancestor (`git merge-base --is-ancestor` exits 0). Exactly one commit lies between them: upstream #162, by renovate[bot], 2026-12-29.

## 2. What changed upstream

- Two files changed: `.github/workflows/release-drafter.yml` and `.github/workflows/actions.lock`. Both move `release-drafter/release-drafter` from v7.11.0 to v8.1.0. That is upstream's own release workflow; using the action does not run it.
- The `hassfest/` folder has the same git tree at both pins: `add58e9afa07d0a73a8e5227222c43540f7e8f0e`. Nothing new is fetched or run, and no rights are added.
- The pull request's own diff is one line in `.github/workflows/hassfest.yml`. `permissions: contents: read` is unchanged. `VERSION`, the notes and the claim files are untouched.
- It merges cleanly with main (`git merge-tree` exits 0).

## 3. CI at this head (run 53024038778)

**hassfest: passed with the new pin** (job 164184810105).

- The log shows the action downloaded at `edeabbe5...`, and `STAND_DOWN: false`, so the validation really ran.
- It ends with `Integrations: 1`, `Invalid integrations: 0`. The job's token had `Contents: read` and `Metadata: read` only.

**`tests / fast (3.14, 2/4)`: a slow runner, not this change.** One of 120 checks in `tests/harness_headers.py` failed: `sysid_estimator_frontier.py` may use at most 240 CPU seconds.

| | failed (job 164185872556) | re-run, passed (job 164222335033) |
|---|---|---|
| CPU of that harness | 247.0 s | 91.9 s |
| runner speed probe (`HPO_PROBE_S`, lower is faster) | 41.111 | 21.265 |
| whole script | 289 s | 118 s |

- All nine harnesses that print a CPU figure in both logs were slower on the failed runner, by 1.6 to 2.7 times.
- The harness does not mention hassfest. The script was selected because the workflow file is in its measured closure.
- The `gate` check passed on the re-run.

## Notes (none blocks)

1. Note: slow-runner red: the check at this head does not allow for runner speed. Main already does since `0edfebe9`, which this head's base lacks. By my calculation from that code, this runner's limit there would be about 440 s (240 x 41.111 / 22.40), so 247 s would pass.
   Carry: dismissed: already fixed on main by 0edfebe9
2. Note: `tests / nightly-status` is red in both attempts, and is the only red left in the second. It reports main's nightly run 52873220992 (`setup-outcomes` and `slow` failed at `dfbf802`), not this pull request. Its log says it is not a required check. I did not look into why the nightly failed.
   Carry: dismissed: reports main's nightly, not this diff

## Not done

- No mutation proof, finder's harness or null control: the diff has no production code and claims no number.
- No test was run here; the CI results are read from the logs.
