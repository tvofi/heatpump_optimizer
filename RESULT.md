head=66f87cfed2132e7a22e5eb67ac97433572ef3cfe
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
job=2 of 3 (surface and closure record)

## Commands
features_surface rc=0 seconds=95
features_model rc=0 seconds=137
derive_closures rc=0 seconds=821
closure_check rc=1 seconds=0
UNDER-SCOPED lines: 1

## FAIL lines (3 after) and last 40 lines of failing logs
== closure_check rc=1
  last 40 lines:
    | UNDER-SCOPED: tests/features_surface.py really reads 2 file(s) the committed closure does not list:
    |     custom_components/heatpump_optimizer/services.yaml
    |     tests/hastub/homeassistant/components/climate.py
    | note: tests/features_surface.py lists 1 file(s) this run did not touch (safe: over-scoped)
    | 
    | 1 closure(s) are stale. Re-derive the named script:
    |     ./tests/derive_closures.sh --single <script>
    | and commit tests/closures.json. A full derive_closures.sh off
    | Linux replaces node-lane recordings; --single cannot shrink them.

VERDICT: FAIL
