VERDICT: PASS

# ciproxy-batchf-ac02a021-nightly-stable

head=ac02a02138f9dacc3f7915d7f51e02ffccebf64b (detached, clean index)
main=not merged into this box (box checked out the head only)
decision: whether batch F is green on the stable Home Assistant arm

Command: `env -u PYTHONPATH bash tools/audit/seat/nightly_ha_local.sh 2026.12.3`, run in the head checkout, real start.
rc=0. Result: `ALL 67 checks PASSED` (`run:all_checks_ran` 67 of 67, missing none, undeclared none).

Versions:
- Home Assistant: 2026.12.3. The nightly.yml stable arm resolves its tag via `docker buildx imagetools` at run time; that could not be read from this box, so the release is the latest on PyPI. Unverified against the Docker `stable` tag.
- Python: 3.14.x (venv built with uv, python3.14). nightly.yml's setup-python is 3.13 (the host); the runner script's own venv uses 3.13, but HA 2026.12.3 requires Python >=3.14.2, so the first attempt failed at dependency resolution (RC=1, 8-line log, no check reached). That attempt is not a result. The rerun pre-built the venv on 3.14 with `homeassistant==2026.12.3` under its package_constraints.txt and then ran the same script with HPO_NIGHTLY_HA_VENV pointing at it.
- Manifest requirements (numpy, scipy>=1.10.0, threadpoolctl>=3.5.0): installed into the venv. libturbojpeg (apt package `libturbojpeg`; `libturbojpeg0` is not in this image) loads.

Caveats from the script's own header: the interpreter is the host's Python, not the image's; --cap-add is dropped, so hb:positive_control's py-spy arm is not exercised. The run passed regardless, so the arm did not fail here.

Not run: the other image arm (floor) and the mutation/slow lanes (not in this brief).
