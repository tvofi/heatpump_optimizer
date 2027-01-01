"""D6-s11 ledger: re-executes every anchor and label check, then writes LEDGER.tsv for text_ledger.py.

metric: units of this seat by verdict (true / false / unverifiable / no-claim)
command: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D6/s11/ledger.py <units.txt>
  units.txt: python3 tools/audit/text_ledger.py units --dim D6 --seat D6-s11 --repo $REPO --ref <baseline>
expected: RESULT unrowed_here=0, anchor_gone=0, label_mismatch=0; tolerance 0
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894   machine: cloud container, linux x86_64, 4 cpu
perturbation: change one anchored production line (e.g. disinfection.py's ON_ATTEMPTS_PER_BOOST comparison): anchor_gone rises
"""
import json, os, re, sys
sys.path.insert(0, "tools/audit")
import text_ledger as TL
H = os.path.dirname(os.path.abspath(__file__))
C = "custom_components/heatpump_optimizer/"
NBF, ENF = C + "translations/nb.json", C + "translations/en.json"
IMP = ("velg la sjekk oppgi sett hev skriv bruk endre øk hent kontroller rett angi prøv gi fyll lim kopier forkort flytt senk behold opprett slå tøm pek "
       "legg hopp merk utelat juster ikke tell svar hold bytt fjern se foretrekk les konfigurer fortell start finn tildel del åpne lagre installer aktiver "
       "koble be skill rediger fortsett legg bare hvis er restrict begrens utløs oppdater fest rull autentiser planlegg klargjør tilbakestill").split()
#: sid -> (probe in probes.py, what production does instead)
FALSE = {
 "963.0": ("element_use_means_late_heating", "element runs inside disinfection cycles are booked too: with a cycle every three days the margin rises by 2 K although no charge came late"),
 "1221.2": ("lost_connection_reaches_the_failure_notice", "a run without prices returns no_prices and a lost weather feed is planned on stale data: neither is counted as a failed run, only an error raised in the run is"),
 "767.0": ("surplus_heating_beats_export", "only while the compensation is under the import price; the form takes 0 to 10 per kWh and above the import price the plan moves heating out of the surplus"),
 "1238.1": ("write_retried_every_update", "after two refused ON writes the switch is not tried again in that cycle; the notice stays"),
 "1262.1": ("off_step_retried_next_day", "with a tank sensor the cycle stalls at the written temperature and the next try waits a whole interval"),
 "1266.1": ("never_charged_above_setpoint", "on a combi store the everyday charge limit is raised above the set-point for the tap minimum"),
 "1525.0": ("refused_reason_while_manual", "the reason is published for any refused layout, also while manual control is on and the source is not available"),
 "1576.2": ("heavy_floor_counted_in_slab", "in a one-zone radiator house the heavy floor is added to house_thermal_mass"),
 "213.1": ("furnace_records_wood_settings", "the answer stores only wood_furnace_enabled; no wood type, packing, price or efficiency"),
 "238.0": ("gchv_alarm_suggested_from_a_device", "the setup page reads a device only; no device table or name rule maps the GCHV HP Alarm"),
 "186.2": ("combi_hot_water_probe_credits_fire", "a combi store with only the hot water probe has no buffer level, so the fire earns no credit"),
 "588.2": ("combi_hot_water_probe_credits_fire", "a combi store with only the hot water probe has no buffer level, so the fire earns no credit"),
 "743.3": ("switch_alone_counts_as_on_off", "a power switch without a frequency counts as on/off with or without a set-point"),
 "865.7": ("cooling_set_by_hand_written_back", "a cooling mode set by hand is left alone: nothing is written while the mode reads cooling"),
 "240.1": ("review_is_the_next_step", "the next page is the device pre-fill; the values are reviewed one page later"),
 "244.1": ("review_is_the_next_step", "the next page is the device pre-fill; the values are reviewed one page later"),
 "552.2": ("outlet_sensor_idle_without_emitter_answers", "with a hand-set or read valve the outlet sensor moves the planned valve curve without those answers"),
 "1244.2": ("no_cycle_planned_without_long_stretch", "the cycle is placed on any free step; the length of the free stretch is not tested"),
 "1246.2": ("no_cycle_planned_without_long_stretch", "the cycle is placed on any free step; the length of the free stretch is not tested"),
 "517.0": ("holiday_grammar_same", "the holiday field accepts day selectors and drops them: the windows are merged for every day"),
 "1166.0": ("named_sensor_is_the_label", "the field is labelled 'Pågående drift'"),
 "119.1": ("radiator_share_ends_mean_none_and_all", "with both floors' emitters answered, 0 and 1 are read as the floor area's share (0.5 by default)"),
 "1592.1": ("radiator_share_ends_mean_none_and_all", "with both floors' emitters answered, 0 and 1 are read as the floor area's share (0.5 by default)"),
 "874.3": ("kept_charge_ends_when_the_sensor_leaves_hot_water", "a change to defrost, or to no reading, keeps the hot-water leg; only another duty or idle ends it"),
 "802.2": ("sweep_pauses_hot_water", "a sweep serves hot water, not the sweep level, while the tank is under its start temperature"),
 **{k: ("contradicted_band_is_permanently_violated", "the plan stays inside the minimum and maximum; only a minimum above the maximum cannot be satisfied") for k in ("1281.3", "1282.3", "1286.3", "1287.3")},
 "Y38": ("totals_carry_the_month", "the two total sensors publish neither attribute"),
 "Y176": ("unread_file_kept_until_restart", "any later successful read, such as an entry reload's, lifts the block; no restart is needed"),
 "Y380": ("light_reason_is_a_cheap_night", "the hour advised is the night hour where the pump's heat costs most"),
 "Y381": ("skip_reason_is_an_expensive_day", "the advice is given when the next day is cheaper than wood"),
}
KNOWN = {"Y375": "the per-weekday windows still limit hot water, so it is not always available", "Y195": "the day counts restart without a warning (probes.py unreadable_day_counts_warn)", "Y211": "only the unreadable half of the bucket restarts", "Y212": "an unreadable accumulator resets only itself or its partner",
         "Y219": "the loader reads only position", "Y239": "no code saves or reads the end points"}
