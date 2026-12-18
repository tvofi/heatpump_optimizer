# P-stale-env-id: the cloud overlay carries an environment id the runner no longer has

Observed 2026-11-19: `cloud_dispatch.py --role designer --group R11-SEAM-learners --overlay s14/cloud-overlay.json` rendered `environment_id` env_01WRxrDVGyUChFCGzSXYJnaj, which does not exist. The id that works is env_01MWCXY5ByfCeQwVGRLhMrGH, the one in the published payload dispatch/designer-R11-SEAM-config. `s14/cloud-overlay.json` (last written 2026-11-14) and `cloud-overlay.json` (2026-11-04) are the candidates; the dispatch picked the first.

Cause (state c): the overlay is a hand-edited file outside the tree, and nothing at render time checks the id against the runner. A dead id publishes a valid-looking payload and fails only at the trigger.

Proposal: (1) correct s14/cloud-overlay.json now (local, overlay-only); (2) cloud_dispatch prints the id it used beside the published ref, so the orchestrator sees a change from the previous payload; (3) optionally the dispatch compares it with the id in the newest dispatch/<role>-* ref and warns on a difference. Cost: a few lines and one ls-remote.
Also: dispatch/designer-R11-SEAM-learners holds the dead id and needs a re-publish with the corrected overlay.
