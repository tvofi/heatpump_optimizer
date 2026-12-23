"""Reviewer's probe: validate_scenario_input over stored scenario sources and templates, base against head."""
import sys
sys.path.insert(0, "custom_components"); sys.path.insert(0, "tests")
import harness  # noqa
from heatpump_optimizer import const as c, scenario_offer as s
A="ABSENT"
for src in (A,None,"",*sorted(c.SCENARIO_SOURCES),"bogus",["x"]):
    for tpl in (A,*sorted(c.SCENARIO_TEMPLATES),"bogus"):
        m={c.CONF_SCENARIO_SAVINGS_ENABLED:True}
        if src!=A: m[c.CONF_SCENARIO_SOURCE]=src
        if tpl!=A: m[c.CONF_SCENARIO_TEMPLATE]=tpl
        try: r=s.validate_scenario_input(harness.FakeHass({}),m,{})
        except Exception as e: r=repr(e)[:90]
        print(src,tpl,r)
