# Review packet #4198
head: 4fe36f903fdc4a5c141adc7ee7864ac4c1ebccaa
base: 14c9247afee4d13e9444d694b70cf3480c39948b

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=148248207451 success
arch-score / arch-score id=148294287955 success
budget-raise-gate / budget-raise-gate id=148294340982 success
cancel-superseded id=148294352495 success
codeql id=148294287692 skipped
codeql / Analyze (actions) id=148294340227 success
codeql / Analyze (javascript-typescript) id=148294258853 success
codeql / Analyze (python) id=148294259169 success
gate id=148294286143 success
governance id=148294287648 skipped
governance / env-matrix id=148294260143 success
governance / instrument-self-tests id=148294258428 success
governance / policy-docs id=148294322440 success
governance / record id=148294258954 skipped
governance / wave-script id=148294258867 success
hassfest id=148294342959 skipped
hassfest / hassfest id=148294363432 success
kernel-points id=148294287136 skipped
pr-contract id=148294288812 skipped
pr-contract / pr-contract id=148294263941 success
prelude id=148294342193 success
sweep-self id=148295172773 skipped
tests id=148294389979 skipped
tests / arch-instrument id=148294261164 success
tests / briefs id=148294346450 success
tests / browser id=148294260587 success
tests / ci-ratchet id=148294263422 skipped
tests / claims-autofix id=148294262695 skipped
tests / closure-scope id=148294353222 success
tests / closures id=148294260556 success
tests / closures-autofix id=148294261801 skipped
tests / coverage id=148294260612 success
tests / coverage-ratchet id=148294261906 success
tests / fast (3.14, 1/4) id=148294260881 success
tests / fast (3.14, 2/4) id=148294261073 success
tests / fast (3.14, 3/4) id=148294260590 success
tests / fast (3.14, 4/4) id=148294260678 success
tests / graders-head-copy id=148294262837 success
tests / lane-proofs id=148294263215 success
tests / mutation id=148294259008 success
tests / mutation-autofix id=148294260917 skipped
tests / mutation-pins id=148294260767 skipped
tests / nightly-ha id=148294260385 skipped
tests / nightly-status id=148294258399 failure
tests / replay id=148294260659 skipped
tests / typing id=148294260594 success
validate id=148294360775 skipped
validate / validate-hacs id=148294258233 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4198's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE body item d2047f4f: dismissed:instrument behaviour outside this group's files; the hand control is in `## Mutation proof`.
CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         bash tools/audit/seat/cloud-setup.sh --kernels <killing check>
             `tools/audit/seat/cloud-setup.sh` is in the tree at this head
  ok         python3 tests/closure.py select --diff <merge-base> --workdir <dir>
             `tests/closure.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/structure.py
             `tests/structure.py` is in the tree at this head
  unverified python3 vacuous_probe.py --repo . --head HEAD --base <merge-base> --body BODY.md
             `vacuous_probe.py` does not look like a path in this tree

FIGURES: 5 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/strings.json b/custom_components/heatpump_optimizer/strings.json
index 32d72486f7..0a02842b41 100644
--- a/custom_components/heatpump_optimizer/strings.json
+++ b/custom_components/heatpump_optimizer/strings.json
@@ -226,7 +226,7 @@
           "floor_return_temp_entity": "Optional. A sensor in the floor loop itself: the water coming back from the floor loops, after any buffer tank or mixing valve. It gauges how much heat the slab is holding. Do not use the heat pump's own return sensor: on a plant with a buffer tank it reads the heat pump's circuit, far warmer than the floor, and the plan would believe the slab is already full and plan no heating. A reading more than 12 K above the room is ignored and raises a repair notice. Leave empty if there is no sensor in the floor loop.",
           "lower_floor_temp_entity": "Optional, two-zone only. A real thermometer in the lower zone. Without one the lower floor is planned and plotted at whatever the main room sensor reads, so a downstairs that runs warmer or cooler than upstairs is invisible.",
           "dhw_temp_entity": "Optional but recommended. The real tank temperature. Also lets a manual hot water boost reset the anti-legionella timer.",
-          "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate.",
+          "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate. With a wood furnace and no two-tank model, this probe is also the heat-pump side of the wood mix: without it a fire earns no credit in the plan, unless the buffer is a combi tank whose hot water probe reads.",
           "heat_pump_mode_entity": "Optional. The pump's own mode selector - cooling, heating, hot water, or a combination of two. Read only, unless Pump duty control is set to Control. A pump in a cooling or hot-water-only mode cannot heat the house, and one in a heating-only mode cannot make hot water, so without this the plan can promise heat the pump is not currently able to deliver. Left empty, the optimizer assumes the pump can do everything.",
           "heat_pump_defrost_entity": "Optional. On while the pump reverses to melt frost off the outdoor coil. The electricity bought during a defrost goes into the coil rather than into the house. Note that many pumps are only polled every few minutes, so short defrosts are missed entirely: this is a sample of defrost activity, not a stopwatch.",
           "heat_pump_online_entity": "Optional, and strongly recommended for a cloud-connected pump. On while the pump is actually reachable. A cloud integration can keep republishing its last known readings while the pump itself has dropped off the network, which leaves every other sensor looking perfectly fresh; this is the one signal that says otherwise. On a local (LAN) connection the sensors go unavailable by themselves and this adds little.",
@@ -271,7 +271,7 @@
               "lower_floor_temp_entity": "Lower floor temperature sensor"
             },
             "data_description": {
-              "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate.",
+              "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate. With a wood furnace and no two-tank model, this probe is also the heat-pump side of the wood mix: without it a fire earns no credit in the plan, unless the buffer is a combi tank whose hot water probe reads.",
               "dhw_temp_entity": "Optional but recommended. The real tank temperature. Also lets a manual hot water boost reset the anti-legionella timer.",
               "floor_return_temp_entity": "Optional. A sensor in the floor loop itself: the water coming back from the floor loops, after any buffer tank or mixing valve. It gauges how much heat the slab is holding. Do not use the heat pump's own return sensor: on a plant with a buffer tank it reads the heat pump's circuit, far warmer than the floor, and the plan would believe the slab is already full and plan no heating. A reading more than 12 K above the room is ignored and raises a repair notice. Leave empty if there is no sensor in the floor loop.",
               "heat_pump_defrost_entity": "Optional. On while the pump reverses to melt frost off the outdoor coil. The electricity bought during a defrost goes into the coil rather than into the house. Note that many pumps are only polled every few minutes, so short defrosts are missed entirely: this is a sample of defrost activity, not a stopwatch.",
@@ -677,7 +677,7 @@
               "lower_floor_temp_entity": "Lower floor temperature sensor"
             },
             "data_description": {
-              "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate.",
+              "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate. With a wood furnace and no two-tank model, this probe is also the heat-pump side of the wood mix: without it a fire earns no credit in the plan, unless the buffer is a combi tank whose hot water probe reads.",
               "dhw_temp_entity": "Optional but recommended. The real tank temperature. Also lets a manual hot water boost reset the anti-legionella timer.",
               "floor_return_temp_entity": "Optional. A sensor in the floor loop itself: the water coming back from the floor loops, after any buffer tank or mixing valve. It gauges how much heat the slab is holding. Do not use the heat pump's own return sensor: on a plant with a buffer tank it reads the heat pump's circuit, far warmer than the floor, and the plan would believe the slab is already full and plan no heating. A reading more than 12 K above the room is ignored and raises a repair notice. Leave empty if there is no sensor in the floor loop.",
               "heat_pump_switch_entity": "Optional. A switch used to turn the heat pump off during expensive hours.",
@@ -938,7 +938,7 @@
               "external_heat_detection_enabled": "Spots the tanks warming up when the heat pump is not running. While that is happening, planned electric hot water is held back — paying to heat water that is already being heated for free is the most expensive mistake available.",
               "external_heat_entity": "If you have a flue thermostat or a stove switch, use it. It is trusted over the automatic detection in both directions — it can say a fire is lit, and it can say one is not. A switch or a helper toggle stays trusted until you change it. A flue probe reporting a temperature is trusted for an hour after it last reported: a probe stuck reading hot on a flat battery would otherwise hold heating back indefinitely.",
               "external_heat_min_rise": "Raise this if normal operation triggers it. Missing a fire costs one unnecessary heating cycle; wrongly assuming one can leave you without hot water.",
-              "valve_outlet_temp_entity": "Temperature of the blended flow leaving the valve that mixes wood and heat-pump water. With the tank sensors it tells the plan how much of the heating a fire is covering right now, so electric heat can stand down by that much instead of all-or-nothing.",
+              "valve_outlet_temp_entity": "Temperature of the blended flow leaving the valve that mixes wood and heat-pump water. With the tank sensors it tells the plan how much of the heating a fire is covering right now, so electric heat can stand down by that much instead of all-or-nothing. Without the two-tank model the heat-pump side of that mix comes from the buffer tank temperature sensor: if it is not set, a fire earns no credit unless a combi tank's hot water probe reads.",
               "wood_furnace_efficiency": "Share of the wood's energy that reaches the tank, percent.",
               "wood_lighting_lead_minutes": "How long before a window where wood beats the heat pump to light the furnace, so it is past its warm-up and charging the tank as the window opens. Sets the lighting window on the Wood Cheaper Than Heat Pump sensor.",
               "wood_furnace_enabled": "Off hides the wood probes, detection and fuel price; stored values are kept. A lone 500 L tank volume does not turn this on.",
diff --git a/custom_components/heatpump_optimizer/translations/de.json b/custom_components/heatpump_optimizer/translations/de.json
index b8bde9c28a..5e13e55bcc 100644
--- a/custom_components/heatpump_optimizer/translations/de.json
+++ b/custom_components/heatpump_optimizer/translations/de.json
@@ -226,7 +226,7 @@
           "floor_return_temp_entity": "Optional. Ein Sensor im Fußbodenkreis selbst: das Wasser, das aus den Fußbodenkreisen zurückkommt, nach Pufferspeicher oder Mischventil. Damit wird geschätzt, wie viel Wärme der Estrich hält. Nicht den Rücklaufsensor der Wärmepumpe verwenden: Bei einer Anlage mit Pufferspeicher misst er den Kreis der Wärmepumpe, weit wärmer als der Boden, und der Plan hielte den Estrich für voll und plante keine Heizung. Ein Wert mehr als 12 K über dem Raum wird ignoriert und meldet einen Reparaturhinweis. Leer lassen, wenn es keinen Sensor im Fußbodenkreis gibt.",
           "lower_floor_temp_entity": "Optional, nur Zwei-Zonen. Ein echtes Thermometer in der unteren Zone. Ohne eines wird das Untergeschoss mit dem Wert des Hauptraumsensors geplant und dargestellt, sodass ein Erdgeschoss, das wärmer oder kälter ist als oben, unsichtbar bleibt.",
           "dhw_temp_entity": "Optional, aber empfohlen. Die tatsächliche Speichertemperatur. Ermöglicht außerdem, dass ein manueller Warmwasser-Boost den Legionellen-Timer zurücksetzt.",
-          "buffer_tank_temp_entity": "Optional. Wenn gesetzt, lernt die Integration, wie schnell der Pufferspeicher Wärme verliert, statt sich auf die konfigurierte Schätzung zu verlassen.",
+          "buffer_tank_temp_entity": "Optional. Wenn gesetzt, lernt die Integration, wie schnell der Pufferspeicher Wärme verliert, statt sich auf die konfigurierte Schätzung zu verlassen. Mit Holzkessel und ohne Zwei-Speicher-Modell ist dieser Fühler zudem die Wärmepumpenseite der Holzmischung: ohne ihn rechnet der Plan einem Feuer nichts an, außer der Puffer ist ein Kombispeicher, dessen Warmwasserfühler einen Wert liefert.",
           "heat_pump_mode_entity": "Optional. Die eigene Betriebsartwahl der Pumpe – Kühlen, Heizen, Warmwasser oder eine Kombination aus zwei. Nur lesend, es sei denn, die Steuerung der Pumpenaufgabe ist auf „Steuern“ gesetzt. Eine Pumpe im Kühl- oder reinen Warmwasserbetrieb kann das Haus nicht heizen, und eine im reinen Heizbetrieb kann kein Warmwasser bereiten; ohne diese Angabe kann der Plan also Wärme versprechen, die die Pumpe gerade nicht liefern kann. Bleibt das Feld leer, geht der Optimierer davon aus, dass die Pumpe alles kann.",
           "heat_pump_defrost_entity": "Optional. Ein, solange die Pumpe den Kreislauf umkehrt, um Reif vom Außenregister zu schmelzen. Der während einer Abtauung eingekaufte Strom geht ins Register statt ins Haus. Beachte, dass viele Pumpen nur alle paar Minuten abgefragt werden, sodass kurze Abtauungen völlig übersehen werden: Dies ist eine Stichprobe der Abtauaktivität, keine Stoppuhr.",
           "heat_pump_online_entity": "Optional, aber bei einer cloudverbundenen Pumpe dringend empfohlen. Ein, solange die Pumpe tatsächlich erreichbar ist. Eine Cloud-Integration kann ihre zuletzt bekannten Werte weiter veröffentlichen, obwohl die Pumpe selbst vom Netzwerk getrennt ist; dadurch wirken alle anderen Sensoren völlig aktuell, und dies ist das einzige Signal, das etwas anderes anzeigt. Bei einer lokalen Verbindung (LAN) werden die Sensoren von selbst nicht verfügbar und dies bringt wenig.",
@@ -271,7 +271,7 @@
               "lower_floor_temp_entity": "Temperatursensor Untergeschoss"
             },
             "data_description": {
-              "buffer_tank_temp_entity": "Optional. Wenn gesetzt, lernt die Integration, wie schnell der Pufferspeicher Wärme verliert, statt sich auf die konfigurierte Schätzung zu verlassen.",
+              "buffer_tank_temp_entity": "Optional. Wenn gesetzt, lernt die Integration, wie schnell der Pufferspeicher Wärme verliert, statt sich auf die konfigurierte Schätzung zu verlassen. Mit Holzkessel und ohne Zwei-Speicher-Modell ist dieser Fühler zudem die Wärmepumpenseite der Holzmischung: ohne ihn rechnet der Plan einem Feuer nichts an, außer der Puffer ist ein Kombispeicher, dessen Warmwasserfühler einen Wert liefert.",
               "dhw_temp_entity": "Optional, aber empfohlen. Die tatsächliche Speichertemperatur. Ermöglicht außerdem, dass ein manueller Warmwasser-Boost den Legionellen-Timer zurücksetzt.",
               "floor_return_temp_entity": "Optional. Ein Sensor im Fußbodenkreis selbst: das Wasser, das aus den Fußbodenkreisen zurückkommt, nach Pufferspeicher oder Mischventil. Damit wird geschätzt, wie viel Wärme der Estrich hält. Nicht den Rücklaufsensor der Wärmepumpe verwenden: Bei einer Anlage mit Pufferspeicher misst er den Kreis der Wärmepumpe, weit wärmer als der Boden, und der Plan hielte den Estrich für voll und plante keine Heizung. Ein Wert mehr als 12 K über dem Raum wird ignoriert und meldet einen Reparaturhinweis. Leer lassen, wenn es keinen Sensor im Fußbodenkreis gibt.",
               "heat_pump_defrost_entity": "Optional. Ein, solange die Pumpe den Kreislauf umkehrt, um Reif vom Außenregister zu schmelzen. Der während einer Abtauung eingekaufte Strom geht ins Register statt ins Haus. Beachte, dass viele Pumpen nur alle paar Minuten abgefragt werden, sodass kurze Abtauungen völlig übersehen werden: Dies ist eine Stichprobe der Abtauaktivität, keine Stoppuhr.",
@@ -677,7 +677,7 @@
               "lower_floor_temp_entity": "Temperatursensor Untergeschoss"
             },
             "data_description": {
-              "buffer_tank_temp_entity": "Optional. Wenn gesetzt, lernt die Integration, wie schnell der Pufferspeicher Wärme verliert, statt sich auf die konfigurierte Schätzung zu verlassen.",
+              "buffer_tank_temp_entity": "Optional. Wenn gesetzt, lernt die Integration, wie schnell der Pufferspeicher Wärme verliert, statt sich auf die konfigurierte Schätzung zu verlassen. Mit Holzkessel und ohne Zwei-Speicher-Modell ist dieser Fühler zudem die Wärmepumpenseite der Holzmischung: ohne ihn rechnet der Plan einem Feuer nichts an, außer der Puffer ist ein Kombispeicher, dessen Warmwasserfühler einen Wert liefert.",
               "dhw_temp_entity": "Optional, aber empfohlen. Die tatsächliche Speichertemperatur. Ermöglicht außerdem, dass ein manueller Warmwasser-Boost den Legionellen-Timer zurücksetzt.",
               "floor_return_temp_entity": "Optional. Ein Sensor im Fußbodenkreis selbst: das Wasser, das aus den Fußbodenkreisen zurückkommt, nach Pufferspeicher oder Mischventil. Damit wird geschätzt, wie viel Wärme der Estrich hält. Nicht den Rücklaufsensor der Wärmepumpe verwenden: Bei einer Anlage mit Pufferspeicher misst er den Kreis der Wärmepumpe, weit wärmer als der Boden, und der Plan hielte den Estrich für voll und plante keine Heizung. Ein Wert mehr als 12 K über dem Raum wird ignoriert und meldet einen Reparaturhinweis. Leer lassen, wenn es keinen Sensor im Fußbodenkreis gibt.",
               "heat_pump_switch_entity": "Optional. Ein Schalter, mit dem die Wärmepumpe in teuren Stunden ausgeschaltet wird.",
@@ -938,7 +938,7 @@
               "external_heat_detection_enabled": "Erkennt, wenn sich die Speicher erwärmen, während die Wärmepumpe nicht läuft. Solange das geschieht, wird geplantes elektrisches Warmwasser zurückgehalten – dafür zu bezahlen, Wasser zu erhitzen, das schon kostenlos erhitzt wird, wäre der teuerste mögliche Fehler.",
               "external_heat_entity": "Wenn du einen Abgasthermostat oder einen Ofenschalter hast, verwende ihn. Ihm wird mehr vertraut als der automatischen Erkennung, in beide Richtungen – er kann sagen, dass ein Feuer brennt, und auch, dass keines brennt. Einem Schalter oder Helfer-Umschalter wird vertraut, bis du ihn änderst. Einem Abgasfühler, der eine Temperatur meldet, wird eine Stunde nach seiner letzten Meldung vertraut: Ein Fühler, der mit leerer Batterie heiß anzeigt, würde die Heizung sonst unbegrenzt zurückhalten.",
               "external_heat_min_rise": "Erhöhe den Wert, wenn der Normalbetrieb ihn auslöst. Ein verpasstes Feuer kostet einen unnötigen Heizzyklus; fälschlich eines anzunehmen kann dich ohne Warmwasser lassen.",
-              "valve_outlet_temp_entity": "Temperatur des gemischten Vorlaufs, der das Ventil verlässt, das Holz- und Wärmepumpenwasser mischt. Zusammen mit den Speichersensoren sagt sie dem Plan, wie viel der Heizung ein Feuer gerade abdeckt, sodass die elektrische Heizung um genau diesen Anteil zurückfahren kann, statt ganz oder gar nicht.",
+              "valve_outlet_temp_entity": "Temperatur des gemischten Vorlaufs, der das Ventil verlässt, das Holz- und Wärmepumpenwasser mischt. Zusammen mit den Speichersensoren sagt sie dem Plan, wie viel der Heizung ein Feuer gerade abdeckt, sodass die elektrische Heizung um genau diesen Anteil zurückfahren kann, statt ganz oder gar nicht. Ohne Zwei-Speicher-Modell kommt die Wärmepumpenseite dieser Mischung vom Temperaturfühler des Pufferspeichers: fehlt er, rechnet der Plan einem Feuer nichts an, außer der Warmwasserfühler eines Kombispeichers liefert einen Wert.",
               "wood_furnace_efficiency": "Anteil der Holzenergie, der den Speicher erreicht, in Prozent.",
               "wood_lighting_lead_minutes": "Wie lange vor einem Zeitfenster, in dem Holz günstiger als die Wärmepumpe ist, der Kessel angefeuert wird, damit er die Anlaufphase hinter sich hat und den Speicher lädt, wenn das Fenster beginnt. Legt das Anfeuerfenster am Sensor „Holz günstiger als Wärmepumpe“ fest.",
               "wood_furnace_enabled": "Aus blendet die Holzfühler, die Erkennung und den Brennstoffpreis aus; gespeicherte Werte bleiben erhalten. Ein einzelnes Speichervolumen von 500 l schaltet dies nicht ein.",
diff --git a/custom_components/heatpump_optimizer/translations/en.json b/custom_components/heatpump_optimizer/translations/en.json
index 32d72486f7..0a02842b41 100644
--- a/custom_components/heatpump_optimizer/translations/en.json
+++ b/custom_components/heatpump_optimizer/translations/en.json
@@ -226,7 +226,7 @@
           "floor_return_temp_entity": "Optional. A sensor in the floor loop itself: the water coming back from the floor loops, after any buffer tank or mixing valve. It gauges how much heat the slab is holding. Do not use the heat pump's own return sensor: on a plant with a buffer tank it reads the heat pump's circuit, far warmer than the floor, and the plan would believe the slab is already full and plan no heating. A reading more than 12 K above the room is ignored and raises a repair notice. Leave empty if there is no sensor in the floor loop.",
           "lower_floor_temp_entity": "Optional, two-zone only. A real thermometer in the lower zone. Without one the lower floor is planned and plotted at whatever the main room sensor reads, so a downstairs that runs warmer or cooler than upstairs is invisible.",
           "dhw_temp_entity": "Optional but recommended. The real tank temperature. Also lets a manual hot water boost reset the anti-legionella timer.",
-          "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate.",
+          "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate. With a wood furnace and no two-tank model, this probe is also the heat-pump side of the wood mix: without it a fire earns no credit in the plan, unless the buffer is a combi tank whose hot water probe reads.",
           "heat_pump_mode_entity": "Optional. The pump's own mode selector - cooling, heating, hot water, or a combination of two. Read only, unless Pump duty control is set to Control. A pump in a cooling or hot-water-only mode cannot heat the house, and one in a heating-only mode cannot make hot water, so without this the plan can promise heat the pump is not currently able to deliver. Left empty, the optimizer assumes the pump can do everything.",
           "heat_pump_defrost_entity": "Optional. On while the pump reverses to melt frost off the outdoor coil. The electricity bought during a defrost goes into the coil rather than into the house. Note that many pumps are only polled every few minutes, so short defrosts are missed entirely: this is a sample of defrost activity, not a stopwatch.",
           "heat_pump_online_entity": "Optional, and strongly recommended for a cloud-connected pump. On while the pump is actually reachable. A cloud integration can keep republishing its last known readings while the pump itself has dropped off the network, which leaves every other sensor looking perfectly fresh; this is the one signal that says otherwise. On a local (LAN) connection the sensors go unavailable by themselves and this adds little.",
@@ -271,7 +271,7 @@
               "lower_floor_temp_entity": "Lower floor temperature sensor"
             },
             "data_description": {
-              "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate.",
+              "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate. With a wood furnace and no two-tank model, this probe is also the heat-pump side of the wood mix: without it a fire earns no credit in the plan, unless the buffer is a combi tank whose hot water probe reads.",
               "dhw_temp_entity": "Optional but recommended. The real tank temperature. Also lets a manual hot water boost reset the anti-legionella timer.",
               "floor_return_temp_entity": "Optional. A sensor in the floor loop itself: the water coming back from the floor loops, after any buffer tank or mixing valve. It gauges how much heat the slab is holding. Do not use the heat pump's own return sensor: on a plant with a buffer tank it reads the heat pump's circuit, far warmer than the floor, and the plan would believe the slab is already full and plan no heating. A reading more than 12 K above the room is ignored and raises a repair notice. Leave empty if there is no sensor in the floor loop.",
               "heat_pump_defrost_entity": "Optional. On while the pump reverses to melt frost off the outdoor coil. The electricity bought during a defrost goes into the coil rather than into the house. Note that many pumps are only polled every few minutes, so short defrosts are missed entirely: this is a sample of defrost activity, not a stopwatch.",
@@ -677,7 +677,7 @@
               "lower_floor_temp_entity": "Lower floor temperature sensor"
             },
             "data_description": {
-              "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate.",
+              "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate. With a wood furnace and no two-tank model, this probe is also the heat-pump side of the wood mix: without it a fire earns no credit in the plan, unless the buffer is a combi tank whose hot water probe reads.",
               "dhw_temp_entity": "Optional but recommended. The real tank temperature. Also lets a manual hot water boost reset the anti-legionella timer.",
               "floor_return_temp_entity": "Optional. A sensor in the floor loop itself: the water coming back from the floor loops, after any buffer tank or mixing valve. It gauges how much heat the slab is holding. Do not use the heat pump's own return sensor: on a plant with a buffer tank it reads the heat pump's circuit, far warmer than the floor, and the plan would believe the slab is already full and plan no heating. A reading more than 12 K above the room is ignored and raises a repair notice. Leave empty if there is no sensor in the floor loop.",
               "heat_pump_switch_entity": "Optional. A switch used to turn the heat pump off during expensive hours.",
@@ -938,7 +938,7 @@
               "external_heat_detection_enabled": "Spots the tanks warming up when the heat pump is not running. While that is happening, planned electric hot water is held back — paying to heat water that is already being heated for free is the most expensive mistake available.",
               "external_heat_entity": "If you have a flue thermostat or a stove switch, use it. It is trusted over the automatic detection in both directions — it can say a fire is lit, and it can say one is not. A switch or a helper toggle stays trusted until you change it. A flue probe reporting a temperature is trusted for an hour after it last reported: a probe stuck reading hot on a flat battery would otherwise hold heating back indefinitely.",
               "external_heat_min_rise": "Raise this if normal operation triggers it. Missing a fire costs one unnecessary heating cycle; wrongly assuming one can leave you without hot water.",
-              "valve_outlet_temp_entity": "Temperature of the blended flow leaving the valve that mixes wood and heat-pump water. With the tank sensors it tells the plan how much of the heating a fire is covering right now, so electric heat can stand down by that much instead of all-or-nothing.",
+              "valve_outlet_temp_entity": "Temperature of the blended flow leaving the valve that mixes wood and heat-pump water. With the tank sensors it tells the plan how much of the heating a fire is covering right now, so electric heat can stand down by that much instead of all-or-nothing. Without the two-tank model the heat-pump side of that mix comes from the buffer tank temperature sensor: if it is not set, a fire earns no credit unless a combi tank's hot water probe reads.",
               "wood_furnace_efficiency": "Share of the wood's energy that reaches the tank, percent.",
               "wood_lighting_lead_minutes": "How long before a window where wood beats the heat pump to light the furnace, so it is past its warm-up and charging the tank as the window opens. Sets the lighting window on the Wood Cheaper Than Heat Pump sensor.",
               "wood_furnace_enabled": "Off hides the wood probes, detection and fuel price; stored values are kept. A lone 500 L tank volume does not turn this on.",
diff --git a/custom_components/heatpump_optimizer/translations/sv.json b/custom_components/heatpump_optimizer/translations/sv.json
index 2876e01cdf..af7332132b 100644
--- a/custom_components/heatpump_optimizer/translations/sv.json
+++ b/custom_components/heatpump_optimizer/translations/sv.json
@@ -226,7 +226,7 @@
           "floor_return_temp_entity": "Valfri. En givare i själva golvslingan: vattnet som kommer tillbaka från golvslingorna, efter ackumulatortank eller shuntventil. Den används för att uppskatta hur mycket värme plattan håller. Använd inte värmepumpens egen returgivare: i en anläggning med ackumulatortank mäter den värmepumpens krets, långt varmare än golvet, och planen skulle tro att plattan redan är full och inte planera någon värme. Ett värde mer än 12 K över rummet ignoreras och ger ett reparationsmeddelande. Lämna tomt om det inte finns någon givare i golvslingan.",
           "lower_floor_temp_entity": "Valfritt, endast tvåzonsläge. En riktig givare på nedre plan. Utan en sådan planeras och ritas nedre plan efter vad rumsgivaren visar, så ett nedre plan som är varmare eller kallare än övre plan syns inte.",
           "dhw_temp_entity": "Valfritt men rekommenderas. Beredarens verkliga temperatur. Gör också att en manuell varmvattenkörning nollställer legionellatimern.",
-          "buffer_tank_temp_entity": "Valfritt. När den anges lär sig integrationen hur snabbt buffertanken svalnar i stället för att förlita sig på det konfigurerade värdet.",
+          "buffer_tank_temp_entity": "Valfritt. När den anges lär sig integrationen hur snabbt buffertanken svalnar i stället för att förlita sig på det konfigurerade värdet. Med vedpanna och utan tvåtanksmodellen är givaren också värmepumpssidan i vedblandningen: utan den ger en brasa ingen avräkning i planen, om inte bufferten är en kombitank vars varmvattengivare ger ett värde.",
           "heat_pump_mode_entity": "Valfritt. Pumpens eget lägesval - kyla, värme, varmvatten eller en kombination av två. Läses bara av, om inte Styrning av pumpens uppgift står på Styrning. En pump som står i kylläge eller enbart varmvatten kan inte värma huset, och en som står i enbart värmeläge kan inte göra varmvatten. Utan det här kan planen alltså lova värme som pumpen just då inte kan leverera. Lämnas fältet tomt antar optimeringen att pumpen klarar allt.",
           "heat_pump_defrost_entity": "Valfritt. På medan pumpen vänder cykeln för att smälta bort frost från utomhusbatteriet. Elen som köps under en avfrostning går till batteriet i stället för in i huset. Tänk på att många pumpar bara avfrågas med några minuters mellanrum, så korta avfrostningar missas helt: det här är ett stickprov på avfrostning, inte ett tidtagarur.",
           "heat_pump_online_entity": "Valfritt, men varmt rekommenderat för en molnansluten pump. På medan pumpen faktiskt går att nå. En molnintegration kan fortsätta publicera sina senast kända värden medan pumpen själv har tappat nätverket, vilket får alla andra givare att se alldeles färska ut. Det här är den enda signal som avslöjar det. Vid lokal anslutning (LAN) blir givarna otillgängliga av sig själva och fältet tillför då lite.",
@@ -271,7 +271,7 @@
               "lower_floor_temp_entity": "Givare för temperaturen på nedre plan"
             },
             "data_description": {
-              "buffer_tank_temp_entity": "Valfritt. När den anges lär sig integrationen hur snabbt buffertanken svalnar i stället för att förlita sig på det konfigurerade värdet.",
+              "buffer_tank_temp_entity": "Valfritt. När den anges lär sig integrationen hur snabbt buffertanken svalnar i stället för att förlita sig på det konfigurerade värdet. Med vedpanna och utan tvåtanksmodellen är givaren också värmepumpssidan i vedblandningen: utan den ger en brasa ingen avräkning i planen, om inte bufferten är en kombitank vars varmvattengivare ger ett värde.",
               "dhw_temp_entity": "Valfritt men rekommenderas. Beredarens verkliga temperatur. Gör också att en manuell varmvattenkörning nollställer legionellatimern.",
               "floor_return_temp_entity": "Valfri. En givare i själva golvslingan: vattnet som kommer tillbaka från golvslingorna, efter ackumulatortank eller shuntventil. Den används för att uppskatta hur mycket värme plattan håller. Använd inte värmepumpens egen returgivare: i en anläggning med ackumulatortank mäter den värmepumpens krets, långt varmare än golvet, och planen skulle tro att plattan redan är full och inte planera någon värme. Ett värde mer än 12 K över rummet ignoreras och ger ett reparationsmeddelande. Lämna tomt om det inte finns någon givare i golvslingan.",
               "heat_pump_defrost_entity": "Valfritt. På medan pumpen vänder cykeln för att smälta bort frost från utomhusbatteriet. Elen som köps under en avfrostning går till batteriet i stället för in i huset. Tänk på att många pumpar bara avfrågas med några minuters mellanrum, så korta avfrostningar missas helt: det här är ett stickprov på avfrostning, inte ett tidtagarur.",
@@ -677,7 +677,7 @@
               "lower_floor_temp_entity": "Givare för temperaturen på nedre plan"
             },
             "data_description": {
-              "buffer_tank_temp_entity": "Valfritt. När den anges lär sig integrationen hur snabbt buffertanken svalnar i stället för att förlita sig på det konfigurerade värdet.",
+              "buffer_tank_temp_entity": "Valfritt. När den anges lär sig integrationen hur snabbt buffertanken svalnar i stället för att förlita sig på det konfigurerade värdet. Med vedpanna och utan tvåtanksmodellen är givaren också värmepumpssidan i vedblandningen: utan den ger en brasa ingen avräkning i planen, om inte bufferten är en kombitank vars varmvattengivare ger ett värde.",
               "dhw_temp_entity": "Valfritt men rekommenderas. Beredarens verkliga temperatur. Gör också att en manuell varmvattenkörning nollställer legionellatimern.",
               "floor_return_temp_entity": "Valfri. En givare i själva golvslingan: vattnet som kommer tillbaka från golvslingorna, efter ackumulatortank eller shuntventil. Den används för att uppskatta hur mycket värme plattan håller. Använd inte värmepumpens egen returgivare: i en anläggning med ackumulatortank mäter den värmepumpens krets, långt varmare än golvet, och planen skulle tro att plattan redan är full och inte planera någon värme. Ett värde mer än 12 K över rummet ignoreras och ger ett reparationsmeddelande. Lämna tomt om det inte finns någon givare i golvslingan.",
               "heat_pump_switch_entity": "Valfritt. En strömbrytare som används för att stänga av värmepumpen under dyra timmar.",
@@ -938,7 +938,7 @@
               "external_heat_detection_enabled": "Upptäcker att tankarna blir varmare utan att värmepumpen går. Under tiden hålls planerad eldriven varmvattenberedning tillbaka — att betala för att värma vatten som redan värms gratis är det dyraste misstag som finns.",
               "external_heat_entity": "Har du en rökgastermostat eller en brytare på pannan, använd den. Den litas på framför den automatiska upptäckten åt båda hållen — den kan säga att en eld brinner, och den kan säga att den inte gör det. En brytare eller ett hjälpobjekt litas på tills du ändrar det. En rökgasgivare som rapporterar en temperatur litas på i en timme efter sin senaste rapport: en givare som fastnat på ett högt värde med tomt batteri skulle annars hålla tillbaka värmen i all evighet.",
               "external_heat_min_rise": "Höj om normal drift utlöser den. Att missa en brasa kostar en onödig uppvärmningscykel; att felaktigt anta en kan lämna dig utan varmvatten.",
-              "valve_outlet_temp_entity": "Temperaturen på det blandade flödet som lämnar ventilen som blandar ved- och värmepumpsvatten. Tillsammans med tankgivarna talar den om hur stor del av uppvärmningen en brasa täcker just nu, så att elvärmen kan stå tillbaka lika mycket i stället för allt eller inget.",
+              "valve_outlet_temp_entity": "Temperaturen på det blandade flödet som lämnar ventilen som blandar ved- och värmepumpsvatten. Tillsammans med tankgivarna talar den om hur stor del av uppvärmningen en brasa täcker just nu, så att elvärmen kan stå tillbaka lika mycket i stället för allt eller inget. Utan tvåtanksmodellen läses blandningens värmepumpssida från buffertankens temperaturgivare: saknas den ger en brasa ingen avräkning, om inte en kombitanks varmvattengivare ger ett värde.",
               "wood_furnace_efficiency": "Andel av vedens energi som når tanken, i procent.",
               "wood_lighting_lead_minutes": "Hur långt innan ett fönster där ved är billigare än värmepumpen pannan ska tändas, så att den är förbi uppeldningen och laddar tanken när fönstret börjar. Styr tändfönstret på sensorn Ved billigare än värmepump.",
               "wood_furnace_enabled": "Av döljer vedgivare, detektering och bränslepris; sparade värden ligger kvar. En ensam volym på 500 L slår inte på detta.",
diff --git a/dev/programme/delivery/4198.md b/dev/programme/delivery/4198.md
new file mode 100644
index 0000000000..4fd018ce5d
--- /dev/null
+++ b/dev/programme/delivery/4198.md
@@ -0,0 +1 @@
+- [#4198](https://github.com/tvofi/heatpump_optimizer/pull/4198) — **open**, R11-D12-WOOD-MIX-PROBE-TEXT: r11 d12 wood mix probe text (R11-D12-WOOD-MIX-PROBE-TEXT)
diff --git a/tests/doc_claims.py b/tests/doc_claims.py
index 1c37e00736..6b010fe05f 100644
--- a/tests/doc_claims.py
+++ b/tests/doc_claims.py
@@ -5064,6 +5064,50 @@ def menu_title_mismatches(strings: dict) -> tuple[int, list[str]]:
     return pairs, bad
 
 
+#: R11-D12-WOOD-MIX-PROBE-TEXT (design W5): per language, its two-tank-model term, wood term and buffer-tank term.
+_WOOD_MIX_TERMS = {"en": ("two-tank model", "wood", "buffer tank"), "sv": ("tvåtanksmodellen", "ved", "buffertank"),
+                   "de": ("Zwei-Speicher-Modell", "Holz", "Pufferspeicher")}
+
+
+def _json_dicts(node):
+    if isinstance(node, dict):
+        yield node
+        for v in node.values():
+            yield from _json_dicts(v)
+
+
+def wood_mix_probe_text_gaps(rel: str, cat: dict) -> list:
+    """The (catalogue, defect) pairs one catalogue leaves open (R11-D12-WOOD-MIX-PROBE-TEXT)."""
+    lang = "en" if rel == "strings.json" else rel.rsplit("/", 1)[1].removesuffix(".json")
+    terms = _WOOD_MIX_TERMS.get(lang)
+    descs = {key: [n["data_description"][key].casefold() for n in _json_dicts(cat)
+                   if isinstance(n.get("data_description"), dict) and key in n["data_description"]]
+             for key in ("buffer_tank_temp_entity", "valve_outlet_temp_entity")}
+    two, wood, buf = (t.casefold() for t in terms or ("", "", ""))
+    return [(rel, what) for what, ok in (
+        ("no terms for language %r" % lang, terms is not None),
+        ("a description key missing", all(descs.values())),
+        ("buffer description silent on the wood mix off the two-tank model",
+         terms is not None and all(two in d and wood in d for d in descs["buffer_tank_temp_entity"])),
+        ("valve-outlet description does not name the buffer probe off the two-tank model",
+         terms is not None and all(two in d and buf in d for d in descs["valve_outlet_temp_entity"]))) if not ok]
+
+
+def check_wood_mix_probe_text() -> None:
+    """Off the two-tank model a wood install's mix credit needs the buffer probe (or a combi tank's hot-water probe).
+
+    The behaviour is pinned by tests/features.py's R11-D12-wood-hp-tank-probe matrix (every non-two-tank cell with no
+    buffer probe reads hp_tank_temp None: no free heat, no wood energy); this pins that both setup descriptions say so,
+    in strings.json and every shipped catalogue, matched case-blind. A shipped language missing from the table fails.
+    """
+    R.section("R11-D12-WOOD-MIX-PROBE-TEXT: the wood mix's buffer-probe role is named at setup")
+    off = [bad for rel in ("strings.json", *SHIPPED_CATALOGUES)
+           for bad in wood_mix_probe_text_gaps(rel, json.loads((PKG / rel).read_text("utf-8")))]
+    R.check("R11-D12-WOOD-MIX-PROBE-TEXT: the buffer-probe and valve-outlet descriptions name the buffer probe as the wood "
+            "mix's cold side off the two-tank model, in strings.json and every shipped catalogue",
+            len(SHIPPED_CATALOGUES) >= 3 and not off, "catalogues=%r off=%r" % (SHIPPED_CATALOGUES, off))
+
+
 def check_docs_strings_residue() -> None:
     R.section("reader text against the code that produces it (R10-DOCS-STRINGS-RESIDUE carries 5 to 13)")
     import inspect
@@ -5829,6 +5873,7 @@ def main() -> int:
     check_late_delta_claims()
     check_flow_text_claims()
     check_docs_strings_residue()
+    check_wood_mix_probe_text()
     check_stateless()
     check_combi_dhw_split()
     check_ha_free_imports()

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
