"""The unreadable-mode notice over two entries, with the first clear failing. Run from the tree root."""
import sys, os, logging
sys.path[:0] = [os.getcwd()+"/tests/hastub", os.getcwd()+"/tests", os.getcwd()+"/custom_components"]
logging.disable(logging.CRITICAL)
from harness import FakeHass
from heatpump_optimizer import issues
from homeassistant.helpers import issue_registry as ir
hass = FakeHass({}); up = {}
make, drop, fail = ir.async_create_issue, ir.async_delete_issue, [0]
ir.async_create_issue = lambda h, d, i, **k: up.__setitem__(i, k.get("translation_key"))
def delete(h, d, i):
    if fail[0]: fail[0] -= 1; raise RuntimeError("registry")
    up.pop(i, None)
ir.async_delete_issue = delete
def raise_(e): issues.set_issue(hass, "pump_mode_unreadable", True, entry_id=e, translation_key="mode_" + e)
raise_("a"); fail[0] = 1
print("one entry: first clear", issues.clear_issue(hass, "pump_mode_unreadable", "a"), up, "| second", issues.clear_issue(hass, "pump_mode_unreadable", "a"), up)
raise_("a"); raise_("b")
print("two: a clears", issues.clear_issue(hass, "pump_mode_unreadable", "a"), up, "| b clears", issues.clear_issue(hass, "pump_mode_unreadable", "b"), up)
raise_("b"); raise_("a"); n = [1]; keep = ir.async_create_issue
def once(*a, **k):
    if n[0]: n[0] -= 1; raise RuntimeError("registry")
    keep(*a, **k)
ir.async_create_issue = once
print("two, re-show fails: a", issues.clear_issue(hass, "pump_mode_unreadable", "a"), up, "| retry", issues.clear_issue(hass, "pump_mode_unreadable", "a"), up, "| b clears", issues.clear_issue(hass, "pump_mode_unreadable", "b"), up)
