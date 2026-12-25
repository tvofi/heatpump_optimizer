# ciproxy-batchf-0bb87ad2-nightly-floor

head=0bb87ad2d4b0f6d9bf26619873e17dd89f8e7f05 (detached checkout, clean index)
Decision: whether batch F, the release of tomorrow morning, is green on a real Home Assistant, the floor Home Assistant release.

## Floor arm
- Home Assistant: 2025.6.0 (hacs.json `homeassistant`, the floor the composite action `nightly-ha` resolves for `image: floor`)
- Python: 3.13 (`setup-python` 3.13 in `.github/actions/nightly-ha`; venv built with `uv venv -p python3.13`)
- Runner: `env -u PYTHONPATH bash tools/audit/seat/nightly_ha_local.sh 2025.6.0` (tests/nightly_ha.py, real start). Not the Docker image: the cloud seat cannot pull it; see the runner's header.
- Host pins: scipy 1.18.1, threadpoolctl 3.8.0 (as tests/requirements-ci.txt), numpy 2.5.5.
- Setup: `apt-get update` rc=0. `libturbojpeg0` is not in Ubuntu noble (`E: Unable to locate package`, rc=100, first run). `libturbojpeg` 1:2.1.5-2ubuntu2 installed rc=0 for the rerun and resolves to /lib/x86_64-linux-gnu/libturbojpeg.so.0, which loads. The first run's "LOAD_OK" was a false pass (the library path was empty and CDLL(None) loaded the main program); the rerun's check is the real one.

## Results
- Rerun (nightly_floor_rerun.log): NIGHTLY_RC=1, FAILED 3 of 67 checks:
  - `hb:positive_control` (FAIL): py-spy sampler rc=0 does not name the 600 ms spin. The runner's header says this arm fails at every head in this environment (no ptrace grant). Environmental, not attributed to the integration.
  - `run:exit_status` (FAIL): the container exited 1. Consequence of the check above.
  - `log:no_worker_exit` (FAIL): `WARNING ... [custom_components.heatpump_optimizer.log_latch] Slab estimate learning simulation failed: process worker exited rc=None: write to closed file` (2 lines, first at 23:06:48.563). Not attributed yet. Candidate causes are the local shim's stdio or a teardown race, not confirmed. The first run did not show it (its 2 reds were the same hb and exit ones).
- First run (nightly_floor_first_run.log): NIGHTLY_RC=1, FAILED 2 of 67: `hb:positive_control`, `run:exit_status`. Setup incomplete (see above).
- All other 64 checks ok in both runs, including a3 roster (84 registered), a4 unavailable/recovered, a6 corrupt stores, a9 reloads, a16 debug bundle, plan checks, and entities registered (55).
- Not run: the floor-names verify step (`tests/ha_floor.py verify`) from the composite action, which the brief did not name.

## Carry
- The `log:no_worker_exit` red is not established as an integration fault here; it needs the worker-exit path read on a host with a real stdio, or a rerun on the Docker image. Batch F is not shown green on the floor arm.

## Note
The red-history lint was not read in this box (boxlint), as the brief allows.

VERDICT: FAIL
