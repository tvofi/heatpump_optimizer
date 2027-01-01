INCOMPLETE

Certain so far: request_changes 76e327108faa18d0a8063f07b1a59e74af4ae56b (the rest is still being measured).

B1. A person's heating boost during a quarter planned as hot water alone is written at the LOWEST heating set-point, where the set-point entity's own maximum reads above 70 °C or does not read. `flow_anchor.asked_kw` replaces the 0 kW level whenever the plan says hot water, boost or not. Repository's own boost fixture, one pass, maximum 75 °C: merge base 55 °C, here 35 °C; no maximum: 55, here 35; return unit: 55, here 30. Same for the boost switch and the global boost mode. Maximum 60 °C: 60 on both.
Carry: #5079
