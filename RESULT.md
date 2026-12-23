head=9a8f81897dfe5f70a37890f79a95feff52e4156f
target=HEAD
main=c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
merged-tree=d8e812758cba2e1261fa041060feabe304010be3
scope=closures-only (all other checks at this head are GitHub's: GitHub's own lanes at this head; only tests / closures has run past 80 minutes; tests / mutation is the pin lane's)
closure-scope case=full scripts=0
derive_closures rc=0
closure-check rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes:
- scripts=0 is the scoped list, which is empty on the full arm (tests/closures.json is in the diff). The full arm recorded 45 of 45 scripts, each exit 0, in 4 lanes.
- closure-scope diff base: merge base 7aaeca63f4714c93fc586e68efb0b3bde8ec762a.
- The merge commit was rebuilt with GitHub's parent order (main first, tree unchanged), so GOLDEN_REF = HEAD^1 = main, as on a pull_request run.
- Differences from the GitHub job: python 3.14.7 (the job uses 3.13), 4 lanes (3 on CI), OPENBLAS_CORETYPE=Haswell, no-copies run while the recording was in progress.
- Published at -r2 on orchestrator inbox notes 1 and 2: the ref in the brief was already taken.