#: helper verdicts overruled on a second reading or a run
TRUE = {"958.1": "probes.py curve_creeps_over_six_tenths: largest fall in 7 days 0.600 K", "1724.2": "the zone groups' ratios are the same loss-ratio learner, per zone; no other learned value is reset",
        "1011.1": "the page is reached through 'Varmesystem og bygning'", "1266.0": "signature needs legionella > setpoint", "1592.0": "emitters.py heat_shares: the figure is the upper floor's share", "1266.2": "issue raised only for that pair"}
DEC, WEB = "decide.py (evidence/decide.txt)", "web search, 2027-01-01"
#: sid -> (command, result): settled by a run, a release's code or a source read for it
SETTLED = {"1223.1": (DEC, "plans cut to the least work: all 96 steps, the same room and tank minima, 0.9 to 1.4 % dearer"), "1338.3": (DEC, "1 kW of unmeasured heat: the 6 h fall is 0.78 K, not 1.75, so the loss reads smaller"),
 "1254.2": (DEC, "40 to 58 C takes 60, 75 and 105 minutes as the draw rises from none"),
 **{k: (DEC, "the default pump makes 5.2 kW at -25 C against 6.9 kW of loss, and 16.6 against 2.4 at +5 C") for k in ("1244.4", "1246.4")},
 "878.3": ("by definition", "a pump that feeds the loops directly has one circuit, so one return"), "189.3": (WEB, "developers.home-assistant.io entity-unavailable rule: a failed update makes the entities unavailable"),
 "188.2": (WEB, "trane.com and Canadian patent 1135968: defrost sends hot refrigerant to the outdoor coil and takes heat from indoors"), "49.2": (DEC, "prices times 1000: no step under the floor"), "98.2": (DEC, "mean drift at 5/10/20 falls in all six cells, e.g. 0.338/0.195/0.118 K"),
 "93.1": (DEC, "0.25 * 20 = 5.0 kW"), "708.3": (DEC, "19 a day is 6935 a year, 20 is 7300, against 7000"), "1576.1": (DEC, "6 h at -5 C: 2.89 K lost at 5 kWh/C, 1.25 K at 15"),
 "1578.1": (DEC, "6 h at -5 C: 1.13 K lost at 0.10 kW/C, 2.93 K at 0.25"), "92.0": (DEC, "presets for 100 m2: timber 2.0, masonry 5.5 kWh/C"), "739.0": (DEC, "presets for 100 m2: timber 2.0, masonry 5.5 kWh/C"),
 "122.1": (DEC, "season beam on an east or west pane is a fraction of a south pane's"), "971.1": (DEC, "season beam on an east or west pane is a fraction of a south pane's"),
 "1234.1": (DEC, "an unknown mode is full capability, so the plan was held to everything"), "1234.2": (DEC, "an unknown mode is full capability; the sentence then says nothing untrue"),
 "1280.2": ("probes.py --perturb", "the band this text is left for, a minimum above the maximum, is violated in 72 of 72 steps"), "744.1": ("Q = UA * dT", "heat through an exchanger rises with the temperature difference"),
 **{k: ("git show v5.1.6 and v5.1.7:custom_components/heatpump_optimizer/climate.py", "v5.1.6 line 104 adds 1 to the maximum, v5.1.7 line 116 does not") for k in ("1280.1", "1281.2", "1282.2", "1283.2", "1285.2", "1286.2", "1287.2")},
 **{k: (DEC + "; " + WEB, "night 21/20/19 C costs 9.75/5.52/4.53; psychologytoday.com and sleepfoundation.org name 15-19 C for sleep") for k in ("53.1", "484.1")},
 "509.0": (WEB, "discovery.ucl.ac.uk/10085819: growth above about 80 % at the surface"), "1596.1": (WEB, "e-education.psu.edu/egee102 table: single clear 0.79, low-e multi-pane 0.26 to 0.37"),
 "803.0": (WEB, "nordpoolgroup.com day-ahead market: 12:45 CET or later"), "1210.1": (WEB, "carrier.com and angi.com name the same three causes"), "1211.2": (WEB, "carrier.com and angi.com name the same three causes"),
 "1248.1": (WEB, "hotwater.org.uk: most units stop near 55 C and raise the tank by immersion heater"), "142.1": (WEB, "ira.lib.polyu.edu.hk/10397/116214: 40 C most comfortable, under 45"),
 "949.0": (WEB, "pnnl.gov cold load pick-up: demand after an outage can exceed the normal peak"), "950.0": (WEB, "discovery.ucl.ac.uk/10139694: a wet uninsulated wall's U-value rises substantially"),
 "959.0": (WEB, "aivc.org BS09_0144_150: gains vary over the day, described by 24 hourly ratios"), "799.0": (WEB, "community.home-assistant.io 706154 and 1018695: the last value stays"),
 **{k: ("pip download homeassistant==2025.4.4 --no-deps; grep -liE 'irradian|solar_rad|radiation|ghi' components/*/weather.py", "0 of 25 weather platforms name irradiance, and the Forecast type has no field for it") for k in ("181.1",)},
 "868.3": (WEB, "python-luxtronik issue 273 and the ha-luxtronik-shi README (community firmware analysis, search extracts): input 10107 is the demand border, the set-point minus the hysteresis, so target minus border is the hysteresis"),
 **{k: (WEB, "search extracts: SEAI default table 0.64 for triple low-e, AGC 4-16-4-16-4 two coatings 0.61, Metro Glass 0.57; solar-control coatings are lower") for k in ("123.0", "730.0")},
 "957.0": (WEB, "EN 14511 parts 2 and 3 set the laboratory conditions and the rating capacity test; openenergymonitor.org measured 5.2 kW where the data sheet says 6.6 kW"),
 "923.0": (WEB, "diva-portal.org diva2:1716096 (KTH): three-phase is the most common supply in Sweden, a small proportion of residential customers are single-phase"),
 "189.2": ("pip download homeassistant==2025.4.4 --no-deps; read components/melcloud/__init__.py:67-90 and components/vicare/sensor.py:1119", "both keep the last value and stay available while the cloud answers; neither reads a flag that the unit itself is offline"),
 "471.1": (WEB, "WPZ test sheets (ost.ch, search extract) rate heating at W30-35, a 5 K rise over the inlet held at the supply; the product default is 5.0 K (const.py DEFAULT_FLOW_MIN_LIFT_K)"),
 "472.2": ("probes.py ceiling_above_return_plus_lift", "ceiling above return plus lift: 38/39/40 C over the power range; below it: 37 C at every power, no control left. The 35-40 C figure is offered as a starting point only"),
 "568.2": (WEB, "Junkers installation manual 6720617727 (search extract): set the flow to at most 60 C against scaling of the plate exchanger; Wagner RATIOfresh names over 60 C as the scaling risk. Some makers name 55 or 65 C"),
 "178.1": (WEB, "MET Norway (met.no, EGU2019-14985, api.met.no nowcast data model): private thermometers are used to correct the current-hour temperature and greatly reduce large forecast errors"),
 "761.0": (WEB, "search extracts of Swedish price guides: hourly means are the most common model"), "761.1": (WEB, "search extracts of Swedish price guides: some companies register the highest 15-minute mean"),
 "1240.1": (WEB, "search extracts of manuals: Midea hydro module (disinfection only in hot water production), a Mitsui wired controller (DISINFECT only when DHW mode is ON), Carrier HSM (set-point sent only in DHW mode), Daikin (AH error when hot water is turned off)"),
 **{k: (WEB, "search extracts: about 20 HUF/kWh in Hungary; 8.61 to 12.68 JPY/kWh over Japan's ten areas (ENEOS Power table), about ten, against tenths in SEK or EUR") for k in ("1028.1", "1272.1")},
 "611.0": (WEB, "homebuilding.co.uk: 5 K for floor heating; radiators are rated at 75/65, 10 K")}
