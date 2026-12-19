from .thermal_model import ThermalModel
def _job(model, x):
    return model.simulate_step(x)
async def _await_process(hass, fn, *args):
    return fn(*args)
async def cycle(hass):
    return await _await_process(hass, _job, ThermalModel(), 1.0)
