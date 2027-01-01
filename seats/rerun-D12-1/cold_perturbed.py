"""D12-s1-01 by hand: the harness's own perturbation on its cold-day arm (its own run applies it to the mild day). Run from the tree root."""
import sys
from unittest import mock
sys.path.insert(0, "dev/audit/rounds/round13/D12/s1")
import dhw_off_writes as h
cfg = {**h.BASE, **h.MODES["mode select"], **h.SPACE["indoor set-point"]}
with mock.patch.object(h.pump_arbiter, "desired", h.fixed):
    low, top = h.day(cfg, "perturbed, cold", "cold")
print(f"RESULT perturbed_parked_hours_cold={low} h\nRESULT perturbed_day_max_cold={top} degC")
