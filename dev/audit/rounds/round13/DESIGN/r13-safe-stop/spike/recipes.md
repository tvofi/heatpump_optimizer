# Facts for the recipes of commit 4, from the makers' public documents

None is tried by us. Each recipe on the page says who tried it and when; until somebody has, it says "not tried yet", and the line in the settings check is the test at home.

**What a recipe must do:** every `turn_off` of the switch entity Home Assistant shows starts the time again; at its end the contact closes without Home Assistant; the entity shows the contact as it is, never the last order.

| relay | the time | who starts it | ends a person's own off too | source |
|---|---|---|---|---|
| Shelly, second generation and later | `toggle_after` seconds in `Switch.Set`, or `off,<seconds>` to the MQTT topic `<prefix>/command/switch:<id>` | each order that carries it. Home Assistant's own Shelly switch sends none, so a template switch (state from the Shelly's entity, `turn_off` publishes) | no | shelly-api-docs.shelly.cloud, component Switch |
| the same, by its settings | `auto_on`, `auto_on_delay` | any off, also a push on the relay | yes | the same |
| Shelly, first generation | `timer` seconds in the order ("one-shot flip-back timer"); `auto_on` in the settings | the order; any off | no; yes | shelly-api-docs.shelly.cloud, gen1 |
| Tasmota | `PulseTime<x>` 112 to 64900: seconds + 100, with `PowerOnState 5` (inverted). Every `Power<x>` "also restarts PulseTime". Inverted only from a power-up on, so unplug it once after the setting | any off | yes | tasmota.github.io, Commands |
| ESPHome | a script in `mode: restart`: `delay`, then `switch.turn_on`, run by the switch's `on_turn_off`; or on lost contact: `api.connected` with `state_subscription_only`, in an `interval` | any off; or Home Assistant's absence | the first yes, the second no | esphome.io, Script, Native API |
| Z-Wave, Zooz ZEN15, firmware 1.6 and later | parameter 33, "Auto-On Timer", 0 to 99 minutes | any off | yes | support.getzooz.com |
| Zigbee, Tuya, others | nothing established | | | |
| a helper (`input_boolean`) in front of the relay | never: an unchanged helper fires no state change, so the repeat does not reach the relay | | | `homeassistant/components/input_boolean` |

Not stated by the maker, and to be seen in the second long pause, the first in which an off is repeated: whether a Shelly's running `toggle_after` starts again on a repeated off.

**The second ESPHome form covers what no relay can**: it may also put a mode select back to heating, so a stop in a hot-water run is covered as well. It is the one to offer where the pump is steered through ESPHome.

**The form for recipes from users** (`.github/ISSUE_TEMPLATE/`, a fifth file): make and model; how it is connected; which signal goes to which entity; what to turn off on the pump; what the pump does when Home Assistant stops, tried by pulling the plug, date; may we print it: yes with your name here, yes without a name, no. Nothing is printed without that answer.

**The worked example of issue #4243** has its own last commit. Its author was asked on 1 January and told that nothing is printed until the answer comes; none had come when this was written.