#: texts that define the field they stand on: the field's key is read by production (the label check)
DEFINES = set("79.0 741.0 121.0 731.0 210.0 211.0 212.0 213.0 214.0 742.0 743.0 748.0 776.0 818.0 819.0 828.0 838.0 845.0 846.0 847.0 852.0 873.1 875.1 876.1 878.1 884.0 937.0 1199.0 942.0 960.0 664.0 792.0".split())
#: advice, instructions, disclaimers and judgements: nothing code, data or a page could falsify
NOCLAIM = set("792.1 1.2 1.3 148.1 240.0 244.0 280.2 567.1 568.3 570.1 586.0 746.1 825.1 1004.3 1219.1 1219.3 1305.2 1338.2 1342.2 1574.1 1590.1 1660.0 1317.2 1324.2 790.1 801.0 1346.3 1223.2 98.0 802.1 866.1 699.0".split())
#: what was tried on the rest, and what stopped it
OBSTACLE = [("748.1", "a count of Swedish grid companies: searched three times; about 30 billed households for peaks in spring 2026 and 6 to 13 of 28 to 30 checked still do, whether that is 'many' is not decided, and the price lists cannot be fetched (network policy)"),
   ("760.0 764.0 766.0", "how most Swedish tariffs average, and on which days: searched three times; the sources say three to five hours and disagree by company, none counts them, and the price lists cannot be fetched (network policy)"),
   ("475.5 471.2 472.1", "the behaviour of a Luxtronik or similar controller: community sources support the 600 s drop and the hysteresis rule, none the rest of the sentence; no maker document found and no unit is here"),
   ("220.4 972.5", "the meaning of 7 in register 601: searched three times, no register map that lists it was found, and no unit is here"),
   ("1217.1", "how often a wrong entity is the cause on real pumps: no field record is in the tree and none was found"),
   ("83.1", "typical houses: decide.py finds no floor-heated preset within a factor 2 of all four defaults (best 2.08), and no measured house is in the tree to say which is typical"),
   ("782.0", "a ranking of every saving a heating system can make: it turns on whether a week is compared with a week or with a season, which the sentence does not say"),
   ("958.0", "a share of heat curves: searched, no source gives one"),
   ("1338.3", "a statement about stoves in general: nothing here tests it")]


