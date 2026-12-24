# `shell_hazard.py`

- `shell_hazard.py` — refuses shell hazards in tracked `tools/**/*.sh`: `--check
  [--base <ref>]` on added lines, `--check --all` on every line, `--self-test`.
  When: `prepr.sh` step 3f8 and CI's `governance / instrument-self-tests`. Rules:
  `wc-compare`, a raw `wc` count compared as a string (marker `# wc-raw: <why>`);
  `wc-stub`, a stub that pads the host `wc`'s own count;
  `early-pipe` (added lines only), under `pipefail` a pipe into `grep -q`, `-m` or
  `head` (`|| true` or `# pipe-small: <why>` passes);
  `sed-inplace`, `sed -i` with no attached suffix;
  `home-shim`, `HOME=` planted with no `PATH=` in its prefix before a command not
  known to start no python (marker `# home-ok: <why>`).
  Not seen: commands on later statements after an `export HOME=`.

## The stub host-independence rule

A shell self-test stub of a host program (`wc`) first on `PATH` asserts on what the
stub prints, so the stub's output may not depend on the host's formatting: BSD `wc`
already pads its count to width 8, and a stub that prefixed padding to the host's
output doubled it on macOS and not on Linux CI (`R10-RCA-PREPR-DARWIN-SELFTEST`).
A stub normalises the host's output (`| tr -d ' '`) and then shapes it. A stub that
calls the host program by absolute path is out of reach of a `PATH`-level emulation of
another host; bind-mount over `/usr/bin/wc` to emulate BSD. `wc-stub` and `wc-compare`
refuse the two shapes.
