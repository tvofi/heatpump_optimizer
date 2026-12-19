from . import solve_gate


async def _await_optimize(hass, opt, inputs):
    return None


class Coord:
    async def async_run_optimization(self):
        if not solve_gate.begin_solve(solve_gate.gate_for(self)):
            return
        await _await_optimize(self.hass, 1, 2)
        await self._tile()

    async def _tile(self):
        if not solve_gate.admit_background(solve_gate.gate_for(self)):
            return
        await self.async_simulate({}, limited=False)

    async def async_simulate(self, overrides, limited=True):
        async with solve_gate.user_slot(solve_gate.gate_for(self), limited):
            return await _await_optimize(self.hass, 1, 2)