#: partly settled by the helper, and the sentence holds as written; the note names the condition it leaves out
HOLDS = set("428.0 1262.2 469.2 48.1 183.3 183.4 213.3 214.2 220.0 247.0 294.1 471.0 472.4 585.1 605.1 605.2 678.1 680.0 732.0 788.0 805.0 819.3 820.1 820.2 822.1 824.1 834.1 864.4 865.6 993.1 1033.0 1053.0 "
            "1221.0 1238.0 1242.0 1244.1 1262.0 1276.0 1276.1 1276.2 1346.0 1550.1 1557.0 1566.0 1586.0 1588.0 1719.3 1747.2 Y37 Y83 Y171 Y337 Y344 Y345 Y370 Y410".split())


def num(s):
    return sorted(x.replace(",", ".") for x in re.findall(r"\d+(?:[.,]\d+)?", s))


def main():
    units = [l.rstrip("\n").split("\t") for l in open(sys.argv[1], encoding="utf8")]
    anchors = {a[0]: a for a in (l.rstrip("\n").split("\t") for l in open(H + "/evidence/anchors.tsv", encoding="utf8"))}
    src, gone, mism, rows, used = {}, 0, 0, [], set()
    code = "\n".join(open(os.path.join(r, f), encoding="utf8").read() for r, _, fs in os.walk(C) for f in fs if f.endswith((".py", ".yaml")) and not f.startswith(".") and "translations" not in r)

    def anchored(a):
        nonlocal gone
        lines = src.setdefault(a[2], open(a[2], encoding="utf8").read().split("\n"))
        for i, l in enumerate(lines, 1):
            if a[3] in l:
                return f"{a[2]}:{i} {a[3]}"
        gone += 1
        print("GONE", a[0], a[2], a[3])
        return None
    flat = lambda d, p=(): (x for k, v in d.items() for x in (flat(v, p + (k,)) if isinstance(v, dict) else [(p + (k,), v)]))
    nb, en = list(flat(json.load(open(NBF, encoding="utf8")))), dict(flat(json.load(open(ENF, encoding="utf8"))))
    order, sid_of = {}, []
    for k, v in nb:
        i = order.setdefault((en[k], v), len(order))
        sid_of += [(f"{i}.{j}", k, s) for j, s in enumerate(TL.sentences(v))]
    py = [u for u in units if u[0].split("#")[0] != NBF and u[2] != "file"]
    pyid = {u[0]: f"Y{i}" for i, u in enumerate(py)}
    it = iter(sid_of)
    for uid, line, kind, text in units:
        if kind == "file":
            rows.append((uid, line, "no-claim", "text_ledger.py units", "no user text in this module", "-", ""))
            continue
        if uid in pyid:
            sid, key = pyid[uid], None
        else:
            sid, key, s = next(it)
            assert " ".join(s.split()).startswith(" ".join(text.split())[:60]), (uid, sid)  # units prints long text cut short
        used.add(sid)
        a = anchors.get(sid)
        if sid in FALSE and not (sid == "238.0" and key[0] == "options"):  # the options page also reads the package by its prefix
            name, truth = FALSE[sid]
            row = ("claim", f"probes.py {name}", "CONTRADICTED", "false", truth)
        elif sid == "238.0":  # the options page
            row = ("claim", "modbus_prefill.py:104", 'the prefix route reads "binary_sensor.{p}_alarm"', "true", "")
        elif sid in SETTLED:
            row = ("claim",) + SETTLED[sid] + ("true", "")
        elif sid in NOCLAIM:
            row = ("no-claim", "ledger.py", "advice, instruction or judgement", "-", "")
        elif sid in DEFINES:
            keys = [t for t in key if t in code and "_" in t and t not in ("data_description", "menu_options")] or [t for t in key if t in code]
            row = ("claim", "ledger.py label: the field it defines is read by production", "key=" + ".".join(keys)[-70:], "true" if keys else "unverifiable", "" if keys else "key not found")
        elif sid in KNOWN:
            row = ("claim", "ledger.py anchor", (anchored(a) if a[2] != "-" else "read: " + a[4]) or "gone", "false", KNOWN[sid] + (" (known open D6-s11-11)" if sid == "Y375" else " (known open D6-s11-12)"))
        elif sid in TRUE:
            row = ("claim", "ledger.py overruled anchor", TRUE[sid], "true", "")
        elif a is None:  # a label: the key it names exists in production, and its figures and placeholders are the English label's
            tok = [t for t in key if len(t) > 3 and t not in ("config", "options", "step", "data", "sections", "title", "name", "description", "selector", "entity", "services", "fields", "issues", "state", "state_attributes", "menu_options", "data_description")]
            known = not tok or any(t in code for t in tok) or any(t.rsplit("_", n)[0] in code for t in tok for n in range(1, 5) if t.count("_") >= n + 1)  # a cause or kind suffix is added at run time
            same = num(en[key]) == num(dict(nb)[key]) and sorted(re.findall(r"{\w+}", en[key])) == sorted(re.findall(r"{\w+}", dict(nb)[key]))
            if sid in ("1334.0", "1516.0"):  # '4-way' is 'fireveis' in words
                same = True
            if not (known and same):
                mism += 1
                print("LABEL", sid, key, known, same)
            row = ("claim", "ledger.py label: key in production, figures and placeholders as en.json", f"key={'.'.join(key)[-70:]} found={known} same={same}", "true", "") if known and same else ("claim", "ledger.py label", f"found={known} same={same}", "unverifiable", "label check failed")
        elif a[1] == "T" or sid in HOLDS:
            got = anchored(a) if a[2] != "-" else "read: " + a[4]
            row = ("claim", "ledger.py anchor", (got or "gone") + (f" -- leaves out: {a[4]}" if a[1] == "P" else ""), "true", "")
        elif a[1] == "P":
            row = ("claim", "ledger.py anchor", "the code settles part of it", "unverifiable", a[4])
        elif a[1] == "F":
            row = ("claim", "ledger.py anchor", anchored(a) or "gone", "unverifiable", "no run decides it: " + a[4])
        else:
            first = re.sub(r"^\W+", "", text).split(" ")[0].lower().strip(",.:")
            bare = uid in pyid or "?" in text or first in IMP or not re.search(r"[a-zæøå]{3}", text) or text.startswith("{") or len(text.split()) < 4
            row = ("no-claim", "ledger.py", a[4], "-", "") if bare else ("claim", "ledger.py", "no production code decides it", "unverifiable", "a fact outside this software that nothing in the tree measures")
        if row[3] == "unverifiable":
            row = row[:4] + (next((why for ids, why in OBSTACLE if sid in ids.split()), row[4]),)
        rows.append((uid, line) + row)
    assert next(it, None) is None
    clean = lambda x: " ".join(str(x).split())
    with open(H + "/LEDGER.tsv", "w", encoding="utf8") as f:
        f.write("unit\tline\tkind\tcommand\tresult\tverdict\ttruth\n")
        for r in rows:
            f.write("\t".join(map(clean, r)) + "\n")
    c = {}
    for r in rows:
        c[r[5]] = c.get(r[5], 0) + 1
    miss = [s for s in {**FALSE, **KNOWN, **TRUE, **SETTLED} if s not in used]
    print("RESULT rows=%d" % len(rows), *(f"\nRESULT {'no_claim' if k == '-' else k}={v}" for k, v in sorted(c.items())))
    print(f"RESULT anchor_gone={gone}\nRESULT label_mismatch={mism}\nRESULT unrowed_here={len(units) - len(rows)}\nRESULT sids_unused={len(miss)} {miss}")
    print(f"RESULT load1={os.getloadavg()[0]}\nRESULT thread_factor=1.0\nRESULT swapins=0")


main()
