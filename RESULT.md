head=b0eb2ecaa6905e25008c2b849ab5a9005445b3f4
main=b35557330c0567cb26266b2c537c520adde32d4e
merged-tree=c2614aefcac07d19dbfabc6b4db80431a6cf395b
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out. (reason: tools/ci/selftest_scope.py changes the gate itself, so every closure is suspect)
selftests rc=0 selftest_scope.py select reported MODE: FULL (gate files .github/workflows/governance.yml, tools/ci/selftest_scope.py changed); all 136 instrument-self-tests steps run via a local re-implementation of the job (steps in order, scope step with SELFTESTS=all, default shell tools/ci/selftest_step.sh, SELFTEST_TRACE empty); 0 failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

owed-reds rc=0 (print only):
governance / policy-docs
governance / wave-script
hassfest / hassfest
pr-contract / pr-contract
tests / arch-instrument
tests / briefs
tests / browser
tests / closure-scope
tests / closures
tests / coverage
tests / coverage-ratchet
tests / fast (3.14)
tests / mutation
tests / typing
validate / validate-hacs

FAILED scripts in run.sh (3 of the gate): tests/env_drift.py --all (417s), node tests/card_drift.mjs (9s), tests/stress.py (449s). GOLDEN_REF=12c3eaaad88b7e2aff3611950c2d1221aa88ada9 (merge-base).
Note: the box was CPU-starved (arch_score 1728s); stress.py's one failing check is a production-call-count ratio (1.050x vs 1.05x allowance), a load-sensitive-looking check -- unverified as env.

