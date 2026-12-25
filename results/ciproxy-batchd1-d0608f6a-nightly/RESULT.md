VERDICT: PASS

head=d0608f6a78aa0d12cc005fe601b4fa17eeb3a5b7
target=d0608f6a78aa0d12cc005fe601b4fa17eeb3a5b7
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=5e113dd9801d3e33656f6b8a70be9ce15b9380e0

Planned commands (each with its rc):
- tests/nightly_ha.py via tools/audit/seat/nightly_ha_local.sh 2026.12.3 (env -u PYTHONPATH): rc=135 seconds=

Environment notes:
- The Docker daemon is absent on this box, so homeassistant/home-assistant:2026.12.3 cannot run. The shim in nightly_ha_local.sh ran the container entrypoint in a private mount namespace instead, with a Python 3.14 venv holding homeassistant==2026.12.3 (venv.log).
- libturbojpeg0 is not a package on Ubuntu 24.04; the same runtime was installed as libturbojpeg.
- The shim drops --cap-add, so the py-spy sampler arm of hb:positive_control reads through a path without ptrace grant; the check still reports ok.
- Two logs are published whole, with host paths replaced by <tmp>, <repo>, <home>: venv.log and nightly_ha.log.

Checks: 67 of 67 ran, ALL 67 checks PASSED. No line starts with FAIL. The lines matching "docker" are the shim's docker run argv echoes.
