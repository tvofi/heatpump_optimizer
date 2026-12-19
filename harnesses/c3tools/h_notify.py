"""notifier._inputs fires input_stale for an OPTIONAL input (pv production); the blueprint says 'a required sensor'."""
from heatpump_optimizer import notifier as N
ev=N._inputs({"input_problems":[{"input":"pv_production_entity","entity_id":"sensor.pv","problem":"stale","age_minutes":45.0,"max_age_minutes":30.0}]})
fires=len(ev); doc="a required sensor" in open("blueprints/automation/notifications.yaml").read()
print("events for optional input:",fires,"doc says required:",doc); print("MISMATCH=%d"%int(fires>0 and doc))
