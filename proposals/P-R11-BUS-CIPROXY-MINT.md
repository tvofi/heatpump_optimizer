# P-R11-BUS-CIPROXY-MINT
Gap: bus.sh's review gate returns rc 3 `bus: PENDING` while GitHub checks are queued, so under runner starvation no reviewer is minted even when ciproxy/<pr>-<head8> already reads VERDICT: PASS at that head. Measured 2026-12-16: #4295 #4298 #4308 #4314 held 30-60 min on PENDING; #4301's mutation-pins queued 2h20m.
Owner 2026-12-16: CI starvation's remedy is the cloud CI + admin merge flow.
Prototype: r11/proto/bus-ciproxy/build.py renders bus.sh with the rc-3 branch reading the ciproxy RESULT.md (head= exact, VERDICT: PASS) before printing PENDING. Null control run: #4301 (ciproxy VERDICT: FAIL) still prints PENDING.
Proposal: land the ciproxy read in tools/audit/seat/bus.sh review_gate with a self-test pair (PASS at head mints; FAIL, other head, absent stay PENDING).
