"""The valve after an options save in a house without an outdoor thermometer, through the entry's own end and start."""
src = open(__file__.replace("pV.py", "pA3.py")).read()
src = src.replace("    two = make(hass, entry, now, skip_first_solve=True, reload_handover=handed)",
  "    from heatpump_optimizer import entry_tasks\n    await entry_tasks.settled(entry)  # as async_setup_entry does before it builds the next one\n    two = make(hass, entry, now, skip_first_solve=True, reload_handover=handed)")
exec(compile(src, "pA3.py", "exec"))
