"""The kW-per-Hz map after the power meter is replaced. cwd: a tree. The old meter read 20 % low; the swap is a save and the next load."""
import os, sys
sys.path[:0]=["tests","custom_components",os.path.dirname(os.path.abspath(__file__))]
import fixer_harness as fh
from harness import FakeEntry, FakeHass
from heatpump_optimizer import coordinator as cm, fabric_learning as fl
CFG={**fh.CFG,"compressor_freq_entity":"number.hz","freq_control_mode":"control"}
TRUE=lambda hz: 0.035*hz            # kW the compressor draws at hz
def coord(power): return cm.HeatPumpOptimizerCoordinator(FakeHass(),FakeEntry(data={**CFG,"heat_pump_power_entity":power}))
a=coord("sensor.power")
for _ in range(40):
    for hz in (25.,35.,45.,55.,65.,75.,85.): a._learned.freq_map.observe(hz,0.8*TRUE(hz),20.,90.)
a._learned.cop_samples=40; a._learned._apply_cop_scale(0.8)
p=a._learned.payload()
for name,ent in (("same meter","sensor.power"),("replaced meter","sensor.new_power")):
    b=coord(ent)
    cfg=getattr(b,"_config",None) or b._ctx._config
    kept=fl.without_swapped(p,p["heat_loss_zone_entities"],fl.learner_entities(cfg))
    m=type(a._learned.freq_map).from_dict(kept.get("freq_map") or {})
    for kw in (1.5,2.0):
        hz=m.recommend(kw,20.,90.); print(f"{name}: map kept {bool(kept.get('freq_map'))}; asked {kw} kW -> {hz} Hz, which draws {TRUE(hz or 0):.2f} kW; cop scale kept {kept.get('cop_scale')} samples {kept.get('cop_samples')}")
