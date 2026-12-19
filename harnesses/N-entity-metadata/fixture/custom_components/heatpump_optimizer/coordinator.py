class HeatPumpOptimizerCoordinator:
    def __init__(self, hass, entry): self.hass = hass; self.data = None
    async def _update_current_state(self): pass
    def _build_data_dict(self): return {"indoor_temperature": 21.4, "measured_energy": 3.0}
