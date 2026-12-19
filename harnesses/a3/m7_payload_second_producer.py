"""untyped_payload_keys hole: the census has ONE producer, what ``_async_update_data`` returns. The package
also publishes ``coordinator.data`` outside the cycle -- ``_publish_uncycled`` assigns ``coord.data``
(coordinator.py:849-852), called with ``{**self.data, "insight": ..}`` at coordinator.py:10403 -- and
Home Assistant's ``async_set_updated_data(..)`` is the stock route. A key published only there is
never produced, so never untyped.

Control: a new key ``m7_probe`` added to the cycle payload in ``_build_data_dict`` -> +1.
Respelled, same key: added to the off-cycle publication at coordinator.py:10403; and published through
``self.async_set_updated_data({**self.data, "m7_probe": 1})`` at the same site -> 0 each.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m7lib as L

MERGE = "            data = {**data, **view()}\n"
SITE = '            await _publish_uncycled(self, {**self.data, "insight": self._insight_view()})\n'

arms = {
    "baseline": None,
    "control_cycle_payload": lambda r: L.edit(r, "coordinator.py", MERGE, MERGE + '        data["m7_probe"] = 1\n'),
    "off_cycle_publish": lambda r: L.edit(
        r, "coordinator.py", SITE,
        '            await _publish_uncycled(self, {**self.data, "insight": self._insight_view(), "m7_probe": 1})\n'),
    "async_set_updated_data": lambda r: L.edit(
        r, "coordinator.py", SITE, SITE + '            self.async_set_updated_data({**self.data, "m7_probe": 1})\n'),
}

if __name__ == "__main__":
    res = L.run("untyped_payload_keys", arms)
    L.verdict(res, "control_cycle_payload", ["off_cycle_publish", "async_set_updated_data"])
