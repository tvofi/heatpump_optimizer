VERDICT: PASS

head=f2af59f1f91d7da1d55335eae35f699adf68cf78
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
lane=nightly_ha (tools/audit/seat/nightly_ha_local.sh 2026.12.3, no Docker daemon on this box; venv Python 3.14.7, Home Assistant 2026.12.3)
nightly_ha rc=0 seconds=n/a

Checks: ALL 67 checks PASSED (run 2). Full log: ci/nightly_ha.log

Run 1 (rc=1, 2 of 11 checks failed) was not a code failure: the integration's manifest requirements scipy>=1.10.0 and threadpoolctl>=3.5.0 were missing from the venv because the wrapper's uv install hit a TLS UnknownIssuer error from the agent proxy. Both were installed with pip into the venv and the lane was re-run. Run 1 failures are kept in ci/run1_failures.txt.

Named expected scripts: nightly_ha (present). Nothing NOT RUN.
Environment notes: libturbojpeg0 is absent from this Ubuntu 24.04 index; the libturbojpeg package was installed instead. docker run was emulated by the lane's own shim.
Known lane limit (per the wrapper header): hb:positive_control py-spy arm is unavailable without --cap-add; judged on plan checks.
