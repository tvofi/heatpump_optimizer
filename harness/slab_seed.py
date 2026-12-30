"""slab_seed.py ; cwd = tree. #4929: a one-zone house, floor-return sensor at 38 C; what the slab state starts from."""
import sys, asyncio, logging
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']; logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from heatpump_optimizer import presets
for em in ('radiators', 'floor'):
    for derive in (True, False):
        house = presets.BuildingPreset(heated_area_m2=140.0, lower_emitter=em, two_zone=False); mass = presets.derive(house)['slab_thermal_mass'] if derive else None
        for ret in (30.0, 38.0, 45.0):
            d = {'indoor_temp_entity': 'sensor.indoor', 'floor_return_temp_entity': 'sensor.ret', 'lower_floor_emitter': em, **({'slab_thermal_mass': mass} if derive else {})}
            h = FakeHass(); h.bus.async_fire = lambda *a, **k: None
            h.states.set('sensor.indoor', FakeState('21.0', unit='°C')); h.states.set('sensor.ret', FakeState(str(ret), unit='°C'))
            c = Coord(h, FakeEntry(data=d, entry_id='x')); asyncio.run(c._update_current_state()); p = c._ctx._thermal_params
            print(f"{em:9s} mass {'derived ' + format(mass, '.2f') if derive else 'default'} return {ret}: slab {c._current_state.slab_temperature:.1f}, notices {[i[1] for i in getattr(h, 'issues', []) if 'floor_return' in str(i[1])]}")
