Fix review: blocked d1203b50c7d6eccd00631e7d2b34a4ec8a6e01b4 seat-stopped: orchestrator STOP (seat_comms CMD 1) received before step 1; no review performed

bus-nonce: e24aac4c022f3e1586bfd93fd0494a25

## Block

The seat obeyed the orchestrator's STOP command (ADDENDUM.md item 4) after setup and the review-packet render. No review step ran; this verdict carries no judgement of the code.

## Evidence

- cloud-setup.sh --check: OK.
- review_packet.py render: REFUSE head-ready (classify unreadable rc 2: GraphQL refused from this session), REFUSE red-unanswered (`gate` not named in ## Red checks), REFUSE required-red (`gate` concluded failure at d1203b50c7d6eccd00631e7d2b34a4ec8a6e01b4). Packet in ev/review-packet.md.
