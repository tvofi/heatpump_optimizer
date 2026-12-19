"""Harness: the stated bounds of two learners in de.json against what the learners deliver.

    PYTHONPATH=tests/hastub python3 ../tmp_c_de_01/learn_bounds.py [--root DIR]

Instrumented symbols: curve_learning:CurveLearner.record_day (driven 120 comfortable days, margin 1.0 K)
and coordinator:HeatPumpOptimizerCoordinator._fold_solar_aperture (driven 400 sunny steps with a large
negative residual, then 400 with a large positive one). Count key: the delivered value -- the largest
bias drop over any 7-day window (K/week), and the lowest / highest learned solar scale -- compared with
the number each de.json unit states (curve_learning_enabled sentence 1 on the learning_features and
assistant pages; solar_aperture_learning_enabled sentence 1 on both). A unit counts false when its
stated value differs from the delivered one by more than 5 %.
Null control: the upper aperture bound ('dem Doppelten' = 2.0), stated and delivered alike -> 0.
"""
import sys, os, json, re, importlib, types
from datetime import datetime, timedelta, timezone
root = os.path.abspath(sys.argv[sys.argv.index('--root') + 1] if '--root' in sys.argv else '.')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(root, 'tests/hastub'))
import numpy as np
cl = importlib.import_module('custom_components.heatpump_optimizer.curve_learning')
co = importlib.import_module('custom_components.heatpump_optimizer.coordinator')
tm = importlib.import_module('custom_components.heatpump_optimizer.thermal_model')
de = json.load(open(os.path.join(root, 'custom_components/heatpump_optimizer/translations/de.json'), encoding='utf-8'))
ld = de['options']['step']['learning_features']['sections']['model']['data_description']
ad = de['options']['step']['assistant']['data_description']
WORDS = {'sechs Zehntelgrad': 0.6, 'fünf Zehntelgrad': 0.5, 'einem halben Grad': 0.5, 'einem Drittel': 1 / 3, '0,3': 0.3, 'dem Doppelten': 2.0}
def stated(text, keys):
    for k in keys:
        if k in text: return WORDS[k]
    return None
# curve: delivered weekly cap
L = cl.CurveLearner(); t0 = datetime(2026, 1, 1, 12, tzinfo=timezone.utc); bias = []
for d in range(120):
    L.record_day(t0 + timedelta(days=d), 1.0); bias.append(L.bias)
weekly = max(bias[i] - bias[i + 7] for i in range(len(bias) - 7))
# aperture: delivered bounds
params = tm.ThermalParameters()
model = types.SimpleNamespace(compute_solar_gain=lambda irr: 1.0)
def drive(residual, steps, start):
    s = types.SimpleNamespace(_config=types.SimpleNamespace(solar_aperture_learning_enabled=True), _thermal_params=params)
    me = types.SimpleNamespace(_ctx=s, _thermal_model=model,
                               _solar_aperture={'n': 0.0, 'mx': 0.0, 'my': 0.0, 'cov': 0.0, 'var': 0.0, 'scale': start})
    rng = np.random.default_rng(1)
    for k in range(steps):
        irr = 300.0 + 200.0 * rng.random()
        me._thermal_model = types.SimpleNamespace(compute_solar_gain=lambda i: i / 100.0)
        x = irr / 100.0
        co.HeatPumpOptimizerCoordinator._fold_solar_aperture(me, types.SimpleNamespace(solar_radiation=irr), residual * x, 0.25)
    return me._solar_aperture['scale']
lo, hi = drive(-5.0, 4000, 1.0), drive(5.0, 4000, 1.0)
rows = []
for page, d in (('learning_features', ld), ('assistant', ad)):
    t = d['curve_learning_enabled']; rows.append((page + '/curve', stated(t, ['sechs Zehntelgrad', 'fünf Zehntelgrad', 'einem halben Grad']), weekly))
    t = d['solar_aperture_learning_enabled']; rows.append((page + '/aperture_low', stated(t, ['einem Drittel', '0,3']), lo))
    rows.append((page + '/aperture_high(null)', stated(t, ['dem Doppelten']), hi))
false = 0; null = 0
for name, s, v in rows:
    bad = s is None or abs(s - v) > 0.05 * max(abs(v), 1e-9)
    print(f'{name}: stated={s} delivered={v:.3f} {"FALSE" if bad else "ok"}')
    if bad and 'null' in name: null += 1
    elif bad: false += 1
print(f'RESULT false_rows={false} null_false={null} weekly_cap_k={weekly:.3f} aperture_min={lo:.3f} aperture_max={hi:.3f}')
