Question: body_push.sh refuses REVIEW-PACKET only because the head does not merge cleanly with origin/main, and this seat's brief forbids merging origin/main (orchestrator ruling: NO MERGE-MAIN ABSORB; the merge seat owns it). Should the relay fold the body as is, or will the merge seat merge first and re-run body_push.sh?

Code head: 18dddbef6e38f9a050e1d3e321f6cefb8a200277, pushed to refs/heads/handoff/r11-d12-tank-ambient-entity-4154-battery (two commits on e78875523b: battery.build tank ambients + widened literal-room rule; a comment split).
Body: the refused body is kept at refs/heads/handoff-wip/r11-d12-tank-ambient-entity-4154-battery-body (body_push's own copy).

Refusing command: bash tools/audit/seat/body_push.sh r11-d12-tank-ambient-entity-4154-battery BODY.md
Last lines:
  review_packet: REFUSE structure: tests/structure.py refuses the head merged with main: head does not merge cleanly with origin/main: ['100644 dd9d1a546c4478d38e8d8b4d99f9c8318c73db7b 1\ttests/features_model.py', '100644 d52b40be31bf40fce2552cbb4c3a201ac8e1f199 2\ttests/features_model.py']
  review-packet handoff: no group at 18dddbef6e38, 0 live, 0 dispatched carries, 1 refused
  body_push: the review packet refuses this head at the handoff (above); answer each, push the code, then the body
  body_push: REFUSED REVIEW-PACKET

The conflict predates this seat: `git merge-tree --write-tree --name-only origin/main e78875523b` (origin/main cd983524fb) reports CONFLICT in tests/features_model.py and tests/golden/claimed_drift.txt, the same two files as at 18dddbef6e.
prepr (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1) at 18dddbef6e: only `REFUSE merged tree`, every other step ok or skipped.