=== run.sh rc=1: last 60 lines of tests/env_drift.py --all section ===
  ok    boost: the switch reading on ends starting
  ok    boost: a refused call drops starting at once and shows its reason
  ok    boost: the refusal leaves no pending timer
  ok    boost: with a rejecting registry, a pill sends no set_boost, drops starting and says why
  ok    boost: with a rejecting registry, +1 h and Stop send no set_boost
  ok    boost: with a registry entry with no config entry, a pill sends no set_boost, drops starting and says why
  ok    boost: with a registry entry with no config entry, +1 h and Stop send no set_boost
  ok    boost: a running boost shows the time left and its end, as a timer
  ok    boost: the bar starts at the share left
  ok    boost: +1 h sends extend 60 and Stop sends active false, both scoped to the entry
  ok    boost: a running boost ticks every 30 s and the tick stops at disconnect
  ok    boost: +1 h is disabled within an hour of the eight-hour maximum
  ok    boost: past its end, still on, the row reads Ending with Stop and no +1 h
  ok    boost: a live block and the global boost mode each show a line on their row
  ok    boost: the row speaks the frontend's language
  ok    boost: every boost key is in en, sv and de
  ok    block: the space block switch draws a third row of the pills 2, 4, 6 and 8 h
  ok    block: the row is drawn under the two boost rows, naming heating and cooling with no hot-water block
  ok    block: no space block switch, no block row (null control)
  ok    block: show_boost false hides it
  ok    block: the pressed pill reads starting
  ok    block: the 4 h pill sends set_boost channel all, block true, duration 240 and the entry_id
  ok    block: running shows the later end as a countdown with its bar
  ok    block: both switches on, no not-blocked line
  ok    block: +1 h sends extend 60 and Stop sends active false
  ok    block: +1 h is disabled within an hour of the maximum
  ok    block: only heating blocked names hot water as not blocked
  ok    block: a block_release shows a held-off line
  ok    block: cooling_not_blocked shows the cooling line
  ok    block: only hot water blocked names heating as not blocked
  ok    block: every new key is in en, sv and de
  ok    heat price: two price-panel series read heat_price from the space and the hot-water rows, hidden by default (#4167)
  ok    heat price: the fixture plan carries a heat price on both channels
  ok    heat price: with no series config both series load hidden and every other series visible
  ok    heat price null control: hidden, the card renders byte-identically to rows without a heat price
  ok    heat price: the legend gains exactly the two off chips, every existing chip unchanged
  ok    heat price: the chip names the unit per kWh of heat and what the figure leaves out
  ok    heat price: series.heat_space true draws the space line alone, a stroke with no area fill
  ok    heat price: the hot-water line is dashed 2 2
  ok    heat price: series false keeps it hidden; an existing key's false still hides that key
  ok    heat price: a chip click is stored and wins over the config on reload
  ok    heat price: no hot-water price drops the hot-water chip and keeps the space chip
  ok    heat price: with no heat price on any row (cooling) neither chip nor line is drawn, even when asked for
  ok    heat price: the unit is the price's currency per kWh of heat
  ok    heat price: every language the card carries names both series, the note and the unit
  ok    heat price editor: toggles start off, on stores true and survives a round trip, off stores nothing

ALL CARD CHECKS PASSED

########## node tests/setup_qa_render.mjs ##########
  SLOT: tests/setup_qa_render.mjs joins a heavy slot as run.sh-1008
 heatpump-optimizer-card  v10.3.0 
coil: /tmp/setup-qa/coil.svg
  boxes: [{"place":"outdoor","x":16,"y":16,"w":200,"h":98,"col":0},{"place":"heat_pump","x":16,"y":128,"w":200,"h":81,"col":0},{"place":"wood_tank","x":16,"y":223,"w":200,"h":93,"col":0},{"place":"mixing_valve","x":260,"y":16,"w":200,"h":93,"col":1},{"place":"buffer_tank","x":260,"y":123,"w":200,"h":127,"col":1},{"place":"dhw_tank","x":260,"y":264,"w":200,"h":115,"col":1},{"place":"upper_zone","x"
two-tank: /tmp/setup-qa/two-tank.svg
  boxes: [{"place":"outdoor","x":16,"y":16,"w":200,"h":98,"col":0},{"place":"heat_pump","x":16,"y":128,"w":200,"h":81,"col":0},{"place":"wood_tank","x":16,"y":223,"w":200,"h":93,"col":0},{"place":"mixing_valve","x":260,"y":16,"w":200,"h":93,"col":1},{"place":"buffer_tank","x":260,"y":123,"w":200,"h":127,"col":1},{"place":"dhw_tank","x":260,"y":264,"w":200,"h":98,"col":1},{"place":"upper_zone","x":
single-buffer: /tmp/setup-qa/single-buffer.svg
  boxes: [{"place":"outdoor","x":16,"y":16,"w":200,"h":98,"col":0},{"place":"heat_pump","x":16,"y":128,"w":200,"h":81,"col":0},{"place":"wood_tank","x":16,"y":223,"w":200,"h":127,"col":0},{"place":"mixing_valve","x":260,"y":16,"w":200,"h":76,"col":1},{"place":"buffer_tank","x":260,"y":106,"w":200,"h":127,"col":1},{"place":"dhw_tank","x":260,"y":247,"w":200,"h":98,"col":1},{"place":"upper_zone","x"
QA RENDERS WRITTEN


=== node tests/card_drift.mjs section, last 60 lines ===
        +++ /tmp/hpo-card-drift-saIcJQ/history_unavailable.tree	2026-12-10 19:14:00.131298312 +0000
        @@ -1,8 +1,8 @@
         <SHADOW-ROOT>
        -  html="\n      <ha-card class=\"clickable\">\n        \n    <style>\n      :host {\n        --hpo-primary: var(--primary-color, #03a9f4);\n        --hpo-on-primary: var(--text-primary-color, #ffffff);\n        --hpo-text: var(--primary-text-color, #212121);\n        --hpo-text-2: var(--secondary-text-color, #727272);\n        --hpo-surface: var(--card-background-color, #ffffff);\n       
        +  html="\n      <ha-card class=\"clickable\">\n        \n    <style>\n      :host {\n        --hpo-primary: var(--primary-color, #03a9f4);\n        --hpo-on-primary: var(--text-primary-color, #ffffff);\n        --hpo-text: var(--primary-text-color, #212121);\n        --hpo-text-2: var(--secondary-text-color, #727272);\n        --hpo-surface: var(--card-background-color, #ffffff);\n       
           <HA-CARD class="clickable" classes=["clickable"]>
             <STYLE>
        -      text=" :host { --hpo-primary: var(--primary-color, #03a9f4); --hpo-on-primary: var(--text-primary-color, #ffffff); --hpo-text: var(--primary-text-color, #212121); --hpo-text-2: var(--secondary-text-color, #727272); --hpo-surface: var(--card-background-color, #ffffff); --hpo-divider: var(--divider-color, #e0e0e0); --hpo-surface-2: #f7f9fb; --hpo-ink: #212121; --hpo-ink-2: #727272; --
        +      text=" :host { --hpo-primary: var(--primary-color, #03a9f4); --hpo-on-primary: var(--text-primary-color, #ffffff); --hpo-text: var(--primary-text-color, #212121); --hpo-text-2: var(--secondary-text-color, #727272); --hpo-surface: var(--card-background-color, #ffffff); --hpo-divider: var(--divider-color, #e0e0e0); --hpo-surface-2: #f7f9fb; --hpo-ink: #212121; --hpo-ink-2: #727272; --
             <DIV class="header" classes=["header"]>
               <DIV class="head-main" classes=["head-main"]>
                 <SVG aria-hidden="true" class="hpo-mark" focusable="false" viewBox="0 0 48 48" classes=["hpo-mark"]>
        @@ -249,6 +249,12 @@
                 <BUTTON aria-pressed="true" class="chip" data-key="solar" title="Solar irradiance (W/m²)" type="button" classes=["chip"] dataset={key:"solar"}>
                   text="Solar irradiance "
                   <SPAN class="dot" classes=["dot"] style={0:"b",1:"a",10:":",100:"x",101:")",11:"r",12:"e",13:"p",14:"e",15:"a",16:"t",17:"i",18:"n",19:"g",2:"c",20:"-",21:"l",22:"i",23:"n",24:"e",25:"a",26:"r",27:"-",28:"g",29:"r",3:"k",30:"a",31:"d",32:"i",33:"e",34:"n",35:"t",36:"(",37:"9",38:"0",39:"d",4:"g",40:"e",41:"g",42:",",43:"v",44:"a",45:"r",46:"(",47:"-",48:"-",49:"h",5:"r",50:"p",5
        +        <BUTTON aria-pressed="false" class="chip off" data-key="heat_space" title="Heat price, heating (SEK/kWh heat) – Electricity price ÷ planned COP at the start of the step, before part-load losses." type="button" classes=["chip","off"] dataset={key:"heat_space"}>
        +          text="Heat price, heating "
        +          <SPAN class="dot" classes=["dot"] style={0:"b",1:"a",10:":",11:"v",12:"a",13:"r",14:"(",15:"-",16:"-",17:"h",18:"p",19:"o",2:"c",20:"-",21:"s",22:"e",23:"r",24:"i",25:"e",26:"s",27:"-",28:"h",29:"e",3:"k",30:"a",31:"t",32:"_",33:"s",34:"p",35:"a",36:"c",37:"e",38:",",39:" ",4:"g",40:"#",41:"0",42:"b",43:"7",44:"d",45:"8",46:"c",47:")",5:"r",6:"o",7:"u",8:"n",9:"d"}>
        +        <BUTTON aria-pressed="false" class="chip off" data-key="heat_dhw" title="Heat price, hot water (SEK/kWh heat) – Electricity price ÷ planned COP at the start of the step, before part-load losses." type="button" classes=["chip","off"] dataset={key:"heat_dhw"}>
        +          text="Heat price, hot water "
        +          <SPAN class="dot" classes=["dot"] style={0:"b",1:"a",10:":",100:" ",101:"6",102:"p",103:"x",104:")",11:"r",12:"e",13:"p",14:"e",15:"a",16:"t",17:"i",18:"n",19:"g",2:"c",20:"-",21:"l",22:"i",23:"n",24:"e",25:"a",26:"r",27:"-",28:"g",29:"r",3:"k",30:"a",31:"d",32:"i",33:"e",34:"n",35:"t",36:"(",37:"9",38:"0",39:"d",4:"g",40:"e",41:"g",42:",",43:"v",44:"a",45:"r",46:"(",47:"-",48:"
               <P class="legend-note" id="hpo-note-dlg-dhw_temp" classes=["legend-note"]>
                 text="Dashed: the model's expected error, which widens further ahead. Absent until there is enough history."
             <DIV class="dlg-body" classes=["dlg-body"]>
        
  DRIFT      history_pending (unclaimed)
        --- /tmp/hpo-card-drift-qyhkbX/history_pending.12c3eaaad88b7e2aff3611950c2d1221aa88ada9	2026-12-10 19:14:00.142193163 +0000
        +++ /tmp/hpo-card-drift-qyhkbX/history_pending.tree	2026-12-10 19:14:00.146193163 +0000
        @@ -1,8 +1,8 @@
         <SHADOW-ROOT>
        -  html="\n      <ha-card class=\"clickable\">\n        \n    <style>\n      :host {\n        --hpo-primary: var(--primary-color, #03a9f4);\n        --hpo-on-primary: var(--text-primary-color, #ffffff);\n        --hpo-text: var(--primary-text-color, #212121);\n        --hpo-text-2: var(--secondary-text-color, #727272);\n        --hpo-surface: var(--card-background-color, #ffffff);\n       
        +  html="\n      <ha-card class=\"clickable\">\n        \n    <style>\n      :host {\n        --hpo-primary: var(--primary-color, #03a9f4);\n        --hpo-on-primary: var(--text-primary-color, #ffffff);\n        --hpo-text: var(--primary-text-color, #212121);\n        --hpo-text-2: var(--secondary-text-color, #727272);\n        --hpo-surface: var(--card-background-color, #ffffff);\n       
           <HA-CARD class="clickable" classes=["clickable"]>
             <STYLE>
        -      text=" :host { --hpo-primary: var(--primary-color, #03a9f4); --hpo-on-primary: var(--text-primary-color, #ffffff); --hpo-text: var(--primary-text-color, #212121); --hpo-text-2: var(--secondary-text-color, #727272); --hpo-surface: var(--card-background-color, #ffffff); --hpo-divider: var(--divider-color, #e0e0e0); --hpo-surface-2: #f7f9fb; --hpo-ink: #212121; --hpo-ink-2: #727272; --
        +      text=" :host { --hpo-primary: var(--primary-color, #03a9f4); --hpo-on-primary: var(--text-primary-color, #ffffff); --hpo-text: var(--primary-text-color, #212121); --hpo-text-2: var(--secondary-text-color, #727272); --hpo-surface: var(--card-background-color, #ffffff); --hpo-divider: var(--divider-color, #e0e0e0); --hpo-surface-2: #f7f9fb; --hpo-ink: #212121; --hpo-ink-2: #727272; --
             <DIV class="header" classes=["header"]>
               <DIV class="head-main" classes=["head-main"]>
                 <SVG aria-hidden="true" class="hpo-mark" focusable="false" viewBox="0 0 48 48" classes=["hpo-mark"]>
        @@ -268,6 +268,12 @@
                 <BUTTON aria-pressed="true" class="chip" data-key="solar" title="Solar irradiance (W/m²)" type="button" classes=["chip"] dataset={key:"solar"}>
                   text="Solar irradiance "
                   <SPAN class="dot" classes=["dot"] style={0:"b",1:"a",10:":",100:"x",101:")",11:"r",12:"e",13:"p",14:"e",15:"a",16:"t",17:"i",18:"n",19:"g",2:"c",20:"-",21:"l",22:"i",23:"n",24:"e",25:"a",26:"r",27:"-",28:"g",29:"r",3:"k",30:"a",31:"d",32:"i",33:"e",34:"n",35:"t",36:"(",37:"9",38:"0",39:"d",4:"g",40:"e",41:"g",42:",",43:"v",44:"a",45:"r",46:"(",47:"-",48:"-",49:"h",5:"r",50:"p",5
        +        <BUTTON aria-pressed="false" class="chip off" data-key="heat_space" title="Heat price, heating (SEK/kWh heat) – Electricity price ÷ planned COP at the start of the step, before part-load losses." type="button" classes=["chip","off"] dataset={key:"heat_space"}>
        +          text="Heat price, heating "
        +          <SPAN class="dot" classes=["dot"] style={0:"b",1:"a",10:":",11:"v",12:"a",13:"r",14:"(",15:"-",16:"-",17:"h",18:"p",19:"o",2:"c",20:"-",21:"s",22:"e",23:"r",24:"i",25:"e",26:"s",27:"-",28:"h",29:"e",3:"k",30:"a",31:"t",32:"_",33:"s",34:"p",35:"a",36:"c",37:"e",38:",",39:" ",4:"g",40:"#",41:"0",42:"b",43:"7",44:"d",45:"8",46:"c",47:")",5:"r",6:"o",7:"u",8:"n",9:"d"}>
        +        <BUTTON aria-pressed="false" class="chip off" data-key="heat_dhw" title="Heat price, hot water (SEK/kWh heat) – Electricity price ÷ planned COP at the start of the step, before part-load losses." type="button" classes=["chip","off"] dataset={key:"heat_dhw"}>
        +          text="Heat price, hot water "
        +          <SPAN class="dot" classes=["dot"] style={0:"b",1:"a",10:":",100:" ",101:"6",102:"p",103:"x",104:")",11:"r",12:"e",13:"p",14:"e",15:"a",16:"t",17:"i",18:"n",19:"g",2:"c",20:"-",21:"l",22:"i",23:"n",24:"e",25:"a",26:"r",27:"-",28:"g",29:"r",3:"k",30:"a",31:"d",32:"i",33:"e",34:"n",35:"t",36:"(",37:"9",38:"0",39:"d",4:"g",40:"e",41:"g",42:",",43:"v",44:"a",45:"r",46:"(",47:"-",48:"
               <P class="legend-note" id="hpo-note-dlg-dhw_temp" classes=["legend-note"]>
                 text="Dashed: the model's expected error, which widens further ahead. Absent until there is enough history."
             <DIV class="dlg-body" classes=["dlg-body"]>
        

card_drift: 50 problem(s). Unclaimed drift is a behaviour change the
release has not owned up to; claim each moved state in tests/golden/card_claimed_drift.txt with a
reason that describes THIS change, and delete claims that no longer move.
>>> ENDED BEFORE ITS SUMMARY: node tests/card_drift.mjs 12c3eaaad88b7e2aff3611950c2d1221aa88ada9 (exit 1; last line reached: reason that describes THIS change, and delete claims that no longer move.)


=== tests/stress.py section, last 60 lines (run.log 21745-21804) ===
  winter/tariff+cycle                RSS peak   108.5 MiB, attributable   0.0 MiB, traced   2.3 MiB (recorded 84 / 8 / 1.8)
  winter/tariff+pv                   RSS peak   108.5 MiB, attributable   0.0 MiB, traced   2.2 MiB (recorded 83 / 7 / 1.8)
  winter/tariff+pv+cycle             RSS peak   108.5 MiB, attributable   0.0 MiB, traced   2.3 MiB (recorded 85 / 9 / 1.8)
  winter_extreme/1z/dhw              RSS peak   108.5 MiB, attributable   0.0 MiB, traced   3.3 MiB (recorded 88 / 12 / 3.4)
  winter_extreme/1z/space            RSS peak   108.5 MiB, attributable   0.0 MiB, traced   1.1 MiB (recorded 79 / 3 / 0.9)
  winter_extreme/2z/dhw              RSS peak   108.5 MiB, attributable   0.0 MiB, traced   3.4 MiB (recorded 83 / 7 / 3.5)
  winter_extreme/2z/space            RSS peak   108.5 MiB, attributable   0.0 MiB, traced   2.2 MiB (recorded 78 / 2 / 2.2)
  winter_mild/1z/dhw                 RSS peak   108.5 MiB, attributable   0.0 MiB, traced   1.9 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   108.5 MiB, attributable   0.0 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   108.5 MiB, attributable   0.0 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   108.5 MiB, attributable   0.0 MiB, traced   2.2 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 40035 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.10 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  parent RSS watermark growth over the memory pass: 0.0 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/p
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 63.8 s of solver CPU against 1.3 s of reference CPU = 49.07x; budget is 52.44x
  ok   the sweep as a whole costs what it has always cost, relative to this machine
  detection against the RECORDED costs: per-scenario ceiling 1.32x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.35x (244x x 1.1 wobble), sweep budget 1.07x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
  ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
  thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
  ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
  ok   no scenario hits the absolute pathological-solve ceiling

-- Economics
  ok   winter: cheaper than holding the setpoint
  ok   winter_extreme: cheaper than holding the setpoint
  ok   shoulder: cheaper than holding the setpoint
  ok   a flat price curve produces no fictitious saving
  ok   a flat price curve still respects comfort
  ok   a wider price spread yields a larger saving
  ok   a higher comfort weight is warmer, across the documented range
  ok   a higher comfort weight saves less, across the documented range
  ok   the README's comfort-weight table still holds
  ok   solver noise under an economically nil perturbation stays small
  ok   a capacity tariff lowers the projected peak
  ok   and does not wreck comfort doing it
  ok   a cycling cost reduces compressor starts
  ok   PV surplus is self-consumed
  ok   a more efficient heat pump is never worse, and is better somewhere
  ok   a leakier, larger house costs more to heat

-- Edge conditions
  ok   all 17 edge conditions produce a sound plan
  ok   an undersized pump runs flat out rather than giving up
  ok   negative prices are exploited rather than ignored
  ok   the baseline scenario plans electric hot water inside the 2 h horizon
  ok   an external heat source suppresses electric hot water
  ok   suppression lowers total electric DHW energy, not just moves it

1 of 123 STRESS CHECKS FAILED
>>> FAILED: python3 tests/stress.py

FAIL line 21693:   FAIL no scenario's production calls grew past what its work counts vouch for, on an unchanged plan (round 9)  [summer/2z/space/wood-two-tank: 411322 production calls against the baseline's 391715 = 1.050x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +9984, valve_store.py +9120, heat_price.py +389); interpreter work outside the named seams -- a per-row loop, an uncached property, a repeated pass -- moves no evaluation or simulate count and sits under the 3.0x CPU factor, so this is the only channel that sees it]
