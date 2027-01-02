"""Boot a real Home Assistant core in-process and load one blueprint automation."""
import asyncio, logging, os, shutil, sys, tempfile
from types import SimpleNamespace
from homeassistant import bootstrap, config_entries, core, loader
from homeassistant.const import __version__ as VERSION
from homeassistant.setup import async_setup_component

LOG = []
DELAY = 0
FROZEN = ("unavailable",)  # a service call does not bring an unavailable switch back
class Keep(logging.Handler):
    def emit(self, record):
        if record.levelno >= logging.WARNING:
            LOG.append(f"{record.levelname} {record.name}: {record.getMessage()}")
logging.getLogger().handlers[:] = [Keep()]
logging.getLogger().setLevel(logging.INFO)

async def boot(blueprint_file, name, inputs, calls, states=None, started=True, before=None):
    LOG.clear()
    cfg = tempfile.mkdtemp(prefix="ha-", dir=os.environ["PROBE_TMP"])
    os.makedirs(f"{cfg}/blueprints/automation/hpo")
    shutil.copy(blueprint_file, f"{cfg}/blueprints/automation/hpo/{name}.yaml")
    hass = core.HomeAssistant(cfg)
    hass.config.skip_pip = True
    await hass.config.async_set_time_zone("Europe/Stockholm") if hasattr(hass.config, "async_set_time_zone") else None
    loader.async_setup(hass)
    hass.config_entries = config_entries.ConfigEntries(hass, {})
    await bootstrap.async_load_base_functionality(hass)
    async def rec(call):
        calls.append((call.domain, call.service, dict(call.data)))
        if call.domain == "switch":
            if DELAY: await asyncio.sleep(DELAY)
            ids = call.data.get("entity_id")
            for e in ids if isinstance(ids, list) else [ids]:
                if hass.states.get(e) and hass.states.get(e).state not in FROZEN: hass.states.async_set(e, call.service[5:])
    for d, s in (("switch", "turn_on"), ("switch", "turn_off"), ("heatpump_optimizer", "set_mode"),
                 ("notify", "persistent_notification"), ("notify", "send_message")):
        hass.services.async_register(d, s, rec)
    for eid, (st, attrs) in (states or {}).items():
        hass.states.async_set(eid, st, attrs)
    conf = {"automation": [{"id": "a1", "alias": "probe", "use_blueprint": {"path": f"hpo/{name}.yaml", "input": inputs}}]}
    ok = await async_setup_component(hass, "automation", conf)
    await hass.async_block_till_done()
    if before:
        before(hass)
    if started:
        await hass.async_start()
        await hass.async_block_till_done()
    return SimpleNamespace(hass=hass, ok=ok, cfg=cfg)

async def put(hass, eid, st, attrs=None):
    hass.states.async_set(eid, str(st), attrs or {})
    await hass.async_block_till_done()

async def end(box):
    await box.hass.async_stop(force=True)
    shutil.rmtree(box.cfg, ignore_errors=True)
