"""Metric: German sentences that name a control, sensor or option by a name no German label carries.
Hooks translations/de.json through checkenv.label. Expected 6 of 6 cited names absent, exact; null control: the real labels, 0 absent.
Perturbation: --rename adds each cited name as a label in memory -> 0.
Run: PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/german_names.py [--rename]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkenv as E
CITED = {  # cited in the text -> (key of the sentence, the label meant)
    "Steuerung der Pumpenaufgabe": ("heat_pump_mode_entity", "Steuerung der Pumpenfunktion"),
    "Wärmepumpen-Betriebssteuerung": ("frost_hold", "Steuerung der Pumpenfunktion"),
    "Wärmepumpen-Betriebssteuerung ": ("space_setpoint_power_feedback", "Steuerung der Pumpenfunktion"),
    "Model Restart Advisor": ("accuracy_drift_rolled_back", "Modellneustart-Ratgeber"),
    "schließt Warmwasser ein": ("flow_meter_entity", "Der Wärmewert (Zähler oder Durchflusssensor) schließt Warmwasser ein"),
    "Typ Verschiebung": ("heat_curve_displace_entity", "Offset (0 ist neutral, flüchtig)")}
labels = set(E._labels()) | ({c.strip() for c in CITED} if "--rename" in sys.argv else set())
absent = nulls = found = 0
for cited, (key, meant) in CITED.items():
    texts = [k for k, v in E._flat("de").items() if key in k and cited.strip() in v]
    found += bool(texts); absent += cited.strip() not in labels; nulls += meant not in labels
    print(f"{cited.strip()!r} in {texts[:1]} | label: {cited.strip() in labels} | meant {meant!r}: {meant in labels}")
print(f"RESULT cited_in_text={found} of {len(CITED)} count"); print(f"RESULT cited_absent={absent} count"); print(f"RESULT null_meant_absent={nulls} count")
