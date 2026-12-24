# Batch C: is it code-final? (ciproxy-batchc-f2a265ff-a)

head=f2a265ff0c12462354be5b684badbaf74974f538
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
tree=ef30daf46aae8d9afa3848653ce7d6e1c87230b2

Planned commands:
- python3 tests/entities.py (PYTHONPATH=tests/hastub, run whole) rc=124 (killed by 900 s timeout; hung after the ci-ratchet checks, no FAIL line printed)
- python3 tests/harness_headers.py (PYTHONPATH=tests/hastub, run whole) rc=0
- python3 -c layout/homeassistant first step: rc=0
- python3 tests/env_drift.py --install-merge-driver: rc=0 (already-installed)

Not run: comms addendum (not joined; inbox-command channel declined), python3 -I tools/audit/fold_ledger.py check, and the wave-script and instrument self-test steps (outside the named commands for this brief's scope).

VERDICT: FAIL
Reason: tests/entities.py rc=124 (timeout after 900 s); no FAIL line was printed, so the run hung rather than failing a check.

Last 40 lines of entities.log:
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
    |   ok   the CI ratchet's main() refuses a script-run count above its budget
    |   ok   and main() passes the committed table at its own recorded count (the null control)
    |   ok   a derived metric with no budget row is a growth, not a pass
    | ci-ratchet: not counted: 3 row(s) carried by another lane's artifact (a child that inherited HPO_CI_METRICS)
