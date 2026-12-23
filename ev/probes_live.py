"""Reviewer's live-tree probes, round 3: argument edits of the two live async_cycle calls and the live async_mode_change call."""
import runpy,sys
from pathlib import Path
src=(Path(__file__).parent/"probes_r2.py").read_text()
CO="off_restore.async_cycle(self.hass, self.entry, _ctx_of(self)._config, self._mode == MODE_OFF, stale and not fault_hold.held(self.entry))"
def call(o,s): return "off_restore.async_cycle(self.hass, self.entry, _ctx_of(self)._config, %s, %s)"%(o,s)
MODE="self._mode == MODE_OFF"; ST="stale and not fault_hold.held(self.entry)"
SH="await off_restore.async_cycle(inp.hass, entry, inp.config, off=False, stale=False, cooling=True)"
MC="_ctx_of(self)._config, self._mode, mode)"
P={"clean":[],
"no-coord-cycle":[("coordinator.py","await "+CO,"await _nothing()")],
"coord-stale-False":[("coordinator.py",CO,call(MODE,"False"))],
"coord-off-False":[("coordinator.py",CO,call("False",ST))],
"coord-both-False":[("coordinator.py",CO,call("False","False"))],
"no-cooling-cycle":[("supply_hold.py",SH,"pass")],
"no-cycle-any":[("coordinator.py","await "+CO,"await _nothing()"),("supply_hold.py",SH,"pass")],
"coord-stale-inverted":[("coordinator.py",CO,call(MODE,"not stale"))],
"modechange-new-auto":[("coordinator.py","off_restore.async_mode_change(self.hass, self.entry, "+MC,"off_restore.async_mode_change(self.hass, self.entry, _ctx_of(self)._config, self._mode, 'auto')")],
"modechange-old-off":[("coordinator.py","off_restore.async_mode_change(self.hass, self.entry, "+MC,"off_restore.async_mode_change(self.hass, self.entry, _ctx_of(self)._config, MODE_OFF, mode)")],
}
head,tail=src.split("P={",1)[0],src.split("\n}\n",1)[1]
exec(head+"\nP=PP\n"+tail,{"PP":P,"__name__":"__main__"})
