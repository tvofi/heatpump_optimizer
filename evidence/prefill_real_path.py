"""Drive config.device_prefill through its real first submit, so production itself stores notes; then refuse the second submit."""
import sys, asyncio
sys.path[:0] = ["custom_components", "tests", "tests/hastub", "dev/audit/harnesses"]
import r12_d6_flow_claims as h
cf, c = h.cf, h.c
need = h._step_placeholders(h._load_strings()["config"]["step"]["device_prefill"])
flow, _ = h._make_flow("config")
cf._device_records = lambda *_a: []                       # registry input only
cf.prefill_offer.qualifies = lambda _r: True              # let an empty resolution open the preview
cf.modbus_prefill.infer = lambda *_a, **_k: {c.CONF_DHW_WINDOWS: "06:00-08:00"}  # one suggestion
prev = asyncio.run(flow.async_step_device_prefill({cf._PREFILL_DEVICE: "dev1"}))
print("stored notes keys:", sorted(flow._device_prefill[1]))
print("preview", prev["type"], prev["errors"], "missing", sorted(need - set(prev["description_placeholders"])))
ref = asyncio.run(flow.async_step_device_prefill({c.CONF_DHW_WINDOWS: "nonsense"}))
print("REFUSAL", ref["type"], ref["errors"], "missing", sorted(need - set(ref["description_placeholders"])))
