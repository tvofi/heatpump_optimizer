# BLOCKED: R11-ADVISOR-BRACKET-DAY (fixer), base 6aee1e5b9277ca4291223fa50a1e3fd9221d8072

Question: which seat, with egress to a public day-ahead price source, records the one high-spread price day this group stores beside dev/audit/harnesses/r10_advisor_steady_bracket.py? This seat's network policy refuses every such source, so it cannot meet the group's only precondition, that the day is a recording.

Measured 2026-12-02 from this container, one `curl -sS -m 20 -o /dev/null -w '%{http_code}'` per URL, each through the agent proxy:

- https://www.elprisetjustnu.se/api/v1/prices/2024/11/06_SE4.json: CONNECT tunnel failed, response 403
- https://api.energy-charts.info/price?bzn=DE-LU&start=2024-11-06&end=2024-11-06: CONNECT tunnel failed, response 403
- https://dataportal-api.nordpoolgroup.com/api/DayAheadPrices?date=2024-11-06&market=DayAhead&deliveryArea=SE4&currency=EUR: CONNECT tunnel failed, response 403
- https://web-api.tp.entsoe.eu/api: CONNECT tunnel failed, response 403
- control, same command: https://pypi.org/simple/ 200 and https://registry.npmjs.org/ 200, so the proxy works and the 403s are a per-host policy refusal.

Not taken:

- the sdists of pynordpool 0.4.0, nordpool 0.5.1 and entsoe-py 1.0.0 on PyPI, listed with `tar tzf`, carry no recorded price response.
- a third-party repository's test fixture: the session's GitHub scope is this repository only, and a copied fixture's provenance would be the copier's.
- an edited or synthetic day, which the brief refuses (the harness's existing `peaks` series already is one).

No code is written. Unblocked by a dispatch whose environment's network policy allows one of the hosts above, or by the day's file and its provenance landing in the tree from a seat that has that egress.
