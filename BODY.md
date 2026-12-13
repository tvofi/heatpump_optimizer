Hotfix. Main is red: `tests / closures` (check run 150857162454) and its roll-up `gate` (150877951365) fail on main 884ac91c80. `closure.py no-copies` prints `COPY-CLAIMED`: `tests/debug_collect.py` binds a module-level `kept`, a name production's `slab_seed.kept` now also defines, added by #4251 (merge d5151a8c3a). The test name is a local result of `debugger._kept(...)`, not a copy of production. This renames it `kept_ring` in `tests/debug_collect.py` only (3 lines), with no behaviour change.

Root cause: #4251 was merged over a concluded `tests / closures` red on its own head, which was read as queue starvation rather than a real red. Process state (b): a detector existed and fired (the PR's own `tests / closures` job), and the merge decision overrode it. The cheaper detector the merge relied on, the ciproxy, does not run `closure.py no-copies`, so its PASS said nothing about this check. Countermeasure: the orchestrator's brief is being corrected so a concluded required red is never read as starvation, and the ciproxy's coverage gap is named there.

## Head

4bcd628c71abe21427ad1132ae35cdeaa636e337

## Mutation proof

Restoring `tests/debug_collect.py` from origin/main (the name `kept`) at this head: `python3 tests/closure.py no-copies` exits 1 with `COPY-CLAIMED: tests/debug_collect.py defines 'kept', which is production's slab_seed.kept`.

## Null control

origin/main 884ac91c80: `python3 tests/closure.py no-copies` exits 1 with the same COPY-CLAIMED line (main's check run 150857162454 prints it verbatim). At this head the hotfix fixer measured `python3 tests/closure.py no-copies` exit 0 and `python3 tests/debug_collect.py` passing all 194 checks; the ciproxy at this head re-measures both.

## Figures

none

## Red checks

- `tests / closures` (main, check run 150857162454 on 884ac91c80): the red this PR fixes; at this head `closure.py no-copies` exits 0. Cheaper detector: the PR-level `tests / closures` job on #4251 already caught it; it was overridden at merge (see the root cause above). The ciproxy does not run `no-copies`; that gap is being named in the orchestrator's brief.
- `gate` (main, check run 150877951365): the roll-up of the red above; it clears with it.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
