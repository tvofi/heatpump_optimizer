"""Build rows_c_py_a.tsv: one row per chunk unit, executing each claim's check from the worktree root."""
import subprocess, sys, pathlib
SP = pathlib.Path("/tmp/claude-0/-home-user-heatpump-optimizer/ed959517-1161-575d-9126-fa658abe91b9/scratchpad")
W, T = SP / "wt", SP / "tmp_c_py_a"
units = [l.rstrip("\n").split("\t") for l in open(SP / "ledger/c_py_a", encoding="utf-8")]
PY = "PYTHONPATH=tests/hastub:. python3 "


def C(*a):
    return PY + f"{T}/chk.py " + " ".join(a)


def S(line):
    return PY + f"{T}/store_chk.py {line}"


def G(i):
    f, line = units[i - 1][0].split("#")[0], units[i - 1][1]
    return f"python3 {T}/guard.py {f} {line}"


D = {}  # index -> (command, verdict, truth)


def claim(idx, cmd, verdict="true", truth=""):
    for i in ([idx] if isinstance(idx, int) else idx):
        D[i] = (cmd if not callable(cmd) else cmd(i), verdict, truth)


# assistant.py
claim(1, C("a_prompt"))
claim([2, 3, 4, 5, 9, 7, 24, 25, 37], G)
claim(6, C("a_scalar"))
claim(list(range(10, 18)), C("a_validators"))
claim([18, 19, 20, 30], C("a_caps"))
claim([21, 22, 23], C("a_scalar"))
claim(27, C("a_tuning_scope"))
claim(29, C("a_setup_excl"))
claim([31, 32, 33, 34], C("a_refusals"))
claim([35, 36], C("a_shape"))
# config_flow.py
for i, lang in zip(range(38, 44), ("en", "sv", "de", "fi", "nb", "da")):
    claim(i, C("cf_preset", lang))
claim(81, C("cf_legionella"))
claim([85, 86], G)
# coordinator.py
claim(93, C("co_smartwrite"))
claim([95, 96, 98, 99, 100, 101, 102, 103, 104, 105, 107, 108, 114, 110, 111, 112, 113, 124, 125, 130, 131, 146, 147, 149,
       166, 167, 168, 186, 187, 188, 194, 195, 198, 204, 207, 220, 221, 224, 227, 228, 230, 234, 237, 245, 246, 251, 253,
       254, 255, 257, 259, 260, 262, 264, 266, 270, 272, 274], G)
claim(106, G(110).replace("6355", "2392") if False else f"python3 {T}/guard.py custom_components/heatpump_optimizer/coordinator.py 2392")
claim(109, C("co_workercap"))
claim(122, C("co_refitband"), "unverifiable", "the code's refit band is REFIT_BAND_PERCENT=10 (published as band_percent); nothing in the code computes a 7 % lower edge")
claim(128, C("co_refit"))
claim(129, C("co_reset_undo"))
claim(140, C("co_modeexpired"))
claim(144, C("co_reauth"))
claim(145, C("co_solarloc"))
claim(148, C("co_noforecast"))
claim(155, C("co_outage"))
claim(172, C("co_freqrearm"))
claim(222, C("co_snapshot"))
claim(244, C("co_prices4"))
claim(250, C("co_shutdown5"))
claim(271, f"python3 {T}/guard.py custom_components/heatpump_optimizer/coordinator.py 6893", "unverifiable",
      "the line logs whatever count the weather entity returned; no check that the forecast spans 24 h or more")
# narrative.py
EN = ["cheap_price", "comfort_floor", "room_floor", "preheat_weather", "scheduled", "terminal_value", "solar_surplus",
      "dhw_window", "dhw_ready", "dhw_preheat", "legionella", "manual_plan", "idle", "idle_other_channel", "idle_fuse",
      "idle_solar", "idle_dearer", "idle_coasting", "pump_mode", "untagged"]
CLASSIFIED = {"cheap_price", "comfort_floor", "preheat_weather", "scheduled", "terminal_value", "solar_surplus", "legionella",
              "idle_other_channel", "idle_fuse", "idle_solar", "idle_dearer", "idle_coasting", "dhw_window", "dhw_ready", "dhw_preheat"}
for i, k in zip(range(318, 338), EN):
    claim(i, C("na_classify") if k in CLASSIFIED else C("na_others"))
