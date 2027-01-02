INCOMPLETE

Second reader of R13-DAY-RECORD from the home's side. Design 0fb1b3e8d2, head read: d7448ece2b. Findings as sent: FOUND.tsv. Scripts run with
`PYTHONPATH=tests:tests/hastub:<folder of these files> python3 <script>` from the root of a checkout of that head.
Known from the first reviewer and not repeated here: run time lost under the 30 s debounce, rows older than 14 days, a write after removal.

1. BLOCKING. A dead indoor sensor is recorded as a room temperature the model made up. `note_settled` takes `room` from `sample.actual_temp`;
   `_record_accuracy` (coordinator.py:7041) fills it from the state whenever an indoor entity is configured, and `house_level` (1762) answers the
   plan's own trajectory, else the held or default level, when the sensor gives no usable reading. Proven by c1_room.py (c1_room.txt).
