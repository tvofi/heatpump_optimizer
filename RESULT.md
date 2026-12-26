VERDICT: INCOMPLETE

head=29f5879b27cb59b8885d99bdaf42b9dd6fa72c4d
tree=see git rev-parse 29f5879b^{tree} (head checkout, clean index)
Decision: whether batch G is green on a real Home Assistant, on both release arms.

Arms (versions and Python from .github/workflows/nightly.yml and the composite action .github/actions/nightly-ha):
- floor: hacs.json homeassistant 2025.6.0, Python 3.13 (setup-python 3.13 in the action). Run via tools/audit/seat/nightly_ha_local.sh (docker shim; no docker daemon here).
- stable: Home Assistant 2026.12.3 (resolved from homeassistant/home-assistant:stable io.hass.version label), Python 3.13 per the action.

Setup: apt-get update rc=0; libturbojpeg installed (package libturbojpeg, 1:2.1.5) and loads (libturbojpeg.so.0). scipy and threadpoolctl come from custom_components/heatpump_optimizer/manifest.json through the shim's venv.

Results:
- floor (HA 2025.6.0): ran, 72 checks, FAILED 2 of 72: ['hb:positive_control', 'run:exit_status']. Both are the known failures of this box kind (py-spy sampler has no ptrace grant under the shim; the container exited 1, with the pycares error below). Full log: logs/nightly-ha-floor-2025.6.0.log
  FAIL hb:positive_control [a 600 ms spin read as 600.6 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3]
  FAIL run:exit_status [the container exited 1]
  Container traceback line 12: AttributeError: module 'pycares' has no attribute 'ares_query_a_result' (aiodns/pycares pair; the shim's pycares<5 fix did not hold for this run). This is the only error text in the run that is not a check line; it is recorded, not repaired here.
- stable (HA 2026.12.3): DID NOT START. Dependency resolution refused homeassistant==2026.12.3 because it requires Python>=3.14.2 and the arm's Python is 3.13.18 (nightly.yml pin). No checks ran. Log: logs/nightly-ha-stable-2026.12.3.log

Overall: VERDICT: INCOMPLETE. The stable arm could not be started on the Python version nightly.yml names, so batch G is NOT shown green on the stable arm. The floor arm's two failures are as the brief describes for this box. Not run here: a stable-arm run on Python 3.14 (a different interpreter from the pinned one; not done without the owner's say).

Arm status: logs/arms.status
