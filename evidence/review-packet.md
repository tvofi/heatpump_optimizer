# Review packet #4003
head: 16983f3dc827be01eaaeeda2f2cb23bd31a8ffd3
base: 9ad238f10823b13f1b240be891499732e53b0713

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=143218343432 success
arch-score / arch-score id=143218125595 success
arm id=143217632932 skipped
budget-raise-gate / budget-raise-gate id=143218125958 success
cancel-superseded id=143217641917 success
codeql id=143218127696 skipped
codeql / Analyze (actions) id=143218014007 success
codeql / Analyze (javascript-typescript) id=143218013998 success
codeql / Analyze (python) id=143218013985 success
gate id=143219912661 failure
governance id=143218127702 skipped
governance / env-matrix id=143218014095 in_progress
governance / instrument-self-tests id=143218014092 in_progress
governance / policy-docs id=143218014152 success
governance / record id=143218015724 skipped
governance / wave-script id=143218014191 success
hassfest id=143218127716 skipped
hassfest / hassfest id=143218014009 success
kernel-points id=143218126952 skipped
pr-contract id=143219914748 skipped
prelude id=143217642427 success
sweep-self id=143220344665 skipped
tests id=143218127258 skipped
tests / arch-instrument id=143218861489 success
tests / briefs id=143218014000 success
tests / browser id=143218861347 in_progress
tests / closure-scope id=143218014055 success
tests / closures id=143218861554 in_progress
tests / coverage id=143218861452 in_progress
tests / fast (3.14, 1/4) id=143218861506 in_progress
tests / fast (3.14, 2/4) id=143218861539 in_progress
tests / fast (3.14, 3/4) id=143218861540 in_progress
tests / fast (3.14, 4/4) id=143218861586 in_progress
tests / mutation id=143218014098 success
tests / mutation-autofix id=143219164491 skipped
tests / mutation-pins id=143219164257 skipped
tests / nightly-ha id=143218863769 skipped
tests / nightly-status id=143218014089 success
tests / replay id=143218863731 skipped
tests / typing id=143218861424 success
validate id=143218127781 skipped
validate / validate-hacs id=143218013916 success

## Refusals
introduced-red: unreadable: head governance / instrument-self-tests job 143218014092: in_progress has not concluded: an introduced red cannot be ruled out (fail closed)

## Advisories
required-wait: required context `gate` reads concluded failure at 16983f3dc827be01eaaeeda2f2cb23bd31a8ffd3 in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses

