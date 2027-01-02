# A call that never returns in an update cycle leaves the pump switched off

Versions: v12.0.0 and the v12.0.1 tree at c30f79a4c502.

An update cycle awaits `weather.get_forecasts`, service calls to the configured outputs, and store saves without a
time limit. Home Assistant sets none on a blocking service call and starts no refresh before the last one ended. When one of them
never returns, no later cycle runs. The plan becomes stale after 90 minutes at the default interval, but the
hand-back of a stale plan runs from the cycle only, and the step tick writes nothing on a stale plan.

Measured on the fixture house: a pump the plan switched off 30 minutes before the fault is off after 30 minutes, 2 hours
and 8 hours. With the same call failing at once it follows its plan. Off returns the pump, except when the hung call is an
MQTT displace, a store save or the power switch itself. A Home Assistant stop returns it, except for the power switch.

Expected: the pump is handed back when the plan is stale, whether or not a cycle ends.
