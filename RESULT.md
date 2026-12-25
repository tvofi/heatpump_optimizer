VERDICT: INCOMPLETE (stopped or time limit: runs did not all finish)
head=d0608f6a78aa0d12cc005fe601b4fa17eeb3a5b7
target=d0608f6a78aa0d12cc005fe601b4fa17eeb3a5b7
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=0878b0fea1e7fafff932eb32eb53a807bf80452a
entities rc=143 seconds=1410
--- FAIL lines of entities (with 3 lines after):
--- last 40 lines of entities:
    |   ok   the ref-driven pair skips by the gate's own rule, not a vacuous run (#1211)
    |   ok   and ref-driven drivers get run.sh's own resolution (#1211)
    |   ok   a survivor triaged equivalent is off the fraction; an unmarked one stays (#1217)
    |   ok   survivor_gaps unpacks equivalent beside gaps (#1885)
    |   ok   and only an `equivalent` verdict applies, pinned line text and all (#1217)
    |   ok   a triage entry without a verdict, reason or line pin is refused (#1217)
    |   ok   the recorded triage marks the D3-07 equivalent, verdict and reason (#1217)
    |   ok   and every mark still names a mutant this tree generates, pin and all (#1217)
    |   ok   both instruments are classified: NOT_A_TEST, and not on INERT
    |   ok   the CI ratchet is classified: NOT_A_TEST, and not on INERT
    |   ok   the host probe is classified: NOT_A_TEST, and not on INERT
    |   ok   the host probe's work is the recorded work (one round's checksum)
    |   ok   every heavy tests job runs the host probe once, named for the python it installs, with a reference the ratchet prices it by
    |   ok   and the probe rule finds no step where none runs (ci-ratchet, its null control)
    |   ok   the CI ratchet is wired into a push-to-main job that never --records
    |   ok   the CI ratchet refuses a non-finite, mistyped or unknown budget row
    |   ok   the CI ratchet's main() refuses a script-run count above its budget
    |   ok   and main() passes the committed table at its own recorded count (the null control)
    |   ok   a derived metric with no budget row is a growth, not a pass
    | ci-ratchet: not counted: 3 row(s) carried by another lane's artifact (a child that inherited HPO_CI_METRICS)
    |   ok   the CI ratchet counts a lane's rows only from that lane's own artifact
    |   ok   the CI ratchet's window parser refuses an empty artifacts response by naming the fetch (a failed fetch is not an empty window)
    |   ok   and a good response still yields the same window (the null control)
    | ci-ratchet: ci-metrics-fast artifacts fetch attempt 1/4 failed: gh exited 1 after 0 byte(s): gh: HTTP 502
    | ci-ratchet: ci-metrics-fast artifacts fetch attempt 2/4 failed: gh exited 1 after 0 byte(s): gh: HTTP 502
    |   ok   the CI ratchet retries the artifacts list and uses the retry's window
    | ci-ratchet: skipping expired artifact 12 (ci-metrics-closures): gh: Artifact has expired (HTTP 404)
    |   ok   a 404 on one artifact's zip is skipped, and the rest of the window lives
    |   ok   the ci-ratchet job runs the gather and its self-test from the module
    |   ok   and the inline artifacts fetch that swallowed its own failure is gone
    |   ok   every HPO_CI_METRICS emitter keeps the file from the children it runs
    |   ok   derive_closures.sh writes its own metrics row and hands its child none
    |   ok   the CI ratchet counts no `reused` coverage row as a script run
    |   ok   the coverage floor re-validation re-measures only the scripts it reused
    |   ok   after a floor-FAIL re-validation each coverage ledger holds one row per script and no `reused` row
    |   ok   the coverage lanes' queue runs each script once, longest-timed unit first
    |   ok   the coverage stage's per/walls.tsv times every measured script and carries each reused script's base wall
    |   ok   a measured script's late-writing descendant is waited for, not recorded as nodata
    |   ok   under four lanes a lane's refused script fails the coverage stage before it writes coverage.json
    | e.json
