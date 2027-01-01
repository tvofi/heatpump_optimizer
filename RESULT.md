INCOMPLETE

# hotfix-r13-tibber-home (D12-s2-03, #5188)

Code and tests done on handoff-wip/r13-hotfix-tibber-home at 156367a436ca8655c59cc10465909b1976879319 (base handoff-wip/r13-hotfix-joined). The gate (GATE_SCOPE=auto) and the mutation table are RUNNING. The review can start.

- Harness (dev/audit/rounds/round13/D12/s2/sources.py): homes_subscribed_second_planned 0 on the base, 1 on the head; other rows unchanged.
- structure.py: rc 0.
- Null control: 399 answers, 254 identical, none with a subscribed first home differs.

Release note: A Tibber account whose first home has no subscription now uses the home that has one.
