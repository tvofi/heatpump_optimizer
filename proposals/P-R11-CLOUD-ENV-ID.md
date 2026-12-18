# P-R11-CLOUD-ENV-ID (round-end proposal)
cloud_dispatch.py renders environment_id env_01WRxrDVGyUChFCGzSXYJnaj (account A); RemoteTrigger on account B answers 400 environment_not_found.
Workaround: orch-claude fireprep.sh swaps job_config.ccr.environment_id to env_01MWCXY5ByfCeQwVGRLhMrGH at fire time (12 fires 2026-12-16, 0 failures since).
Permanent fix: cloud_dispatch.py reads the environment id from the firing account's overlay config instead of a constant. Process state (d): second account added under the renderer.