NOIDLE = [k for k in EN if k != "idle"]
for start, lang, keys in ((338, "sv", NOIDLE), (357, "de", EN), (377, "fi", NOIDLE), (396, "nb", NOIDLE), (415, "da", NOIDLE)):
    for j, k in enumerate(keys):
        claim(start + j, C("na_parity", lang, k))
# services.py
claim(435, C("sv_block"))
claim([436, 437, 439, 440, 442, 446, 447, 449, 452, 453, 454, 464, 465, 466, 467, 471, 475, 477], G)
claim([438, 448], C("co_prices4"))
claim(441, C("sv_boostrange"))
claim(443, C("co_refit"))
claim(444, C("co_snapshot"))
claim([450, 451], C("sv_zone"))
claim(455, C("co_reset_undo"))
claim([456, 457], C("sv_deadband"))
claim(472, C("sv_onesource"))
claim(473, C("sv_12"))
claim(474, C("sv_suggest"), "false",
      "in the suggest_settings action an empty reply with no AI Task entity raises 'Fill either the reply field or the AI Task entity, not both.'; nothing goes back (the go-back exists only in the options-flow assistant page)")
claim(476, C("sv_60"))
claim(477, G)
# store.py
for i in range(478, 537):
    f, line = units[i - 1][0].split("#")[0], units[i - 1][1]
    if i in (478, 509, 514, 530, 535):
        claim(i, G)
    elif i in (513, 528, 529):
        continue
    else:
        claim(i, S(line))
# sysid.py
claim([537, 539], C("sy_sweep"))
claim([538, 542, 543], C("sy_bar"))
claim([541, 546, 547, 549, 552, 555, 556, 557, 558, 559, 560, 561, 562, 563, 564, 565, 566, 567, 568, 573, 574, 575, 576,
       577, 578, 579, 581, 582, 583, 586, 588, 590, 591, 592, 593, 594, 595, 596, 597, 600, 603, 604, 606], G)
claim(544, C("sy_nextpress"))
claim(548, C("sy_valve"))
claim([553, 554], C("sy_mindays"))
claim(572, C("sy_start"))

# overrides where the AST guard is not the deciding line
claim(7, C("a_scalar"))
claim(124, C("src", "coordinator", "'if abs(residual) <= HOUSE_LOSS_MAX_RESIDUAL'"))
claim(125, C("co_workercap"))
claim(187, C("src", "coordinator", "'return solve_gate.mark_first_solve_pending(payload'"))
claim(436, C("src", "services", "'tankless = [entry_id for entry_id, coord in coords if not has_hot_water(coord)]'"))
claim([478, 514, 535], f"grep -c 'version mismatch, older or newer, logs a WARNING\\|default hook raises NotImplementedError\\|downgrade leaves the store' {T}/fb.out")
claim(546, C("src", "sysid", "'np.ptp(price_horizon) <= 0.0'"))
claim(547, C("src", "sysid", "'return SWEEP_WARM_REASON if band < SWEEP_MIN_BAND_K'"))
claim(549, C("src", "sysid", "'(\"no_flow\", \", and \", _NO_FLOW)'"))
claim(552, C("src", "sysid", "'if learner_samples >= cfg.converged_samples:'"))
for i, key in zip(range(555, 560), ("running", "sweep_no_flow", "sweep_narrow", "slab_unconfigured", "cannot_arm")):
    claim(i, C("src", "sysid", f"'ArmCause(\"{key}\")'"))

cache = {}
out = []
for i, u in enumerate(units, 1):
    uid, line, kind = u[0], u[1], u[2]
    if i not in D:
        out.append([uid, line, "no-claim", "", "", "-", ""])
        continue
    cmd, verdict, truth = D[i]
    if cmd not in cache:
        r = subprocess.run(cmd, shell=True, cwd=W, capture_output=True, text=True, timeout=300)
        cache[cmd] = " ".join((r.stdout.strip().splitlines() or [r.stderr.strip()[-200:]])[-1:]).replace("\t", " ")[:400]
    out.append([uid, line, "claim", cmd, cache[cmd], verdict, truth])
with open(SP / "ledger/rows_c_py_a.tsv", "w", encoding="utf-8") as fh:
    for r in out:
        fh.write("\t".join(x.replace("\t", " ").replace("\n", " ") for x in r) + "\n")
print(len(out), sum(1 for r in out if r[2] == "claim"))
