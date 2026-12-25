# RESULT batch D entities (round 12)

head=4a44a6f34277cbe03b5208247b718418bf136c6e
target=refs/heads/ciproxy/batchd-4a44a6f3-entities
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
tree=6ef396e50255b3f1356baecf33db7fe6151d0f5f

## Commands
setup rc=0 seconds=5
tests/entities.py (whole) rc=137 seconds=3505

## Failures
attempt 1 killed by OOM (rc 137); re-running once
attempt 2 killed by OOM (rc 137); re-running once
last 40 lines of entities.py:
    |   ok   the ledger writer may only add killed_by rows, and its job reddens a slice that did not land
    |   ok   --drain is wired: its slice from drain_pool, its pins written out, the ledger here untouched
    |   ok   mutation-ledger measures without a write grant and mutation-ledger-push writes only rows
    |   ok   a branch-ref dispatch reaches neither mutation-ledger nor mutation-ledger-push; main's schedule and dispatch reach both
    |   ok   one schedule cron, nightly.yml's; required lanes share that run (#1930 (d))
    |   ok   nightly-ha runs on schedule, on dispatch, and on a pull request whose diff touches its driver's reads, and on nothing else
    |   ok   every file nightly-ha's driver stages from outside the package is a path whose change runs nightly-ha on the pull request
    |   ok   the ledger writer's secrets are read by mutation-ledger-push alone, in the ledger environment
    |   ok   mutation-ledger-push sends one row commit on main's tip, and its diff of the measured head fails closed
    |   ok   --drain draws every unmeasured anchor before a recorded survivor on unchanged line text
    |   ok   a night's survivors are recorded by anchor and line text, and leave once pinned or edited
    |   ok   the ledger writer may also rewrite the survivor record in place, and nothing beside it
    |   ok   the nightly drain reads the survivor record and the ledger push writes it
    |   ok   every accepted gap and survivor row is owned and dated, graded offline on every lane and by date nightly
    |   ok   the nightly writer keeps a routed row's owner and since, and dates a new row unowned
    |   ok   the nightly routing step's live roster list is the newest round's live groups, red when unreadable or empty
    |   ok   the --routing board read prints the summary, proposals and expiries, and exits 1 on a refusal and 2 on a bad date
    |   ok   the nightly ledger push grades survivor routing on main after its report
    |   ok   the ledger writer's token and auth header are masked before their first use
    |   ok   a mutant is driven only by the scripts whose closure reaches its file
    |   ok   the default driver list can reach tests/manual_plan.py's module (#1225)
    |   ok   and the default list still drives nothing into a file no closure reaches
    |   ok   the driver net is the recorded gate set minus named exclusions (#1211)
    |   ok   the differential golden step is drivable as the gate drives it (#1211)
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

VERDICT: NOT RUN (tests/entities.py killed by the kernel for lack of memory, rc 137, on both attempts; no verdict on the suite)
