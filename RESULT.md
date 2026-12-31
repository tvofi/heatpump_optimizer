COMPLETE

Fix review: merge fb51262cbed2f7413317d38fb6cb98457ffbe910

# review-r13-ha-deps-4 (fourth round, the delta alone)

**The decision.** The second pull request may be opened and merged once v12.0.0 is out. G1 is gone, the new split holds, and compiling no longer runs a new release's code. Nothing found blocks. Automatic merging is still off, and neither O1 nor O2 has to be closed before it is switched on. The owner should first accept the waiting time in O2, which is shorter than the report says: 6 hours for Home Assistant itself, not 72.

Reviewed: `git diff 0774e16136 fb51262cbe`. Main is `3e0d92eee2`.

## 1. G1 is gone

My own harness, `harness/g1.py`: the real lock, a synthetic PyPI, the switch `on` and every clause read.

| lock | `0774e16136` | `fb51262cbe` |
|---|---|---|
| ordinary: homeassistant alone; with a new dependency and that one's own; with another pin up; with a pin down that the target names | accepted, all 4 | accepted, all 4 |
| an added pin nobody requires (4 forms) | rc 0, all 4 | rc 1, by name, all 4 |
| a pin moved down (4 forms, one a pre-release, one asked for only by another changed pin) | rc 0, all 4 | rc 1, by name, all 4 |
| two added pins that name each other | rc 0 | rc 1, both named |
| an added pin that names itself and the target | rc 0 | rc 1, by name |

At the old head, automatic merging would have accepted nine of the ten bad locks. The tenth, with the target's list unread, was refused by another clause.

## 2. The split: only the exit code gets through

I looked for a way from `check`, the only job that runs the new lock, into what `publish` reads.

| way | what stops it | how I know |
|---|---|---|
| the lock's bytes | taken by artifact id, then compared with the digest `prepare` put in its outputs | mutant 2 goes red; the action's source at the pinned commit |
| a second artifact of the same name, or the first one deleted | no artifact with that id: the action throws and the run is red | the action's source |
| other values of `check` | its only output is `mypy_rc`; `publish` reads that and the job's result | workflow; the self-test refuses a third |
| odd text as the exit code | `argparse` takes an integer; 5 other forms end the run, and a line break is printed escaped | `harness/rc-forms.txt` |
| a token | `contents: read`, no secret, no environment. The job's own runtime token reaches artifacts and caches only | workflow; the token's reach is my knowledge of GitHub, not tested |
| the cache | `prepare`, `publish` and `withdraw` restore none | workflow; mutant 5 goes red |

A single artifact fetched by id is unpacked straight into `path`, so `check` does overwrite main's lock and test the new one.

**So: no, nothing but the one exit code, and `check` failing or not finishing.** The workflow was read, not run on GitHub.

**N1, note. The cache reaches further than the report's table says.** Code in `check` can save caches for `main`. The test jobs behind `gate` restore such caches, on every pull request. So do the jobs whose artifacts `mutation-ledger-push` (nightly) and `closures-autofix` and `mutation-autofix` (tests) take before they push. No job that itself holds a secret or a write permission restores a pip cache; I scanned every workflow and found the same as the fixer. This is not new, because the old `prepare` ran the same code with the same reach. It does not touch what `publish` reads.
Carry: r13-ha-deps

## 3. Compiling builds only main's own source-only pins

`harness/compile_src.py`: uv 0.14.0, live PyPI for the real lock, and local new releases whose `setup.py` leaves a mark when it runs.

| new release | `0774e16136` | `fb51262cbe` |
|---|---|---|
| control: a new dependency with a wheel | rc 0 | rc 0 |
| a new dependency, source only | rc 0, **its code ran** | rc 1, named, not run |
| Home Assistant itself, source only | rc 0, **its code ran** | rc 1, named, not run |
| a newer source release of `pyric`, main's own source-only pin | rc 0, not run | rc 0, not run; main's version stays |

## 4. O1 and O2

**Automatic merging is off by default: yes.** An unset variable reads as `off`, and any value but exactly `on` is refused. The approver's token is made only after every condition has passed. I did not read the variable's present value.

| point | true? | close before switching on? |
|---|---|---|
| **O1**, `check` can report 0 although mypy fails | Yes. `tests / typing` installs the same releases and can be deceived in the same way; through N1, so can the other test jobs behind `gate` | **No.** It takes a malicious release, the lock's bytes stay sealed, and the direct effect is a type error on main. A release that does this is O2's case anyway |
| **O2**, a malicious release that stays unnoticed passes, and `prepare` then installs it | Yes, but **72 h is wrong for Home Assistant itself**: 6 h when PyPI, the GitHub release and the image agree, otherwise 24 h. 72 h holds for every other package | **No code change needed.** The owner should accept 6 h knowingly, or raise `TRIPLE_ORIGIN_HOURS` |

Carry: r13-ha-deps

**N2, note. The switch is not in the decision.** Decision 0011 allows this class of merge but names neither `HA_TYPING_AUTOMERGE` nor that it is off until the owner says otherwise. Only the workflow and the tool say so. One line there would settle it.
Carry: r13-ha-deps

## 5. Conditions taken away

`harness/five.py`, the control passes. Nine of ten turn a self-test red:

1. the new rule is not called
2. the digest is not compared
3. `publish` starts whatever `check` answered
4. new releases may be built from source
5. `prepare` restores a cache
6. `check` takes the artifact by name
7. an unread list vouches for an added pin
8. `check` holds a secret
10. `prepare` may use pip's cache folder (red in the CI-17 check)

**N3, note. The tenth survives:** row 9, the line `[ -n "$BASE_LOCK_SHA256" ] || die`. It is a second lock on the same door: without it, an empty digest never equals main's lock before the push, so the run stops there and pushes nothing (read, not run).
Carry: dismissed: a redundant guard whose loss pushes nothing

## 6. Joined with main `3e0d92eee2`

`git merge-tree` gives rc 0; `tests/closures.json` is resolved by its ledger driver. The delta touches four files: no `VERSION`, notes, claim file, golden, budget or `custom_components/`.

| check on the joined tree | result |
|---|---|
| `tests/entities.py` | rc 0, all 3523 |
| `tests/doc_claims.py` | rc 0, all 493 |
| `tests/typing_ruler.py`, `tests/structure.py`, `rules_sync.mjs --check` | rc 0 |

## Not run or not read

The workflow on GitHub, the Apps' live grants, the variable's value. The scoped gate, `prepr.sh` and the full closure recording were not repeated. The red history was not read here. There was no review packet, so there is no `bus-nonce` line and no packet self-audit. `g1.py`, `compile_src.py` and `five.py` are mine; `mk.py` is the second review's.
