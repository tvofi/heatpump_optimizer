_c = _P2_SOURCES["coordinator.py"]
A='await _best_effort_cycle_step(self._command_valve_target, "Valve command skipped: %s")'
D="    async def _command_valve_target(self) -> None:\n"
for name, eds in {"direct unfence in _async_step_tail (control)": [(A,"await self._command_valve_target()")],
  "unfenced through a helper _async_step_tail calls": [(A,"await self._r_tail()"),(D,"    async def _r_tail(self):\n        await self._command_valve_target()\n\n"+D)]}.items():
    s=_c
    for o,n in eds:
        assert s.count(o)==1; s=s.replace(o,n)
    t={**_P2_SOURCES,"coordinator.py":s}
    print("PROBE rebuilt registry", name, sorted(_p2_fails(_p2_scan(t,_p2_registry(t)))), flush=True)