## carry_audit at the head
NOTE body item dec1d2cc: dismissed:the brief offers the fetch as the alternative
CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         D=$(mktemp -d); python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"; cat "$D/scope.txt"
             `tests/closure.py` is in the tree at this head
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) PYTHONPATH=tests/hastub ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         tests/gate_lock.py
             `tests/gate_lock.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         node tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  ok         NODE_OPTIONS=--max-old-space-size=8192 node tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  ok         python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head

FIGURES: 10 resolved, 0 not verified, 0 refused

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
index 054210d676..7ccb56a1ed 100644
--- a/custom_components/heatpump_optimizer/strings.json
+++ b/custom_components/heatpump_optimizer/strings.json
@@ -230,7 +230,7 @@
           "heat_pump_mode_entity": "Optional. The pump's own mode selector - cooling, heating, hot water, or a combination of two. Read only, unless Pump duty control is set to Control. A pump in a cooling or hot-water-only mode cannot heat the house, and one in a heating-only mode cannot make hot water, so without this the plan can promise heat the pump is not currently able to deliver. Left empty, the optimizer assumes the pump can do everything.",
           "heat_pump_defrost_entity": "Optional. On while the pump reverses to melt frost off the outdoor coil. The electricity bought during a defrost goes into the coil rather than into the house. Note that many pumps are only polled every few minutes, so short defrosts are missed entirely: this is a sample of defrost activity, not a stopwatch.",
           "heat_pump_online_entity": "Optional, and strongly recommended for a cloud-connected pump. On while the pump is actually reachable. A cloud integration can keep republishing its last known readings while the pump itself has dropped off the network, which leaves every other sensor looking perfectly fresh; this is the one signal that says otherwise. On a local (LAN) connection the sensors go unavailable by themselves and this adds little.",
-          "heat_pump_fault_entity": "Optional. On while the pump is reporting a fault. The optimizer pauses its learning while it is on. Without a Fault text entity, each fault's start and end are kept for Download diagnostics, with a numeric reading's code in hex."
+          "heat_pump_fault_entity": "Optional. On while the pump is reporting a fault. The optimizer pauses its learning while it is on. Without a Fault text entity, each fault's start and end are kept for Download diagnostics, with a numeric reading's code in hex. With Fault hold on (the default), a fault on for 10 minutes also suspends actuation until it clears."
         },
         "sections": {
           "indoor": {
@@ -275,7 +275,7 @@
               "dhw_temp_entity": "Optional but recommended. The real tank temperature. Also lets a manual hot water boost reset the anti-legionella timer.",
               "floor_return_temp_entity": "Optional. A sensor in the floor loop itself: the water coming back from the floor loops, after any buffer tank or mixing valve. It gauges how much heat the slab is holding. Do not use the heat pump's own return sensor: on a plant with a buffer tank it reads the heat pump's circuit, far warmer than the floor, and the plan would believe the slab is already full and plan no heating. A reading more than 12 K above the room is ignored and raises a repair notice. Leave empty if there is no sensor in the floor loop.",
               "heat_pump_defrost_entity": "Optional. On while the pump reverses to melt frost off the outdoor coil. The electricity bought during a defrost goes into the coil rather than into the house. Note that many pumps are only polled every few minutes, so short defrosts are missed entirely: this is a sample of defrost activity, not a stopwatch.",
-              "heat_pump_fault_entity": "Optional. On while the pump is reporting a fault. The optimizer pauses its learning while it is on. Without a Fault text entity, each fault's start and end are kept for Download diagnostics, with a numeric reading's code in hex.",
+              "heat_pump_fault_entity": "Optional. On while the pump is reporting a fault. The optimizer pauses its learning while it is on. Without a Fault text entity, each fault's start and end are kept for Download diagnostics, with a numeric reading's code in hex. With Fault hold on (the default), a fault on for 10 minutes also suspends actuation until it clears.",
               "heat_pump_mode_entity": "Optional. The pump's own mode selector - cooling, heating, hot water, or a combination of two. Read only, unless Pump duty control is set to Control. A pump in a cooling or hot-water-only mode cannot heat the house, and one in a heating-only mode cannot make hot water, so without this the plan can promise heat the pump is not currently able to deliver. Left empty, the optimizer assumes the pump can do everything.",
               "heat_pump_online_entity": "Optional, and strongly recommended for a cloud-connected pump. On while the pump is actually reachable. A cloud integration can keep republishing its last known readings while the pump itself has dropped off the network, which leaves every other sensor looking perfectly fresh; this is the one signal that says otherwise. On a local (LAN) connection the sensors go unavailable by themselves and this adds little.",
               "heat_pump_switch_entity": "Optional. A switch used to turn the heat pump off during expensive hours.",
diff --git a/custom_components/heatpump_optimizer/translations/de.json b/custom_components/heatpump_optimizer/translations/de.json
index fe844f042c..b03d1fe66d 100644
--- a/custom_components/heatpump_optimizer/translations/de.json
+++ b/custom_components/heatpump_optimizer/translations/de.json
@@ -230,7 +230,7 @@
           "heat_pump_mode_entity": "Optional. Die eigene Betriebsartwahl der Pumpe – Kühlen, Heizen, Warmwasser oder eine Kombination aus zwei. Nur lesend, es sei denn, die Steuerung der Pumpenaufgabe ist auf „Steuern“ gesetzt. Eine Pumpe im Kühl- oder reinen Warmwasserbetrieb kann das Haus nicht heizen, und eine im reinen Heizbetrieb kann kein Warmwasser bereiten; ohne diese Angabe kann der Plan also Wärme versprechen, die die Pumpe gerade nicht liefern kann. Bleibt das Feld leer, geht der Optimierer davon aus, dass die Pumpe alles kann.",
           "heat_pump_defrost_entity": "Optional. Ein, solange die Pumpe den Kreislauf umkehrt, um Reif vom Außenregister zu schmelzen. Der während einer Abtauung eingekaufte Strom geht ins Register statt ins Haus. Beachte, dass viele Pumpen nur alle paar Minuten abgefragt werden, sodass kurze Abtauungen völlig übersehen werden: Dies ist eine Stichprobe der Abtauaktivität, keine Stoppuhr.",
           "heat_pump_online_entity": "Optional, aber bei einer cloudverbundenen Pumpe dringend empfohlen. Ein, solange die Pumpe tatsächlich erreichbar ist. Eine Cloud-Integration kann ihre zuletzt bekannten Werte weiter veröffentlichen, obwohl die Pumpe selbst vom Netzwerk getrennt ist; dadurch wirken alle anderen Sensoren völlig aktuell, und dies ist das einzige Signal, das etwas anderes anzeigt. Bei einer lokalen Verbindung (LAN) werden die Sensoren von selbst nicht verfügbar und dies bringt wenig.",
-          "heat_pump_fault_entity": "Optional. Ein, solange die Wärmepumpe eine Störung meldet. Der Optimierer pausiert sein Lernen, solange sie ein ist. Ohne eine Störungstext-Entität werden Beginn und Ende jeder Störung für Diagnose herunterladen gespeichert, bei einem numerischen Wert mit dem Code in Hex."
+          "heat_pump_fault_entity": "Optional. Ein, solange die Wärmepumpe eine Störung meldet. Der Optimierer pausiert sein Lernen, solange sie ein ist. Ohne eine Störungstext-Entität werden Beginn und Ende jeder Störung für Diagnose herunterladen gespeichert, bei einem numerischen Wert mit dem Code in Hex. Mit Störungspause ein (Standard) setzt eine Störung, die 10 Minuten lang ein ist, auch die Ansteuerung der Pumpe aus, bis sie vorbei ist."
         },
         "sections": {
           "indoor": {
@@ -275,7 +275,7 @@
               "dhw_temp_entity": "Optional, aber empfohlen. Die tatsächliche Speichertemperatur. Ermöglicht außerdem, dass ein manueller Warmwasser-Boost den Legionellen-Timer zurücksetzt.",
               "floor_return_temp_entity": "Optional. Ein Sensor im Fußbodenkreis selbst: das Wasser, das aus den Fußbodenkreisen zurückkommt, nach Pufferspeicher oder Mischventil. Damit wird geschätzt, wie viel Wärme der Estrich hält. Nicht den Rücklaufsensor der Wärmepumpe verwenden: Bei einer Anlage mit Pufferspeicher misst er den Kreis der Wärmepumpe, weit wärmer als der Boden, und der Plan hielte den Estrich für voll und plante keine Heizung. Ein Wert mehr als 12 K über dem Raum wird ignoriert und meldet einen Reparaturhinweis. Leer lassen, wenn es keinen Sensor im Fußbodenkreis gibt.",
               "heat_pump_defrost_entity": "Optional. Ein, solange die Pumpe den Kreislauf umkehrt, um Reif vom Außenregister zu schmelzen. Der während einer Abtauung eingekaufte Strom geht ins Register statt ins Haus. Beachte, dass viele Pumpen nur alle paar Minuten abgefragt werden, sodass kurze Abtauungen völlig übersehen werden: Dies ist eine Stichprobe der Abtauaktivität, keine Stoppuhr.",
-              "heat_pump_fault_entity": "Optional. Ein, solange die Wärmepumpe eine Störung meldet. Der Optimierer pausiert sein Lernen, solange sie ein ist. Ohne eine Störungstext-Entität werden Beginn und Ende jeder Störung für Diagnose herunterladen gespeichert, bei einem numerischen Wert mit dem Code in Hex.",
+              "heat_pump_fault_entity": "Optional. Ein, solange die Wärmepumpe eine Störung meldet. Der Optimierer pausiert sein Lernen, solange sie ein ist. Ohne eine Störungstext-Entität werden Beginn und Ende jeder Störung für Diagnose herunterladen gespeichert, bei einem numerischen Wert mit dem Code in Hex. Mit Störungspause ein (Standard) setzt eine Störung, die 10 Minuten lang ein ist, auch die Ansteuerung der Pumpe aus, bis sie vorbei ist.",
               "heat_pump_mode_entity": "Optional. Die eigene Betriebsartwahl der Pumpe – Kühlen, Heizen, Warmwasser oder eine Kombination aus zwei. Nur lesend, es sei denn, die Steuerung der Pumpenaufgabe ist auf „Steuern“ gesetzt. Eine Pumpe im Kühl- oder reinen Warmwasserbetrieb kann das Haus nicht heizen, und eine im reinen Heizbetrieb kann kein Warmwasser bereiten; ohne diese Angabe kann der Plan also Wärme versprechen, die die Pumpe gerade nicht liefern kann. Bleibt das Feld leer, geht der Optimierer davon aus, dass die Pumpe alles kann.",
               "heat_pump_online_entity": "Optional, aber bei einer cloudverbundenen Pumpe dringend empfohlen. Ein, solange die Pumpe tatsächlich erreichbar ist. Eine Cloud-Integration kann ihre zuletzt bekannten Werte weiter veröffentlichen, obwohl die Pumpe selbst vom Netzwerk getrennt ist; dadurch wirken alle anderen Sensoren völlig aktuell, und dies ist das einzige Signal, das etwas anderes anzeigt. Bei einer lokalen Verbindung (LAN) werden die Sensoren von selbst nicht verfügbar und dies bringt wenig.",
               "heat_pump_switch_entity": "Optional. Ein Schalter, mit dem die Wärmepumpe in teuren Stunden ausgeschaltet wird.",
diff --git a/custom_components/heatpump_optimizer/translations/en.json b/custom_components/heatpump_optimizer/translations/en.json
index 054210d676..7ccb56a1ed 100644
--- a/custom_components/heatpump_optimizer/translations/en.json
+++ b/custom_components/heatpump_optimizer/translations/en.json
@@ -230,7 +230,7 @@
           "heat_pump_mode_entity": "Optional. The pump's own mode selector - cooling, heating, hot water, or a combination of two. Read only, unless Pump duty control is set to Control. A pump in a cooling or hot-water-only mode cannot heat the house, and one in a heating-only mode cannot make hot water, so without this the plan can promise heat the pump is not currently able to deliver. Left empty, the optimizer assumes the pump can do everything.",
           "heat_pump_defrost_entity": "Optional. On while the pump reverses to melt frost off the outdoor coil. The electricity bought during a defrost goes into the coil rather than into the house. Note that many pumps are only polled every few minutes, so short defrosts are missed entirely: this is a sample of defrost activity, not a stopwatch.",
           "heat_pump_online_entity": "Optional, and strongly recommended for a cloud-connected pump. On while the pump is actually reachable. A cloud integration can keep republishing its last known readings while the pump itself has dropped off the network, which leaves every other sensor looking perfectly fresh; this is the one signal that says otherwise. On a local (LAN) connection the sensors go unavailable by themselves and this adds little.",
-          "heat_pump_fault_entity": "Optional. On while the pump is reporting a fault. The optimizer pauses its learning while it is on. Without a Fault text entity, each fault's start and end are kept for Download diagnostics, with a numeric reading's code in hex."
+          "heat_pump_fault_entity": "Optional. On while the pump is reporting a fault. The optimizer pauses its learning while it is on. Without a Fault text entity, each fault's start and end are kept for Download diagnostics, with a numeric reading's code in hex. With Fault hold on (the default), a fault on for 10 minutes also suspends actuation until it clears."
         },
         "sections": {
           "indoor": {
@@ -275,7 +275,7 @@
               "dhw_temp_entity": "Optional but recommended. The real tank temperature. Also lets a manual hot water boost reset the anti-legionella timer.",
               "floor_return_temp_entity": "Optional. A sensor in the floor loop itself: the water coming back from the floor loops, after any buffer tank or mixing valve. It gauges how much heat the slab is holding. Do not use the heat pump's own return sensor: on a plant with a buffer tank it reads the heat pump's circuit, far warmer than the floor, and the plan would believe the slab is already full and plan no heating. A reading more than 12 K above the room is ignored and raises a repair notice. Leave empty if there is no sensor in the floor loop.",
               "heat_pump_defrost_entity": "Optional. On while the pump reverses to melt frost off the outdoor coil. The electricity bought during a defrost goes into the coil rather than into the house. Note that many pumps are only polled every few minutes, so short defrosts are missed entirely: this is a sample of defrost activity, not a stopwatch.",
-              "heat_pump_fault_entity": "Optional. On while the pump is reporting a fault. The optimizer pauses its learning while it is on. Without a Fault text entity, each fault's start and end are kept for Download diagnostics, with a numeric reading's code in hex.",
+              "heat_pump_fault_entity": "Optional. On while the pump is reporting a fault. The optimizer pauses its learning while it is on. Without a Fault text entity, each fault's start and end are kept for Download diagnostics, with a numeric reading's code in hex. With Fault hold on (the default), a fault on for 10 minutes also suspends actuation until it clears.",
               "heat_pump_mode_entity": "Optional. The pump's own mode selector - cooling, heating, hot water, or a combination of two. Read only, unless Pump duty control is set to Control. A pump in a cooling or hot-water-only mode cannot heat the house, and one in a heating-only mode cannot make hot water, so without this the plan can promise heat the pump is not currently able to deliver. Left empty, the optimizer assumes the pump can do everything.",
               "heat_pump_online_entity": "Optional, and strongly recommended for a cloud-connected pump. On while the pump is actually reachable. A cloud integration can keep republishing its last known readings while the pump itself has dropped off the network, which leaves every other sensor looking perfectly fresh; this is the one signal that says otherwise. On a local (LAN) connection the sensors go unavailable by themselves and this adds little.",
               "heat_pump_switch_entity": "Optional. A switch used to turn the heat pump off during expensive hours.",
diff --git a/custom_components/heatpump_optimizer/translations/sv.json b/custom_components/heatpump_optimizer/translations/sv.json
index cf06580926..79e89a7ea9 100644
--- a/custom_components/heatpump_optimizer/translations/sv.json
+++ b/custom_components/heatpump_optimizer/translations/sv.json
@@ -230,7 +230,7 @@
           "heat_pump_mode_entity": "Valfritt. Pumpens eget lägesval - kyla, värme, varmvatten eller en kombination av två. Läses bara av, om inte Styrning av pumpens uppgift står på Styrning. En pump som står i kylläge eller enbart varmvatten kan inte värma huset, och en som står i enbart värmeläge kan inte göra varmvatten. Utan det här kan planen alltså lova värme som pumpen just då inte kan leverera. Lämnas fältet tomt antar optimeringen att pumpen klarar allt.",
           "heat_pump_defrost_entity": "Valfritt. På medan pumpen vänder cykeln för att smälta bort frost från utomhusbatteriet. Elen som köps under en avfrostning går till batteriet i stället för in i huset. Tänk på att många pumpar bara avfrågas med några minuters mellanrum, så korta avfrostningar missas helt: det här är ett stickprov på avfrostning, inte ett tidtagarur.",
           "heat_pump_online_entity": "Valfritt, men varmt rekommenderat för en molnansluten pump. På medan pumpen faktiskt går att nå. En molnintegration kan fortsätta publicera sina senast kända värden medan pumpen själv har tappat nätverket, vilket får alla andra givare att se alldeles färska ut. Det här är den enda signal som avslöjar det. Vid lokal anslutning (LAN) blir givarna otillgängliga av sig själva och fältet tillför då lite.",
-          "heat_pump_fault_entity": "Valfritt. På medan pumpen larmar om ett fel. Optimeringen pausar sin inlärning medan den är på. Utan en feltextentitet sparas varje fels start och slut för Ladda ned diagnostik, med en numerisk avläsnings kod i hex."
+          "heat_pump_fault_entity": "Valfritt. På medan pumpen larmar om ett fel. Optimeringen pausar sin inlärning medan den är på. Utan en feltextentitet sparas varje fels start och slut för Ladda ned diagnostik, med en numerisk avläsnings kod i hex. Med Felpaus på (standard) pausar ett fel som varit på i 10 minuter också styrningen av pumpen tills det går över."
         },
         "sections": {
           "indoor": {
@@ -275,7 +275,7 @@
               "dhw_temp_entity": "Valfritt men rekommenderas. Beredarens verkliga temperatur. Gör också att en manuell varmvattenkörning nollställer legionellatimern.",
               "floor_return_temp_entity": "Valfri. En givare i själva golvslingan: vattnet som kommer tillbaka från golvslingorna, efter ackumulatortank eller shuntventil. Den används för att uppskatta hur mycket värme plattan håller. Använd inte värmepumpens egen returgivare: i en anläggning med ackumulatortank mäter den värmepumpens krets, långt varmare än golvet, och planen skulle tro att plattan redan är full och inte planera någon värme. Ett värde mer än 12 K över rummet ignoreras och ger ett reparationsmeddelande. Lämna tomt om det inte finns någon givare i golvslingan.",
               "heat_pump_defrost_entity": "Valfritt. På medan pumpen vänder cykeln för att smälta bort frost från utomhusbatteriet. Elen som köps under en avfrostning går till batteriet i stället för in i huset. Tänk på att många pumpar bara avfrågas med några minuters mellanrum, så korta avfrostningar missas helt: det här är ett stickprov på avfrostning, inte ett tidtagarur.",
-              "heat_pump_fault_entity": "Valfritt. På medan pumpen larmar om ett fel. Optimeringen pausar sin inlärning medan den är på. Utan en feltextentitet sparas varje fels start och slut för Ladda ned diagnostik, med en numerisk avläsnings kod i hex.",
+              "heat_pump_fault_entity": "Valfritt. På medan pumpen larmar om ett fel. Optimeringen pausar sin inlärning medan den är på. Utan en feltextentitet sparas varje fels start och slut för Ladda ned diagnostik, med en numerisk avläsnings kod i hex. Med Felpaus på (standard) pausar ett fel som varit på i 10 minuter också styrningen av pumpen tills det går över.",
               "heat_pump_mode_entity": "Valfritt. Pumpens eget lägesval - kyla, värme, varmvatten eller en kombination av två. Läses bara av, om inte Styrning av pumpens uppgift står på Styrning. En pump som står i kylläge eller enbart varmvatten kan inte värma huset, och en som står i enbart värmeläge kan inte göra varmvatten. Utan det här kan planen alltså lova värme som pumpen just då inte kan leverera. Lämnas fältet tomt antar optimeringen att pumpen klarar allt.",
               "heat_pump_online_entity": "Valfritt, men varmt rekommenderat för en molnansluten pump. På medan pumpen faktiskt går att nå. En molnintegration kan fortsätta publicera sina senast kända värden medan pumpen själv har tappat nätverket, vilket får alla andra givare att se alldeles färska ut. Det här är den enda signal som avslöjar det. Vid lokal anslutning (LAN) blir givarna otillgängliga av sig själva och fältet tillför då lite.",
               "heat_pump_switch_entity": "Valfritt. En strömbrytare som används för att stänga av värmepumpen under dyra timmar.",
diff --git a/dev/programme/delivery/4003.md b/dev/programme/delivery/4003.md
new file mode 100644
index 0000000000..1d3d9c588e
--- /dev/null
+++ b/dev/programme/delivery/4003.md
@@ -0,0 +1 @@
+- [#4003](https://github.com/tvofi/heatpump_optimizer/pull/4003) — **open**, fault hold: name the hold on the setup page and the Fault alarm docs row (R11-OWNER-FAULT-HOLD)
diff --git a/docs/configuration.md b/docs/configuration.md
index 69f51979ee..e19674aa9f 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -96,7 +96,7 @@ Every picker on this second screen is optional; skip any you do not have. Withou
 | Heat pump operating mode | none | The pump's own mode selector — cooling, heating, hot water, or a combination of two. Read only unless **Pump duty control** is set to Control. Left empty, the optimizer assumes the pump can do everything. |
 | Defrosting | none | On while the pump reverses to melt frost off the outdoor coil. A sample of defrost activity, not a stopwatch — many pumps are only polled every few minutes. |
 | Pump online | none | Strongly recommended for a cloud-connected pump. On while the pump is actually reachable, which a stale cloud republish cannot tell you on its own. |
-| Fault alarm | none | On while the pump is reporting a fault. The optimizer pauses its learning while it is on, and discards a duty-switch measurement with a fault in it. Without a Fault text entity (options, Heat pump telemetry), each fault's start and end are kept for Download diagnostics, with a numeric reading's code in hex. |
+| Fault alarm | none | On while the pump is reporting a fault. The optimizer pauses its learning while it is on, and discards a duty-switch measurement with a fault in it. Without a Fault text entity (options, Heat pump telemetry), each fault's start and end are kept for Download diagnostics, with a numeric reading's code in hex. With *Fault hold* on (the default), a fault on for 10 minutes suspends actuation (see [A pump that reports a fault](#a-pump-that-reports-a-fault)). |
 
 The heat-curve settings (the MQTT topics and the entity, for the three ways
 in [heat-curve.md](heat-curve.md)) are not asked during setup. Questions only
diff --git a/tests/doc_claims.py b/tests/doc_claims.py
index 1a25812ac3..325943a142 100644
--- a/tests/doc_claims.py
+++ b/tests/doc_claims.py
@@ -5533,31 +5533,58 @@ def check_ha_free_imports():
 #: The word each shipped catalogue writes after a count of minutes; a language
 #: missing here fails the pre-fill hold check below rather than passing unread.
 _MINUTES_WORD = {"en": "minutes", "sv": "minuter", "de": "Minuten"}
-#: The two pre-fill pages whose fault-alarm help is read, in every catalogue.
+#: The pre-fill pages, which the enumeration below must reach in every catalogue.
 _PREFILL_FAULT_KEYS = (("config", "device_prefill"), ("options", "modbus_prefill"))
 
 
+def _fault_slot_helps(cat: dict) -> dict[str, str]:
+    """Every help text of the fault slot, keyed by its path, on a page that
+    does not carry the Fault hold option itself (that option's help sits
+    beside the slot there and states the hold)."""
+    found: dict[str, str] = {}
+
+    def walk(node: object, path: str, page_has_option: bool) -> None:
+        if not isinstance(node, dict):
+            return
+        if isinstance(node.get("data"), dict):
+            page_has_option = page_has_option or "fault_hold" in node["data"]
+        desc = node.get("data_description")
+        if isinstance(desc, dict) and "heat_pump_fault_entity" in desc and not page_has_option:
+            found[path] = desc["heat_pump_fault_entity"]
+        for key, child in node.items():
+            walk(child, f"{path}.{key}", page_has_option)
+
+    for flow in ("config", "options"):
+        for step, page in cat.get(flow, {}).get("step", {}).items():
+            walk(page, f"{flow}.{step}", False)
+    return found
+
+
 def prefill_fault_hold_findings(catalogues: dict[str, dict], doc: str, minutes: int) -> list[str]:
-    """Fault alarm rows that do not carry the fault hold (R11-OWNER-FAULT-HOLD).
+    """Fault-slot help and Fault alarm rows that do not carry the fault hold (R11-OWNER-FAULT-HOLD).
 
     The option's own help says a fault on for ``fault_hold.FAULT_HOLD_AFTER``
-    suspends actuation; a pre-fill row naming only the learning freeze and the
-    duty-switch void undersells what keeping the suggested alarm does. Each
-    pre-fill help names the option by its catalogue's own label and the hold's
-    minutes; so do configuration.md's pre-fill and entities-table rows."""
+    suspends actuation, and the hold covers whichever page configured the
+    slot. The rule enumerates the class: every ``heat_pump_fault_entity``
+    help in every catalogue on a page without the Fault hold option, and every
+    ``| Fault alarm |`` row of configuration.md. Each names the option by its
+    catalogue's own label and the hold's minutes. The pre-fill pages must be
+    among the helps read, so a walk that reaches nothing refuses."""
     bad = []
     for name, cat in catalogues.items():
         lang = "en" if name == "strings.json" else name.split("/")[-1][:-len(".json")]
         label = cat["options"]["step"]["entities_pump"]["data"]["fault_hold"]
         figure = f"{minutes} {_MINUTES_WORD.get(lang, '?')}"
+        helps = _fault_slot_helps(cat)
         for flow, step in _PREFILL_FAULT_KEYS:
-            text = cat[flow]["step"][step]["data_description"]["heat_pump_fault_entity"]
+            if f"{flow}.{step}" not in helps:
+                bad.append(f"{name}:{flow}.{step}: pre-fill fault help not reached")
+        for path, text in helps.items():
             if label not in text or figure not in text:
-                bad.append(f"{name}:{flow}.{step}: lacks {label!r} or {figure!r}")
+                bad.append(f"{name}:{path}: lacks {label!r} or {figure!r}")
     rows = [line for line in doc.splitlines() if line.startswith("| Fault alarm |")]
-    rows = [r for r in rows if "| read from the device |" in r or "| from setup |" in r]
-    if len(rows) != 2:
-        bad.append(f"configuration.md: {len(rows)} pre-fill and entities-table Fault alarm rows, not 2")
+    if len(rows) < 3:
+        bad.append(f"configuration.md: {len(rows)} Fault alarm rows, fewer than the 3 slot tables")
     for row in rows:
         if "*Fault hold*" not in row or f"{minutes} minutes" not in row:
             bad.append(f"configuration.md: {row[:40]!r} lacks *Fault hold* or {minutes} minutes")
@@ -5565,16 +5592,19 @@ def prefill_fault_hold_findings(catalogues: dict[str, dict], doc: str, minutes:
 
 
 def check_prefill_fault_hold() -> None:
-    R.section("pre-fill Fault alarm rows carry the fault hold (R11-OWNER-FAULT-HOLD)")
+    R.section("fault-slot help and Fault alarm rows carry the fault hold (R11-OWNER-FAULT-HOLD)")
     from heatpump_optimizer import fault_hold
     minutes = int(fault_hold.FAULT_HOLD_AFTER.total_seconds() // 60)
     catalogues = {name: json.loads((PKG / name).read_text()) for name in ("strings.json", *SHIPPED_CATALOGUES)}
     doc = DOCS["configuration.md"]
     bad = prefill_fault_hold_findings(catalogues, doc, minutes)
-    R.check(f"every pre-fill Fault alarm row names Fault hold and its {minutes} minutes",
-            not bad, "; ".join(bad[:6]))
-    R.check("null: the same rows read against a hold one minute longer are found",
-            len(prefill_fault_hold_findings(catalogues, doc, minutes + 1)) >= 2 * len(catalogues) + 1)
+    R.check(f"every fault-slot help without the option beside it, and every Fault alarm row, "
+            f"names Fault hold and its {minutes} minutes", not bad, "; ".join(bad[:6]))
+    helps = sum(len(_fault_slot_helps(cat)) for cat in catalogues.values())
+    rows = sum(line.startswith("| Fault alarm |") for line in doc.splitlines())
+    R.check("null: the same texts read against a hold one minute longer are all found",
+            len(prefill_fault_hold_findings(catalogues, doc, minutes + 1)) == helps + rows,
+            f"{helps} helps, {rows} rows")
 
 
 def check_comment_length() -> None:

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
