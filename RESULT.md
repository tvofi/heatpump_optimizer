Fix done: fb51262cbed2f7413317d38fb6cb98457ffbe910

# fix-r13-ha-deps-3

**The decision.** G1 is repaired, and its cause is gone: the lock is now sealed in one job before anything of it runs in another. PR 2 is ready for its merge verdict. No pull request was opened, and the repository variable and PR 1 were not touched.

| line | ref | head |
|---|---|---|
| PR 2 | `handoff-wip/r13-ha-deps-pr2` | `fb51262cbe` (three commits on `0774e16136`) |

## 1. G1, in `verify_bundle`

- An added pin must be reached from a changed pin that main already had, through `requires_dist`. An unread list names nothing, so the pin is refused.
- A pin that moves down is refused unless the target requires exactly that version. `homeassistant` itself may move down when it is the target; only a run started by hand can ask for that.

**This is stricter than the review's wording.** "Named by a changed pin" would pass two added projects that name each other, and one that names itself in an extra, because an added pin is a changed pin too. Both have a test.

The review's `live.py`, unchanged, on live PyPI with the switch `on`:

| row | `0774e16136` | `fb51262cbe` |
|---|---|---|
| control, homeassistant 2026.12.3 to 2026.12.4 | rc 0, none refused | rc 0, none refused |
| `iniconfig==2.0.0` added | rc 0, none refused | rc 1, by name |
| `acme` 5.12.1 to 1.10.0 | rc 0, none refused | rc 1, by name |
| `aiohappyeyeballs` 2.7.1 to 2.1.0 | rc 0, none refused | rc 1, by name |

With the one call of the new rule taken out, exactly the new check fails.

## 2. The cause: yes, another job, and it is done

`prepare` now ends once the lock is compiled. Its outputs are the lock's SHA-256, main's, and the artifact's id. A new job, `check`, installs that lock, runs mypy and hands on one number, mypy's exit code. `publish` fetches the artifact by id, compares the digest, and does not start unless `check` succeeded. Another job, not another order of steps: code that takes over a runner can change what a later step of the same job reports.

It makes the whole simpler: the bundle of six files is one file, and the code that carried the mypy log and census into the pull request's body is gone.

Two more ways into `prepare` were closed for the seal to mean anything:
- **Compiling could itself run new code.** uv builds a release that has no wheel in order to read it, and took its build tools from PyPI unpinned. It now builds only main's own source-only pins (today `pyric` alone), only while PyPI lists main's hashes for them, and with the hashed tools of `requirements-build.txt`.
- **`prepare` restores no pip cache.** Unpacking one takes in whatever another job on main saved. The CI-17 check now accepts a job without a cache if its installs set `PIP_NO_CACHE_DIR`, and refuses a cache there.

## 3. What code of the new lock can still influence in `publish`

"Taken over" now means `check`, the only job that runs the new lock.

| way | condition that stops it | state |
|---|---|---|
| Replace or delete the lock's artifact | fetched by id, digest compared with `prepare`'s output; deleted: the run is red | stopped |
| Change main's digest, the target, the image version or the action | outputs of `prepare`, which ended before | stopped |
| Put text into the pull request's body | nothing but the exit code is read from `check` | stopped |
| Something other than a number as exit code | parsed as an integer, else the run is red | stopped |
| Poison the pip cache for a later run | `prepare`, `publish` and `withdraw` restore none. No workflow job that names a secret or holds a write permission restores one (YAML scan) | stopped |
| Use a token | `contents: read`, no secret, no environment | stopped |
| Run during the compile, as a source build | see part 2 | stopped |
| Steer the resolution by a fresh release's own requirements | that release is a changed pin: 72 h, hashes, and the rule of part 1 | stopped until 72 h |
| Fail, or report a false error | no publish, or a draft; nothing merges | delays only |
| **O1. Report 0 although mypy fails** | nothing in this workflow. `tests / typing` at the head runs mypy again, but installs the same releases, which could lie there too | **open** |
| **O2. Stay unnoticed for 72 h** | nothing. The release then passes honestly, and from the merge on it is part of the lock `prepare` installs | **open** |

**O1.** The effect is a type error on main, or a ready pull request instead of a draft; the lock's bytes are not affected. The repair would be to run mypy without installing the packages whose code it reads, which changes the typing lane as well.
Carry: r13-ha-deps

**O2.** This is the limit of any waiting time. The size of the wait is the owner's choice.
Carry: dismissed: inherent to a cooldown, whose length the owner sets

## 4. Checks

| check | result |
|---|---|
| `attack.py`, `state.py` | output identical at both heads |
| `mine.py` | the two G1 rows go from accepted to refused; one other row, refused before, gives a second reason |
| `recompile.py`, uv 0.14.0, live PyPI, `pyric` built | rc 0; 1 of aiohttp's 161 hashes stays 1; homeassistant alone changed |
| `mutate.py` | 74 mutants, 0 survive; control passes |

Joined with main, no conflict. Main moved during the work, so the checks were run on both:

| check | main `dfbf802919` | main `3e0d92eee2` |
|---|---|---|
| `tests/entities.py` | rc 0 while recorded, all 3523 | rc 0, all 3523 |
| `tests/doc_claims.py` | rc 0 while recorded | rc 0 |
| `tests/class_ratchet.py`, `tests/harness_headers.py` | rc 0 while recorded | not run |
| `closure.py check --partial` over those four recordings | rc 0 | not run |
| `tests/typing_ruler.py`, `tests/structure.py`, `policy_lint.mjs` | rc 0, one commit before the last | rc 0 |
| `rules_sync.mjs --check` | rc 0, one commit before the last | not run |

- **Closures:** `closure.py affected` asks for every script, because the tool is a gate file. I recorded only the four scripts whose closure holds a file changed here. The full recording is the last round's, at `0774e16136`.
- **`mutate.py`** is changed, copy in `harness/`: 13 rows for the new code. One row was dropped, "extra marker ignored", because its line moved; the row "extras require too" covers it. It first left one survivor, `homeassistant` built from source, which now has a test.
- **Check scopes:** D5 s9 grows by 3 units, 4560 to 4563, over the cap of 4500. D5 s2 is not refused on the branch; joined with main it reads 4540, which is main's. No scope edit was made.

## To know before the review

- **A new dependency without a wheel now stops the run.** Before, a pull request was opened and held for a person. Now `prepare` is red with uv's message naming the package, and someone makes that bump by hand. That is the price of running nothing new before the seal.
- **A draft links to the run's log** instead of quoting the errors.
- **The new conditions refuse in `publish`,** so a lock that breaks them turns the run red and opens nothing.
- Decision 0011 gains one line that names the new condition. It is policy, and the workflow is code-owned.
- The dry run of the last review, part 4, still applies. In its step 2, expect `prepare` and `check` green and `publish` skipped.

## Not run

The workflow itself on GitHub, so the hand-over of the artifact by id is read from the action's source at the pinned commit, not tried. The Apps' live permissions. The scoped gate and `prepr.sh`. The red history was not read here.
