#!/usr/bin/env python3
"""Render real-browser previews for R13-LOOK-BACK from the prototype card and spike answers.

Usage:
  TZ=Europe/Stockholm python3 previews/render_previews.py \\
    --card <path/to/heatpump-optimizer-card.js> \\
    --plan <path/to/plandata.json> \\
    --answers <path/to/answers_dir> \\
    --out previews
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

HOUR_MS = 3_600_000
ISO_RE = re.compile(r"^\d{4}-\d\d-\d\dT")

THEMES = {
    "light": (
        "--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#212121;"
        "--secondary-text-color:#727272;--text-primary-color:#ffffff;--disabled-text-color:#bdbdbd;"
        "--primary-background-color:#fafafa;--secondary-background-color:#e5e5e5;"
        "--card-background-color:#ffffff;--divider-color:rgba(0,0,0,.12);--error-color:#db4437;"
        "--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;"
    ),
    "dark": (
        "--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#e1e1e1;"
        "--secondary-text-color:#9b9b9b;--text-primary-color:#ffffff;--disabled-text-color:#6f6f6f;"
        "--primary-background-color:#111111;--secondary-background-color:#282828;"
        "--card-background-color:#1c1c1c;--divider-color:rgba(225,225,225,.12);--error-color:#db4437;"
        "--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;"
    ),
}

SPACE_ID = "sensor.heat_pump_optimizer_plan_space_heating"
DHW_ID = "sensor.heat_pump_optimizer_plan_dhw_heating"
SOLAR_ID = "sensor.heat_pump_optimizer_solar_irradiance"


def parse_ms(ts: str) -> int:
    dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return int(round(dt.timestamp() * 1000))


def shift_iso_tree(obj: Any, shift_ms: int) -> Any:
    if isinstance(obj, dict):
        return {k: shift_iso_tree(v, shift_ms) for k, v in obj.items()}
    if isinstance(obj, list):
        return [shift_iso_tree(v, shift_ms) for v in obj]
    if isinstance(obj, str) and ISO_RE.match(obj):
        ms = parse_ms(obj) + shift_ms
        return datetime.fromtimestamp(ms / 1000, timezone.utc).isoformat().replace("+00:00", "Z")
    return obj


def solar_forecast_for(plan: dict[str, Any]) -> list[dict[str, Any]]:
    return [{"t": row["t"], "ghi": row.get("ghi", 0)} for row in plan.get("solar_forecast", [])]


def plan_states(plan: dict[str, Any], *, include_solar: bool = True, zone_groups: bool = False) -> dict[str, Any]:
    sp = plan["space_plan"]
    dhw = plan["dhw_plan"]
    space_attrs: dict[str, Any] = {
        "forecast": sp["forecast"],
        "slots": sp["slots"],
        "total_energy_kwh": sp["total_energy_kwh"],
        "total_cost": sp["total_cost"],
        "active_now": sp["active_now"],
        "friendly_name": "Space Heating Plan",
        "plan_kind": "space",
    }
    if zone_groups:
        n = len(sp["forecast"])
        space_attrs["setup_topology"] = {"zone_emitters": {"zone_up": None, "zone_down": None}}
        space_attrs["zones"] = [
            {"group_id": "up", "label": "Upper floor", "measured": True},
            {"group_id": "down", "label": "Lower floor", "measured": True},
        ]
        space_attrs["zone_forecast"] = {
            "up": [round(20.5 + 0.5 * ((i % 24) / 24), 2) for i in range(n)],
            "down": [round(21.4 - 0.3 * ((i % 24) / 24), 2) for i in range(n)],
        }
    out: dict[str, Any] = {
        SPACE_ID: {
            "state": "3 slots planned",
            "attributes": space_attrs,
        },
        DHW_ID: {
            "state": "4 slots planned",
            "attributes": {
                "forecast": dhw["forecast"],
                "slots": dhw["slots"],
                "total_energy_kwh": dhw["total_energy_kwh"],
                "total_cost": dhw["total_cost"],
                "active_now": dhw["active_now"],
                "friendly_name": "DHW Heating Plan",
                "plan_kind": "dhw",
            },
        },
    }
    if include_solar:
        out[SOLAR_ID] = {
            "state": "120",
            "attributes": {
                "forecast": solar_forecast_for(plan),
                "source": "open_meteo",
                "friendly_name": "Solar Irradiance",
                "plan_kind": "solar",
            },
        }
    return out


def make_empty_day(template: dict[str, Any], day: str) -> dict[str, Any]:
    start = datetime.fromisoformat(f"{day}T00:00:00+01:00")
    return {
        **template,
        "day": day,
        "start": start.astimezone(timezone.utc).isoformat(),
        "end": (start + timedelta(days=1)).astimezone(timezone.utc).isoformat(),
        "space": [],
        "dhw": [],
        "sun": [],
        "zones": {},
        "runs": [],
        "totals": {
            "space": None,
            "dhw": None,
            "cost": None,
            "ran_s": None,
            "of_h": 24.0,
            "known_h": 0.0,
            "metered_h": 0.0,
            "priced_h": 0.0,
        },
    }


def build_scenarios(answers_dir: Path, raw_plan: dict[str, Any]) -> list[dict[str, Any]]:
    read = lambda name: json.loads((answers_dir / f"{name}.json").read_text(encoding="utf-8"))
    fortnight = read("fortnight")
    through_str = next(d["through"] for d in fortnight.values() if d.get("through"))
    through_ms = parse_ms(through_str)
    now_fn_ms = through_ms + 7 * 60_000
    today_fn = next(
        d["day"] for d in fortnight.values() if parse_ms(d["start"]) <= now_fn_ms < parse_ms(d["end"])
    )
    fn_empty_tpl = fortnight["2026-11-29"]

    def make_shifted(anchor_ms: int, **kw: Any) -> dict[str, Any]:
        plan_first = parse_ms(raw_plan["space_plan"]["forecast"][0]["t"])
        return plan_states(shift_iso_tree(raw_plan, anchor_ms - plan_first), **kw)

    def single_day_scenario(
        name: str,
        answer_name: str,
        *,
        steps: int = 2,
        save: bool = False,
        at_offset_h: int = 9,
        include_solar: bool = True,
        zone_groups: bool = False,
        langs: list[str] | None = None,
        clear_sun: bool = False,
    ) -> dict[str, Any]:
        d = read(answer_name)
        if clear_sun:
            d = {**d, "sun": []}
        day = d["day"]
        if name == "missing_day":
            # Use the record's own empty-day answer (`before_the_record.json`)
            # with clock set on the next day so one step back opens it.
            today = (datetime.fromisoformat(day) + timedelta(days=1)).date().isoformat()
            at_ms = parse_ms(f"{today}T09:00:00Z")
            empty_today = make_empty_day(d, today)
            answers = {day: d, today: empty_today}
            steps = 2
        else:
            today = (datetime.fromisoformat(f"{day}T12:00:00Z") + timedelta(days=1)).date().isoformat()
            at_ms = parse_ms(d["end"]) + 30 * 60_000 + at_offset_h * HOUR_MS
            answers = {day: d, today: make_empty_day(fn_empty_tpl, today)}
        return {
            "name": name,
            "states": make_shifted(
                parse_ms(d["through"]) if d.get("through") else at_ms,
                include_solar=include_solar,
                zone_groups=zone_groups,
            ),
            "answers": answers,
            "today": today,
            "at_ms": at_ms,
            "steps": steps,
            "to_oldest": False,
            "save": save,
            "refuse": False,
            "langs": langs or ["en", "de"],
        }

    fn_states = make_shifted(through_ms)
    # Rule 3 today seam: record ends 60 min before the clock's quarter (4 empty quarters).
    today_rec = fortnight[today_fn]
    seam_cut_ms = through_ms - 60 * 60_000
    seam_cut_iso = datetime.fromtimestamp(seam_cut_ms / 1000, timezone.utc).isoformat()
    today_seam = {
        **today_rec,
        "through": seam_cut_iso,
        "space": [r for r in today_rec["space"] if parse_ms(r["t"]) < seam_cut_ms],
        "dhw": [r for r in today_rec["dhw"] if parse_ms(r["t"]) < seam_cut_ms],
        "sun": [r for r in today_rec["sun"] if parse_ms(r["t"]) < seam_cut_ms],
        "runs": [
            {**r, "end": min(r["end"], seam_cut_iso)}
            for r in today_rec["runs"]
            if parse_ms(r["start"]) < seam_cut_ms
        ],
        "totals": {
            **today_rec["totals"],
            "known_h": max(0.0, today_rec["totals"]["known_h"] - 1.0),
            "metered_h": max(0.0, today_rec["totals"]["metered_h"] - 1.0),
            "priced_h": max(0.0, today_rec["totals"]["priced_h"] - 1.0),
        },
    }
    today_gap_answers = {**fortnight, today_fn: today_seam}
    clock_q_ms = (now_fn_ms // (15 * 60_000)) * (15 * 60_000)

    none_yet_day = make_empty_day({**fn_empty_tpl, "first": None, "through": None}, today_fn)
    return [
        {
            "name": "yesterday",
            "states": fn_states,
            "answers": fortnight,
            "today": today_fn,
            "at_ms": now_fn_ms,
            "steps": 2,
            "to_oldest": False,
            "save": False,
            "refuse": False,
            "langs": ["en", "de"],
        },
        {
            "name": "save_note",
            "states": fn_states,
            "answers": fortnight,
            "today": today_fn,
            "at_ms": now_fn_ms,
            "steps": 2,
            "to_oldest": False,
            "save": True,
            "refuse": False,
            "langs": ["en", "de"],
        },
        {
            "name": "two_weeks_back",
            "states": fn_states,
            "answers": fortnight,
            "today": today_fn,
            "at_ms": now_fn_ms,
            "steps": 0,
            "to_oldest": True,
            "save": False,
            "refuse": False,
            "langs": ["en", "de"],
        },
        single_day_scenario("three_missing_hours", "hole", steps=2),
        single_day_scenario("missing_day", "before_the_record", steps=2),
        single_day_scenario("day_23h", "change_March", steps=2),
        single_day_scenario("day_25h", "change_October", steps=2),
        # Additional required states (G45-E revise point 1)
        {
            "name": "today",
            "states": make_shifted(clock_q_ms),
            "answers": today_gap_answers,
            "today": today_fn,
            "at_ms": now_fn_ms,
            "steps": 1,
            "to_oldest": False,
            "save": False,
            "refuse": False,
            "langs": ["en", "de"],
        },
        {
            "name": "unread",
            "states": fn_states,
            "answers": fortnight,
            "today": today_fn,
            "at_ms": now_fn_ms,
            "steps": 1,
            "to_oldest": False,
            "save": False,
            "refuse": True,
            "langs": ["en", "de"],
        },
        {
            "name": "none_yet",
            "states": fn_states,
            "answers": {today_fn: none_yet_day},
            "today": today_fn,
            "at_ms": now_fn_ms,
            "steps": 1,
            "to_oldest": False,
            "save": False,
            "refuse": False,
            "langs": ["en", "de"],
        },
        single_day_scenario("no_hot_water", "plain_no_hot_water", steps=2),
        single_day_scenario("no_meter", "house_no_meter_frequency", steps=2),
        single_day_scenario("partial_meter", "partial_meter", steps=2),
        single_day_scenario("two_floors", "two_floors", steps=2),
        single_day_scenario("zone_groups", "zone_groups", steps=2, zone_groups=True),
        single_day_scenario("no_room_sensor", "house_no_sensor_at_all", steps=2),
        single_day_scenario("no_solar", "house_meter_one_zone_hot_water", steps=2, include_solar=False, clear_sun=True),
        single_day_scenario("fi_long_date", "fi_long_date", steps=2, langs=["fi"]),
    ]


INSPECT_AND_MOUNT_JS = r"""
async (cfg) => {
  const { themeCss, dark, lang, states, answers, today, steps, toOldest, save, refuse } = cfg;
  // Do NOT set `color-scheme: dark` on `html`, so `.day-text` and other controls
  // prove they carry explicit theme colors rather than leaning on UA defaults.
  const style = document.createElement("style");
  style.textContent =
    `html{${themeCss};background:var(--primary-background-color)}` +
    `body{margin:0;padding:8px;font-family:"Liberation Sans",Arial,sans-serif;color:var(--primary-text-color);` +
    `background:var(--primary-background-color)}` +
    `ha-card{display:block;background:var(--card-background-color);color:var(--primary-text-color);` +
    `border-radius:12px;border:1px solid var(--divider-color)}` +
    `heatpump-optimizer-card{display:block;width:100%}`;
  document.head.appendChild(style);

  const card = document.createElement("heatpump-optimizer-card");
  document.body.appendChild(card);
  card.setConfig({ type: "custom:heatpump-optimizer-card" });
  const asked = [];
  card.hass = {
    states,
    language: lang,
    locale: { language: lang },
    config: { currency: "SEK" },
    themes: { darkMode: dark },
    user: { is_admin: false },
    callWS: async () => ({ config_entry_id: "e1" }),
    callApi: async (_m, p) => { throw new Error("recorder called: " + p); },
    callService: async (_domain, _service, data) => {
      const day = data.day || today;
      asked.push(data.day || "today");
      if (refuse) throw new Error("refused");
      const d = answers[day];
      if (!d) throw new Error("missing fixture day " + day);
      return { response: { days: { e1: d } } };
    },
  };

  card._onCardClick({});
  if (toOldest) {
    for (let i = 0; i < 30; i++) {
      const back = card.shadowRoot.querySelector(".day-back");
      if (!back || back.disabled) break;
      await card.dayBar.go(-1);
    }
  } else {
    for (let i = 0; i < steps; i++) {
      await card.dayBar.go(-1);
    }
  }
  if (save) {
    const btn = card.shadowRoot.querySelector(".day-save");
    if (btn) btn.click();
  }
  await document.fonts.ready;
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  const dlg = card.shadowRoot.querySelector("dialog[open]");
  return {
    day: card.dayBar.day,
    asked,
    dlgScrollH: dlg ? Math.ceil(dlg.scrollHeight) : 0,
    dlgClientH: dlg ? Math.ceil(dlg.clientHeight) : 0,
  };
}
"""

MEASURE_JS = r"""
() => {
  const card = document.querySelector("heatpump-optimizer-card");
  const root = card.shadowRoot;
  const dlg = root.querySelector("dialog[open]");
  if (!dlg) return { error: "no open dialog" };
  const dlgRect = dlg.getBoundingClientRect();

  const rgba = (s) => {
    const m = (s || "").match(/rgba?\(([^)]+)\)/);
    if (!m) return [0, 0, 0, 0];
    const parts = m[1].split(/[,\s/]+/).filter(Boolean).map(Number);
    return [parts[0] || 0, parts[1] || 0, parts[2] || 0, parts.length > 3 ? parts[3] : 1];
  };
  const lum = ([r, g, b]) => {
    const f = (v) => {
      v /= 255;
      return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
    };
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
  };
  const ratio = (a, b) => {
    const l1 = lum(a), l2 = lum(b);
    return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
  };
  const bgOf = (el) => {
    let cur = el;
    while (cur && cur.nodeType === 1) {
      const c = rgba(getComputedStyle(cur).backgroundColor);
      if (c[3] >= 0.99) return c;
      cur = cur.parentElement || (cur.getRootNode && cur.getRootNode().host) || null;
    }
    return [255, 255, 255, 1];
  };
  const blend = (fg, bg) => [
    fg[0] * fg[3] + bg[0] * (1 - fg[3]),
    fg[1] * fg[3] + bg[1] * (1 - fg[3]),
    fg[2] * fg[3] + bg[2] * (1 - fg[3]),
    1,
  ];
  const fgOf = (el, cs, bg) => {
    const c = rgba(cs.color);
    const op = parseFloat(cs.opacity);
    const a = Number.isFinite(op) ? c[3] * op : c[3];
    return blend([c[0], c[1], c[2], a], bg);
  };
  const r2 = (n) => Math.round(n * 100) / 100;

  const daybar = dlg.querySelector(".daybar");
  const daybarRect = daybar ? daybar.getBoundingClientRect() : null;
  const barItems = daybar
    ? [...daybar.children].map((el) => {
        const r = el.getBoundingClientRect();
        const cs = getComputedStyle(el);
        const bg = bgOf(el);
        const fg = fgOf(el, cs, bg);
        return {
          cls: [...el.classList].join("."),
          tag: el.tagName.toLowerCase(),
          text: (el.textContent || "").trim(),
          disabled: !!el.disabled,
          x: r2(r.left),
          y: r2(r.top),
          w: r2(r.width),
          h: r2(r.height),
          right: r2(r.right),
          bottom: r2(r.bottom),
          scrollW: Math.ceil(el.scrollWidth),
          clientW: Math.ceil(el.clientWidth),
          clippedRight: r.right > dlgRect.right + 0.5,
          contrast: r2(ratio(fg, bg)),
          opacity: r2(parseFloat(cs.opacity)),
        };
      })
    : [];

  const overlaps = [];
  for (let i = 0; i < barItems.length; i++) {
    for (let j = i + 1; j < barItems.length; j++) {
      const a = barItems[i], b = barItems[j];
      const ox = Math.min(a.right, b.right) - Math.max(a.x, b.x);
      const oy = Math.min(a.bottom, b.bottom) - Math.max(a.y, b.y);
      if (ox > 0.5 && oy > 0.5) overlaps.push([a.cls, b.cls, r2(ox), r2(oy)]);
    }
  }

  const notes = [...dlg.querySelectorAll(".hist-note")].map((el) => {
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    const bg = bgOf(el);
    const fg = blend(rgba(cs.color), bg);
    return {
      cls: [...el.classList].join("."),
      text: (el.textContent || "").trim().slice(0, 180),
      w: r2(r.width),
      h: r2(r.height),
      right: r2(r.right),
      clippedRight: r.right > dlgRect.right + 0.5,
      color: cs.color,
      bg: `rgb(${Math.round(bg[0])},${Math.round(bg[1])},${Math.round(bg[2])})`,
      contrast: r2(ratio(fg, bg)),
    };
  });

  const ta = dlg.querySelector(".day-text");
  const taInfo = ta
    ? (() => {
        const cs = getComputedStyle(ta);
        const bg = bgOf(ta);
        const fg = blend(rgba(cs.color), bg);
        const r = ta.getBoundingClientRect();
        return {
          len: ta.value.length,
          w: r2(r.width),
          h: r2(r.height),
          color: cs.color,
          bg: `rgb(${Math.round(bg[0])},${Math.round(bg[1])},${Math.round(bg[2])})`,
          contrast: r2(ratio(fg, bg)),
          clippedRight: r.right > dlgRect.right + 0.5,
        };
      })()
    : null;

  const dlBtn = dlg.querySelector(".day-file");
  const dlInfo = dlBtn
    ? (() => {
        const cs = getComputedStyle(dlBtn);
        const bg = bgOf(dlBtn);
        const fg = blend(rgba(cs.color), bg);
        const r = dlBtn.getBoundingClientRect();
        return {
          text: (dlBtn.textContent || "").trim(),
          w: r2(r.width),
          h: r2(r.height),
          contrast: r2(ratio(fg, bg)),
          clippedRight: r.right > dlgRect.right + 0.5,
        };
      })()
    : null;

  const legend = dlg.querySelector(".legend-chips");
  const legendInfo = legend
    ? {
        scrollW: Math.ceil(legend.scrollWidth),
        clientW: Math.ceil(legend.clientWidth),
        overflows: legend.scrollWidth > legend.clientWidth + 1,
      }
    : null;

  const svg = dlg.querySelector("svg.chart") || dlg.querySelector(".chartwrap svg");
  const svgRect = svg ? svg.getBoundingClientRect() : null;
  const xTicks = svg
    ? [...svg.querySelectorAll("text")]
        .filter((t) => t.getClientRects().length)
        .map((t) => {
          const r = t.getBoundingClientRect();
          return {
            text: (t.textContent || "").trim(),
            cls: t.getAttribute("class") || "",
            x: r2(r.left),
            y: r2(r.top),
            right: r2(r.right),
            bottom: r2(r.bottom),
            clipped: svgRect ? r.left < svgRect.left - 1 || r.right > svgRect.right + 1 || r.bottom > svgRect.bottom + 1 : false,
          };
        })
    : [];
  const svgOverlaps = [];
  for (let i = 0; i < xTicks.length; i++) {
    for (let j = i + 1; j < xTicks.length; j++) {
      const a = xTicks[i], b = xTicks[j];
      const ox = Math.min(a.right, b.right) - Math.max(a.x, b.x);
      const oy = Math.min(a.bottom, b.bottom) - Math.max(a.y, b.y);
      if (ox > 1 && oy > 1) svgOverlaps.push([a.text, b.text, r2(ox), r2(oy)]);
    }
  }

  const activeEl = root.activeElement;
  const focusCls = activeEl ? ([...activeEl.classList].join(".") || activeEl.tagName.toLowerCase()) : null;
  const laneMoreCount = svg ? svg.querySelectorAll(".lane-more").length : 0;
  const actionedBands = svg ? svg.querySelectorAll(".actioned-band").length : 0;
  const legendChips = legend ? [...legend.querySelectorAll(".chip")].map((c) => (c.textContent || "").trim()) : [];
  const legendNotes = [...dlg.querySelectorAll(".legend-note")].map((el) => (el.textContent || "").trim());

  return {
    viewportW: window.innerWidth,
    docScrollW: Math.ceil(document.documentElement.scrollWidth),
    docClientW: Math.ceil(document.documentElement.clientWidth),
    dlgRect: { x: r2(dlgRect.left), y: r2(dlgRect.top), w: r2(dlgRect.width), h: r2(dlgRect.height), right: r2(dlgRect.right) },
    dlgScrollW: Math.ceil(dlg.scrollWidth),
    dlgClientW: Math.ceil(dlg.clientWidth),
    dlgOverflowsX: dlg.scrollWidth > dlg.clientWidth + 1,
    daybarRect: daybarRect ? { w: r2(daybarRect.width), h: r2(daybarRect.height), right: r2(daybarRect.right) } : null,
    barItems,
    barOverlaps: overlaps,
    focusCls,
    notes,
    taInfo,
    dlInfo,
    legendInfo,
    legendChips,
    legendNotes,
    laneMoreCount,
    actionedBands,
    xTickLabels: xTicks.filter((t) => !t.cls && t.y > (svgRect ? svgRect.bottom - 35 : 0)).map((t) => t.text),
    hasChart: !!svg,
    svgClippedTexts: xTicks.filter((t) => t.clipped).map((t) => t.text),
    svgTextOverlaps: svgOverlaps,
    hasBadText: /NaN|undefined|Infinity/.test(dlg.textContent || ""),
  };
}
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--card", required=True, type=Path)
    ap.add_argument("--plan", required=True, type=Path)
    ap.add_argument("--answers", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--chrome", default=shutil.which("google-chrome") or shutil.which("chromium") or None)
    args = ap.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    raw_plan = json.loads(args.plan.read_text(encoding="utf-8"))
    card_path = str(args.card.resolve())
    scenarios = build_scenarios(args.answers, raw_plan)

    manifest: list[dict[str, Any]] = []
    launch_kw: dict[str, Any] = {"headless": True, "args": ["--no-sandbox"]}
    if args.chrome:
        launch_kw["executable_path"] = args.chrome

    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kw)
        try:
            for sc in scenarios:
                for width in (360, 1000):
                    for theme in ("light", "dark"):
                        for lang in sc["langs"]:
                            fname = f"{sc['name']}_{width}_{theme}_{lang}.png"
                            out_path = args.out / fname
                            locale_map = {"de": "de-DE", "fi": "fi-FI", "en": "en-US"}
                            ctx = browser.new_context(
                                viewport={"width": width, "height": 900},
                                device_scale_factor=1,
                                color_scheme=theme,
                                reduced_motion="reduce",
                                timezone_id="Europe/Stockholm",
                                locale=locale_map.get(lang, "en-US"),
                            )
                            ctx.clock.set_fixed_time(datetime.fromtimestamp(sc["at_ms"] / 1000, timezone.utc))
                            page = ctx.new_page()
                            try:
                                page.set_content(
                                    "<!doctype html><html><head><meta charset=\"utf-8\"></head><body></body></html>"
                                )
                                page.add_script_tag(path=card_path)
                                info = page.evaluate(
                                    INSPECT_AND_MOUNT_JS,
                                    {
                                        "themeCss": THEMES[theme],
                                        "dark": theme == "dark",
                                        "lang": lang,
                                        "states": sc["states"],
                                        "answers": sc["answers"],
                                        "today": sc["today"],
                                        "steps": sc["steps"],
                                        "toOldest": sc["to_oldest"],
                                        "save": sc["save"],
                                        "refuse": sc["refuse"],
                                    },
                                )
                                scrolls_at_900 = info["dlgScrollH"] > info["dlgClientH"] + 2
                                target_h = max(420, min(2200, int((info["dlgScrollH"] + 100) / 0.90)))
                                if target_h != 900:
                                    page.set_viewport_size({"width": width, "height": target_h})
                                    page.wait_for_timeout(80)
                                metrics = page.evaluate(MEASURE_JS)
                                metrics["scrollsAt900"] = scrolls_at_900
                                metrics["capHeight"] = target_h
                                metrics["day"] = info["day"]
                                metrics["askedCount"] = len(info["asked"])
                                page.screenshot(path=str(out_path), full_page=False)
                                manifest.append(
                                    {
                                        "file": fname,
                                        "scenario": sc["name"],
                                        "width": width,
                                        "theme": theme,
                                        "lang": lang,
                                        "metrics": metrics,
                                    }
                                )
                            finally:
                                ctx.close()
        finally:
            browser.close()

    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"rendered {len(manifest)} screenshots into {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
