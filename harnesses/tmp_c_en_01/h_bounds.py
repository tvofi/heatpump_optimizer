"""c_en_01 harness: numeric bounds stated in en.json options text against the code's bound.
Usage (from a tree root): PYTHONPATH=tests/hastub:. python3 h_bounds.py [ROOT] --arm comfort|aperture
Key: the bound the production symbol delivers (config_flow.option_range / const SOLAR_APERTURE_*),
never a label. Arms:
  comfort  : 'N or more' in options.step.{tuning.sections.weights,assistant}.data_description.comfort_weight
             is false when N >= option_range('comfort_weight')[1] (no value above the field max can be entered).
             null control: 'capped at X °C' in confidence_margins_enabled vs const.CONFIDENCE_MARGIN_CAP_C.
  aperture : 'between a third and double' in learning_features solar_aperture_learning_enabled is false when
             const.SOLAR_APERTURE_MIN differs from 1/3 by more than 0.01 (or MAX from 2).
             null control: 'at least N% of nameplate' in capacity_curve_enabled vs const.CAPACITY_FLOOR_FRACTION.
Prints RESULT false_rows=<n> control_false=<m>."""
import sys, os, json, re, importlib
root = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '.'
arm = sys.argv[sys.argv.index('--arm') + 1]
sys.path.insert(0, os.path.join(root, 'tests', 'hastub')); sys.path.insert(0, root)
en = json.load(open(os.path.join(root, 'custom_components/heatpump_optimizer/translations/en.json')))
o = en['options']['step']
const = importlib.import_module('custom_components.heatpump_optimizer.const')
bad = ctrl = 0
if arm == 'comfort':
    cf = importlib.import_module('custom_components.heatpump_optimizer.config_flow')
    hi = cf.option_range('comfort_weight')[1]
    for where, txt in (('tuning', o['tuning']['sections']['weights']['data_description']['comfort_weight']),
                       ('assistant', o['assistant']['data_description']['comfort_weight'])):
        m = re.search(r'(\d+(?:\.\d+)?) or more', txt)
        f = bool(m) and float(m.group(1)) >= hi
        bad += f; print(f'{where}: stated "{m.group(0) if m else None}" field max={hi} -> {"FALSE" if f else "ok"}')
    m = re.search(r'capped at (\d+(?:\.\d+)?) °C', o['tuning']['sections']['risk']['data_description']['confidence_margins_enabled'])
    c = not (m and abs(float(m.group(1)) - const.CONFIDENCE_MARGIN_CAP_C) < 1e-9); ctrl += c
    print(f'control: stated cap {m.group(1) if m else None} vs CONFIDENCE_MARGIN_CAP_C={const.CONFIDENCE_MARGIN_CAP_C} -> {"FALSE" if c else "ok"}')
elif arm == 'aperture':
    txt = o['learning_features']['sections']['model']['data_description']['solar_aperture_learning_enabled']
    words = {'a third': 1 / 3, 'half': 0.5, 'a quarter': 0.25, 'double': 2.0, 'twice': 2.0, 'triple': 3.0}
    m = re.search(r'between (.+?) and (.+?) the configured value', txt)
    lo = words.get(m.group(1).strip(), None) if m else None
    if lo is None and m:
        try: lo = float(m.group(1))
        except ValueError: lo = None
    hi = words.get(m.group(2).strip(), None) if m else None
    f = lo is None or abs(lo - const.SOLAR_APERTURE_MIN) > 0.01 or hi is None or abs(hi - const.SOLAR_APERTURE_MAX) > 0.01
    bad += f; print(f'stated [{m.group(1) if m else None}={lo}, {m.group(2) if m else None}={hi}] vs code [{const.SOLAR_APERTURE_MIN}, {const.SOLAR_APERTURE_MAX}] -> {"FALSE" if f else "ok"}')
    m = re.search(r'at least (\d+)% of nameplate', o['learning_features']['sections']['model']['data_description']['capacity_curve_enabled'])
    c = not (m and abs(float(m.group(1)) / 100 - const.CAPACITY_FLOOR_FRACTION) < 1e-9); ctrl += c
    print(f'control: stated {m.group(1) if m else None}% vs CAPACITY_FLOOR_FRACTION={const.CAPACITY_FLOOR_FRACTION} -> {"FALSE" if c else "ok"}')
print(f'RESULT false_rows={bad} control_false={ctrl}')
