"""equal.py <tree>: the lower floor's learner over random intervals on a real coordinator; prints every learned bit."""
import sys, asyncio, hashlib, random, math, os
from dataclasses import replace
from datetime import timedelta
root = sys.argv[1]; os.chdir(root); sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
import homeassistant.util.dt as dt
from harness import FakeHass, FakeEntry, FakeState
import heatpump_optimizer.coordinator as cm
from heatpump_optimizer.thermal_model import ThermalState
new = hasattr(cm, '_async_learn_splits')
def coord(two, sensor, ratio):
    cfg = dict(tibber_token='x', weather_entity='weather.home', indoor_temp_entity='sensor.indoor', outdoor_temp_entity='sensor.outdoor')
    st = {'sensor.indoor': FakeState('21.0', unit='°C'), 'sensor.outdoor': FakeState('-5.0', unit='°C'), 'sensor.lower': FakeState('20.0', unit='°C')}
    if two: cfg.update(upper_floor_thermal_mass=3.0, lower_floor_thermal_mass=8.0)
    if sensor: cfg['lower_floor_temp_entity'] = 'sensor.lower'
    c = cm.HeatPumpOptimizerCoordinator(FakeHass(st), FakeEntry(data=cfg))
    if new: cm._apply_split(c, 'lower', c._splits['lower']._replace(ratio=ratio))
    else: c._apply_lower_floor_loss_ratio(ratio)
    return c
def read(c):
    if new: return tuple(c._splits['lower'])
    return c._lower_floor_loss_ratio, c._lower_floor_loss_samples
for two, sensor in ((True, True), (True, False), (False, False), (False, True)):
    rng = random.Random(7); h = hashlib.sha256(); folds = 0
    for ratio in (1.0, 0.4, 2.7):
        c = coord(two, sensor, ratio)
        for i in range(60):
            out = rng.uniform(-15, 18); low = rng.uniform(17, 23); sun = rng.choice((0, 0, 0, 200))
            b = ThermalState(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=low, slab_temperature=rng.uniform(22, 30), outdoor_temperature=out, solar_radiation=sun)
            c._last_house_sample = b; c._last_house_sample_time = dt.now() - timedelta(hours=0.5)
            end = rng.choice((low + rng.gauss(0, .3), low + 3, float('nan')))
            c._current_state = replace(b, lower_floor_temperature=end); c._current_action = {'power': rng.uniform(0, 3)}
            iv = c._close_fabric_interval()
            iv = iv if iv is None else iv._replace(dt_h=0.5) if hasattr(iv, '_replace') else replace(iv, dt_h=0.5)
            was = read(c)
            got = asyncio.run(cm._async_learn_splits(c, iv) if new else c._async_learn_lower_floor_loss(iv))
            folds += read(c) != was; h.update(repr((got, read(c), c._thermal_params.lower_floor_loss_ratio)).encode())
        p = c._thermal_learning_payload(); h.update(repr((p['lower_floor_loss_ratio'], p['lower_floor_loss_samples'])).encode())
    print(f'two_zone={two!s:5} sensor={sensor!s:5} folds {folds:3d} of 180  {h.hexdigest()[:16]}')
