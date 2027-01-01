INCOMPLETE
Second review of R13-WRITE-DOOR at 9ee7ed67e60b99b547535211b98ed54e08756da6 (two commits after 9dc54796), base 4989674191b5. Reading done, probes running.

Census of service calls in custom_components at this head (own search): write_door.py:60 is the only device call. Outside it: coordinator.py:4558 weather.get_forecasts (a read), assistant_flow.py:141 ai_task.generate_data (no device), services.py async_register (no call). Every writer reaches the door: inputs.write_setpoint, pump_slots.send, pump_arbiter._send_supply, circulation._send and command, heat_curve publish_one, pump_mode.write_mode, DisinfectionSwitch (coordinator.py:2469).

Written down before the first reviewer's ref was opened, to be proven by probe next:
- C1 heat curve, offset kind: a call that raised counts against the 24 h write guard, and after recovery the curve is refused until the first stamps are a day old; the publisher answers "landed" meanwhile.
- C5 heat curve: a lost offset whose one re-send raises or is refused is counted as the second miss: a false "does not hold" warning and six hours without a re-send.
- C8 an owed write of the power switch, valve, frequency, pumps and curve is not sent on the next minute in Comfort or Boost mode.
- C2 a change made by an automation counts as a loss (named as a known limit in the change's own text, not in the user's documents).
