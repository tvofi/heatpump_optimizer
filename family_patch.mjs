// Throwaway: the card with a family setting, on top of the all-well line. usage: node family_patch.mjs <card with the line> <out>
import { readFileSync, writeFileSync } from "node:fs";
let src = readFileSync(process.argv[2], "utf8");
const swap = (a, b) => { if (src.split(a).length !== 2) throw new Error(`${src.split(a).length - 1} places for: ${a.slice(0, 70)}`); src = src.replace(a, () => b); };
swap("/** The header's status pill: `{ key, tone, text, title }`, or null.", `const FAM = {
  en: ["Too cold", "Too warm", "Hot water", "Pause", "Where?", "Whole house", "Ready by", "OK", "Undo", "Start again", "Show more", "{a}° until {b}.", "There at about {a}.", "Hot water by {a}.", "Paused until {a}. The heat pump runs on its own."],
  sv: ["För kallt", "För varmt", "Varmvatten", "Pausa", "Var?", "Hela huset", "Klart till", "OK", "Ångra", "Starta igen", "Visa mer", "{a}° till {b}.", "Framme ungefär {a}.", "Varmvatten klart till {a}.", "Pausad till {a}. Värmepumpen styr sig själv."],
  de: ["Zu kalt", "Zu warm", "Warmwasser", "Pause", "Wo?", "Ganzes Haus", "Fertig bis", "OK", "Rückgängig", "Wieder starten", "Mehr anzeigen", "{a}° bis {b}.", "Erreicht gegen {a}.", "Warmwasser fertig bis {a}.", "Pausiert bis {a}. Die Wärmepumpe regelt selbst."],
  fi: ["Liian kylmä", "Liian kuuma", "Lämmin vesi", "Tauko", "Missä?", "Koko talo", "Valmis klo", "OK", "Kumoa", "Jatka", "Näytä lisää", "{a}° klo {b} asti.", "Perillä noin klo {a}.", "Lämmin vesi valmis klo {a}.", "Tauolla klo {a} asti. Lämpöpumppu ohjaa itse itseään."],
  nb: ["For kaldt", "For varmt", "Varmtvann", "Pause", "Hvor?", "Hele huset", "Klart til", "OK", "Angre", "Start igjen", "Vis mer", "{a}° til {b}.", "Framme omtrent {a}.", "Varmtvann klart til {a}.", "Satt på pause til {a}. Varmepumpen styrer seg selv."],
  da: ["For koldt", "For varmt", "Varmt vand", "Pause", "Hvor?", "Hele huset", "Klar kl.", "OK", "Fortryd", "Start igen", "Vis mere", "{a}° til {b}.", "Nået omkring {a}.", "Varmt vand klar kl. {a}.", "Sat på pause til {a}. Varmepumpen styrer sig selv."],
};
const FAM_KEY = ["cold", "warm", "water", "pause", "where", "house", "by", "ok", "undo", "resume", "more", "until", "there", "waterby", "paused"];
const F = (key, v = {}) => (FAM[ACTIVE_LANG] || FAM.en)[FAM_KEY.indexOf(key)].replace(/\\{(\\w)\\}/g, (_, n) => v[n]);
const FAM_ICON = { cold: '<path d="M12 3v18M4 7.5l16 9M20 7.5l-16 9"/>', warm: '<circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M19 5l-2 2M7 17l-2 2"/>',
  water: '<path d="M12 3c4 5 6 7.500 6 11a6 6 0 0 1-12 0c0-3.500 2-6 6-11z"/>', pause: '<path d="M8 5v14M16 5v14"/>', resume: '<path d="M7 4l12 8-12 8z"/>' };
/** The family setting: the line, the house, and a button for each thing this house can be asked. Every press ends by itself. */
class FamilyView {
  constructor(host) { this.host = host; this.open = null; this.errors = ""; }
  get plan() { return this.host.plan; }
  _st(domain, suffix) { const st = planTwin(this.plan, domain, suffix); return st && st.state !== "unavailable" ? st : null; }
  /** The rooms a press can be for: the topology's own groups, each with its button; none where the house is one. */
  rooms() {
    return ((setupTopology(this.plan) || {}).groups || []).map((g) => ({ place: g.place, name: g.name || g.place, st: this._st("button", "_too_cold_zone_" + g.place) })).filter((r) => r.st);
  }
  has() {
    const pause = this._st("switch", "_pause"), paused = !!pause && pause.state === "on", off = optimizerMode(this.plan) === "off";
    const feel = !!(this._st("button", "_too_cold") || this.rooms().length);
    const water = this._st("water_heater", "_hot_water");
    return { pause, paused, off, feel: feel && !off && !paused, water: !off && !paused ? water : null };
  }
  signature() {
    const ids = ["_too_cold", "_too_warm"].map((s) => this._st("button", s)).concat(this.rooms().map((r) => r.st), this._st("switch", "_pause"), this._st("water_heater", "_hot_water"));
    return JSON.stringify([this.open, this.errors, ids.map((s) => s && [s.state, attrsOf(s)])]);
  }
  _button(key, text, icon = key) {
    return \`<button type="button" class="fam-btn\${this.open === key ? " on" : ""}" data-fam="\${key}" aria-expanded="\${this.open === key}"><svg viewBox="0 0 24 24" aria-hidden="true">\${FAM_ICON[icon]}</svg><span>\${esc(text)}</span></button>\`;
  }
  _answers(h) {
    const out = [], say = (text, undo, label) => out.push(\`<div class="fam-ans"><span>\${esc(text)}</span><button type="button" class="fam-undo" data-undo="\${undo}">\${esc(label || F("undo"))}</button></div>\`);
    const at = (iso) => fmtExpiry(new Date(iso));
    if (h.paused) say(F("paused", { a: at(attrsOf(h.pause).finishes_at) }), "pause", F("resume"));
    for (const r of [{ st: this._st("button", "_too_cold"), name: "", place: "" }, ...this.rooms()]) {
      const a = attrsOf(r.st); if (!Number.isFinite(Number(a.asked_temperature))) continue;
      say((r.name ? r.name + ": " : "") + F("until", { a: fmtTemp(Number(a.asked_temperature)), b: a.asked_until ? at(a.asked_until) : "" }) + (a.asked_reached_at ? " " + F("there", { a: at(a.asked_reached_at) }) : ""), "room:" + r.place);
    }
    const by = h.water && attrsOf(h.water).hot_water_by; if (by) say(F("waterby", { a: at(by) }), "water");
    return out.join("");
  }
  html(title) {
    const h = this.has(), rooms = this.rooms();
    const buttons = [h.feel && this._button("cold", F("cold")), h.feel && this._button("warm", F("warm")), h.water && this._button("water", F("water")), h.pause && !h.paused && !h.off && this._button("pause", F("pause"))].filter(Boolean);
    let ask = "";
    if ((this.open === "cold" || this.open === "warm") && rooms.length) ask = \`<div class="fam-ask" role="group" aria-label="\${esc(F("where"))}">\${[{ place: "", name: F("house") }, ...rooms].map((r) => \`<button type="button" class="fam-pick" data-room="\${esc(r.place)}">\${esc(r.name)}</button>\`).join("")}</div>\`;
    if (this.open === "water") ask = \`<div class="fam-ask"><label>\${esc(F("by"))} <input type="time" class="fam-time" value="19:00"></label><button type="button" class="fam-pick" data-water="1">\${esc(F("ok"))}</button></div>\`;
    const floor = _coarsePointer() ? TARGET_MIN_PX_COARSE : TARGET_MIN_PX;
    return \`<style>\${themeFallbacks(\`
      .family { padding: 12px 16px; }
      .family .aw-fig { white-space: normal; }
      .fam-title { font-size: var(--hpo-text-lg, 18px); font-weight: 600; padding: 0 4px 8px; overflow-wrap: anywhere; }
      .fam-house { border: 1px dashed var(--hpo-text-2, #727272); border-radius: 12px; display: flex; align-items: center; justify-content: center; color: var(--hpo-text-2, #727272); font-size: var(--hpo-text-sm, 13px); }
      .fam-buttons { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
      .fam-btn { flex: 1 1 calc(50% - 4px); min-width: min-content; box-sizing: border-box; min-height: 64px; display: flex; flex-direction: column; justify-content: center; align-items: center; gap: 4px; padding: 8px 6px; border: 1px solid var(--hpo-accent, #026aa8); border-radius: 12px; background: var(--hpo-plot, #ffffff); color: var(--hpo-text, #212121); font: inherit; font-size: 16px; font-weight: 600; text-align: center; cursor: pointer; }
      .fam-btn.on { background: var(--hpo-accent, #026aa8); color: var(--hpo-plot, #ffffff); }
      .fam-btn svg { width: 24px; height: 24px; flex: 0 0 24px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
      .fam-ask { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-top: 8px; font-size: 16px; }
      .fam-pick, .fam-undo, .fam-more, .fam-time { min-height: \${Math.max(44, floor)}px; min-width: 44px; max-width: 100%; box-sizing: border-box; padding: 4px 14px; border: 1px solid var(--hpo-accent, #026aa8); border-radius: 22px; background: var(--hpo-plot, #ffffff); color: var(--hpo-accent, #026aa8); font: inherit; font-size: 15px; cursor: pointer; }
      .fam-ans { display: flex; flex-wrap: wrap; gap: 4px 8px; align-items: center; justify-content: space-between; margin-top: 8px; font-size: 15px; color: var(--hpo-text, #212121); }
      .fam-ans span { flex: 1 1 60%; min-width: 0; overflow-wrap: anywhere; }
      .fam-err { color: var(--hpo-crit, #b3261e); font-size: 15px; margin-top: 8px; }
      .fam-more { display: block; margin: 12px auto 0; border-color: transparent; }
    \`, isDarkMode(this.host.hass))}</style><div class="fam-title">\${esc(title)}</div>\${allWellHtml(this.plan).replace(' role="button" tabindex="0"', "")}<div class="fam-house" style="height:\${Number(this.host.config.house_px) || 180}px">House picture (R13-CARD-HOUSE)</div>\`
      + (buttons.length ? \`<div class="fam-buttons">\${buttons.join("")}</div>\` : "") + ask + this._answers(h) + (this.errors ? \`<div class="fam-err" role="alert">\${esc(this.errors)}</div>\` : "")
      + (this.host.config.family_more === false ? "" : \`<button type="button" class="fam-more">\${esc(F("more"))}</button>\`);
  }
  async _send(call) { this.errors = ""; try { await call(); } catch (err) { this.errors = serviceFailureText(this.host.hass, err); } this.open = null; this.host.renderForced(); }
  bind(root) {
    const hass = this.host.hass, press = (place, way) => hass.callService("button", "press", { entity_id: this._st("button", "_too_" + way + (place ? "_zone_" + place : "")).entity_id });
    onButton(root, "[data-fam]", (b) => { const key = b.getAttribute("data-fam");
      if (key === "pause") return this._send(() => hass.callService("switch", "turn_on", { entity_id: this._st("switch", "_pause").entity_id }));
      if (key !== "water" && !this.rooms().length) return this._send(() => press("", key));
      this.open = this.open === key ? null : key; this.host.renderForced(); });
    onButton(root, "[data-room]", (b) => this._send(() => press(b.getAttribute("data-room"), this.open)));
    onButton(root, ".fam-more", () => this.host._onExpandClick({ stopPropagation() {}, preventDefault() {} }));
  }
}

/** The header's status pill: \`{ key, tone, text, title }\`, or null.`);
swap("    this.boostStrip = new BoostStrip(this);\n", "    this.boostStrip = new BoostStrip(this);\n    this.familyView = new FamilyView(this);\n");
swap("      this.boostStrip.signature(),\n", "      this.boostStrip.signature(),\n      this.familyView.signature(),\n");
const from = src.indexOf('        <div class="header">\n          <div class="head-main">\n            ${DUSK_MARK}'), to = src.indexOf("        ${body}\n      </ha-card>", from);
if (from < 0 || to < 0) throw new Error("the card's own template moved");
const inner = src.slice(from, to + "        ${body}\n".length);
src = src.slice(0, from) + "        ${family !== null ? family : `" + inner + "`}\n" + src.slice(to + "        ${body}\n".length);
swap('<ha-card class="${expandable ? "clickable" : ""}">', '<ha-card class="${family !== null ? "family" : expandable ? "clickable" : ""}">');
swap("    // The rebuild below replaces the <dialog> element wholesale (see\n", '    const family = this._config.view === "family" ? this.familyView.html(this._title()) : null;\n    // The rebuild below replaces the <dialog> element wholesale (see\n');
swap('    if (card && expandable) card.addEventListener("click", this._onCardClick);\n', '    if (card && expandable && family === null) card.addEventListener("click", this._onCardClick);\n    if (card && family !== null) this.familyView.bind(card);\n');
swap("      body = this._chartBlock(built, false);\n", '      body = this._config.view === "family" ? "" : this._chartBlock(built, false);\n');
writeFileSync(process.argv[3], src); console.log("written", src.length);
