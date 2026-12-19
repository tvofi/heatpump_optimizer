from homeassistant.helpers import issue_registry as ir
from .issues import create_issue, set_issue, clear_issue
DOMAIN = "x"
ISSUE_A = "a_failed"

def fail(hass):
    create_issue(hass, DOMAIN, ISSUE_A, is_persistent=True, is_fixable=False)

def recover(hass):
    clear_issue(hass, ISSUE_A)

def cycle(hass, bad):
    set_issue(hass, "b_bad", bad, persistent=True)
