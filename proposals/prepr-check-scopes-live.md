# prepr-check-scopes-live

Carry: round-end instrument triage (tooling freeze; no tracked change mid-round).

Raised by fix-3897-st on 2026-11-26, on #3897 (R11-SEAM-actuation-writes).

Symptom: `governance / instrument-self-tests` went red at f532e6f0e8 on two steps: "Show a planted owner-only canary reaching no public path of the audit pipeline" (`owner_only_channel.py`, arm `SCOPES null`) and "Show the self-tests outside tools/audit/seat/ refusing their own fixtures" (`check_scopes.py --self-test`, live arms). The bus found it only after CI ran, and it refused the reviewer dispatch.

Cause: the branch added 77 text_ledger D5 units to `tests/features.py`. With main's tree that put D5 seat s7 (`tests/f*`) at 4512 units, over `ledger.max_units` 4500, so `check_scopes.py`'s live verdict exited 1. Repaired in the PR by D5's prescribed re-cut: s7 is now `tests/features.py` alone, and `tests/finite_boundary.py` and `tests/frontend.py` move to s8.

Process state: (a) the process did not exist. `grep check_scopes tools/pr/prepr.sh tools/pr/ci_predict.py tests/run.sh` returns nothing, so no local path runs the live verdict. The unit count is a function of the text, not of a dependency edge, so no recorded closure selects it either.

Cheaper detector: the live verdict `python3 -I tools/audit/check_scopes.py --repo .` names the over-cap seat. It took about 2 to 5 minutes on the local host under load. A narrower check is cheaper still: recount only `ledger_units` for D5 and D6 seats whose files the diff touches. That needs only `text_ledger.units_of` over the touched seats' files, which is seconds.

Countermeasure proposal: a prepr step (or a `ci_predict.py` arm) that runs when the diff touches any file in a D5 or D6 ledger universe. It recomputes the per-seat units for the seats owning the touched files and refuses a seat over `max_units`, printing the seat and its count. The demonstration owed: red at f532e6f0e8 (s7 4512) and green at 6ec1a7e485 (s7 4328).

Overlay used: none needed for the detection. `owner_only_channel.py`'s 300 s per-call timeout expired twice on the loaded host (load 46-65), so a scratch copy with only `timeout=1800` ran 48/48 green and was deleted after the run.
