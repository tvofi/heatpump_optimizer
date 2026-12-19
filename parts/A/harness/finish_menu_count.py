"""D6 docs/index.html 'The choice: three ways to finish' vs the config flow's finish menu.

Run from a worktree root:  PYTHONPATH=tests/hastub python3 <this>
Key: the menu_options config_flow.HeatPumpOptimizerConfigFlow.async_step_finish_setup returns
for a new entry (no building answered, no AI Task entity). RESULT menu_options=N; the page's
stated count is parsed from docs/index.html. mismatch=1 means the page is false.
"""
import asyncio, re, sys
from unittest import mock
sys.path.insert(0, "custom_components")
from heatpump_optimizer import config_flow, settings_index, assistant_flow

async def main():
    flow = config_flow.HeatPumpOptimizerConfigFlow()
    flow.hass = mock.MagicMock()
    flow._data = {}
    async def tm(hass, ft, step, labels):
        return dict(labels)
    with mock.patch.object(settings_index, "translated_menu", tm), \
         mock.patch.object(assistant_flow, "ai_task_available", lambda h: False):
        captured = {}
        flow.async_show_menu = lambda **kw: captured.update(kw) or kw
        await flow.async_step_finish_setup()
    return captured["menu_options"]

opts = asyncio.run(main())
page = open("docs/index.html", encoding="utf-8").read()
words = {"two": 2, "three": 3, "four": 4, "five": 5}
m = re.search(r"The choice: (\w+) ways to finish", page)
stated = words.get(m.group(1)) if m else None
print("menu:", list(opts.values()))
print(f"RESULT menu_options={len(opts)} page_states={stated} mismatch={int(stated != len(opts))}")
