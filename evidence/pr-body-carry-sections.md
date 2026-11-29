Part of #3885 (L3, the measurement); closes nothing, since other parts of #3885 remain open.

## Unpinned sites

- `tools/ci/ghapi.py:355 CONST_SWAP`: on a self-test line, and equivalent, because the meter reads clock differences only.
- `tools/ci/ghapi.py:356 CONST_SWAP`: on a self-test line, and equivalent, because every 5xx retries alike (RETRY_5XX).
- `tools/ci/ghapi.py:367 CALL_DEL`: the deleted call is the check itself (`Meter: an answer at once sleeps nothing (null control)`). The production line it guards is killed by the hand mutant on `meter.api_s`.
- `tools/ci/ghapi.py:370 CALL_DEL`: the deleted call is the check itself (`Meter: an injected get's whole call is API time`). The production line it guards is killed by the hand mutant on `Meter.__call__`.

## Red checks

none

## Forward-carry

none

## Friction

none
