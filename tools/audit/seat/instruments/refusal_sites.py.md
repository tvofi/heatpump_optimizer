# `refusal_sites.py`

- `refusal_sites.py` (tools/ci/) — empties one refusal at a time (a raise, a
  failing status, a `die`) and runs the tool's own self-test. `check --base
  origin/main` drives the refusals on the lines a diff wrote and holds
  `tools/ci/untested_refusals.json`, the older ones no self-test misses, to
  falling; `measure PATH` drives a whole tool and rewrites its entries; `list
  PATH` prints each site. Runs in `governance.yml`'s `instrument-self-tests`
  job. When: before pushing a change to a tool's refusal. Refusal: each
  survivor by file and line, and each touched site it could not drive. A touched
  site in a function or file named as a test is printed `BY NAME`, not refused.
