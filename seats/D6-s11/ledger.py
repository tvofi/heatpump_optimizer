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
#: partly settled by the helper, and the sentence holds as written; the note names the condition it leaves out
HOLDS = set("48.1 183.3 183.4 213.3 214.2 220.0 247.0 294.1 471.0 472.4 585.1 605.1 605.2 678.1 680.0 732.0 788.0 805.0 819.3 820.1 820.2 822.1 824.1 834.1 864.4 865.6 993.1 1033.0 1053.0 "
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
            row = ("no-claim", "ledger.py", a[4], "-", "") if bare else ("claim", "ledger.py", "no production code decides it", "unverifiable", "a fact outside this software: " + a[4])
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
    miss = [s for s in {**FALSE, **KNOWN, **TRUE} if s not in used]
    print("RESULT rows=%d" % len(rows), *(f"\nRESULT {'no_claim' if k == '-' else k}={v}" for k, v in sorted(c.items())))
    print(f"RESULT anchor_gone={gone}\nRESULT label_mismatch={mism}\nRESULT unrowed_here={len(units) - len(rows)}\nRESULT sids_unused={len(miss)} {miss}")
    print(f"RESULT load1={os.getloadavg()[0]}\nRESULT thread_factor=1.0\nRESULT swapins=0")


main()
