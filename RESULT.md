VERDICT: FAIL
- reason: tests/features.py exited rc=1 on an uncaught AttributeError (zone_solver.py:152 reads config.zone_shift_c on a types.SimpleNamespace that lacks it), raised in the early cut-off section after its last ok line. No FAIL line and no closing count line were produced, so the run did not complete.

head=3f8ce4bfef8f3d5d6df75428d7694d2882611710
rc=1
seconds=715
interpreter: system python3 3.14 with numpy, PYTHONPATH=tests/hastub (no venv-ci exists in the tree)
ok lines: 5459 (lines beginning with two spaces, ok, space)
closing count line: none
FAIL lines: none
AssertionError: none

Final uncaught traceback (whole), from the section 'early cut-off -- a warm room stops a space-heating pump inside the interval', after the ok line '_planned_room holds no reading past a trajectory shorter than its timestamps':

```
Traceback (most recent call last):
  File "/home/user/heatpump_optimizer/tests/features.py", line 84298, in <module>
    _ec_hot = _ec_fire(22.0)
  File "/home/user/heatpump_optimizer/tests/features.py", line 84264, in _ec_fire
    c.room(value)
    ~~~~~~^^^^^^^
  File "/home/user/heatpump_optimizer/tests/features.py", line 84255, in room
    action(ev)
    ~~~~~~^^^^
  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/early_cutoff.py", line 202, in _changed
    on_room_event(held, held.wiring, event)
    ~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/early_cutoff.py", line 352, in on_room_event
    limit = threshold(inp, now)
  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/early_cutoff.py", line 288, in threshold
    return max(_targets(inp, now)[0], *_planned_room(inp.plan, now, bool(inp.opt_config.zones))) + MARGIN_K
               ~~~~~~~~^^^^^^^^^^
  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/early_cutoff.py", line 278, in _targets
    for own in zone_configs(inp.opt_config) or (inp.opt_config,)]
               ~~~~~~~~~~~~^^^^^^^^^^^^^^^^
  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/zone_solver.py", line 210, in zone_configs
    own = tuple(replace(config, **_zone_fields(config, zone, entry)) for zone, entry in zip(config.zones, _entries(config)))
                                                                                                          ~~~~~~~~^^^^^^^^
  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/zone_solver.py", line 152, in _entries
    if shift := config.zone_shift_c:
                ^^^^^^^^^^^^^^^^^^^
AttributeError: 'types.SimpleNamespace' object has no attribute 'zone_shift_c'
```

Inherited, not this run's cause: about 25 other mid-file Traceback blocks appear in the log (first at line 107); those are handled-path output, not the terminal error. Their context was not individually checked.

Full log: features.sanitized.log in this same ref (host paths replaced by placeholders).
