// The card as this design draws it, made from the card of the branch below: a prototype for the pictures, not the change.
// usage: node card_patch.mjs <card.js> <out.js>
import { readFileSync, writeFileSync } from "node:fs";
let src = readFileSync(process.argv[2], "utf8");
const swap = (a, b) => {
  if (src.split(a).length !== 2) throw new Error(`${src.split(a).length - 1} places for: ${a.slice(0, 70)}`);
  src = src.replace(a, () => b);
};
// The line: the sensor's own sentence, what stands behind it in words that already have a home, and the plan's figures.
swap("/** The compact stats row under the header, or nothing at all.", `const HOUSE_TONE = { too_cold: "crit", act_now: "crit", no_plan: "warn", cannot_see: "warn", look: "warn",
  off: "idle", starting: "idle", room_not_measured: "idle", unwatched: "idle" };
const HOUSE_MARK = {
  ok: '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l2.7 2.7L16 9.6"/>',
  idle: '<circle cx="12" cy="12" r="9"/><path d="M8 12h8"/>',
  warn: '<path d="M12 4l9 16H3z"/><path d="M12 10v4.5M12 17.2v.3"/>',
  crit: '<path d="M8.3 3h7.4L21 8.3v7.4L15.7 21H8.3L3 15.7V8.3z"/><path d="M12 7.5v5.5M12 16v.3"/>',
};

/** How the house is, in one line (ADR-R13-011). The sentence is the sensor's state in the reader's language, the cause
 * the notice's own title or the input's own name: the card adds no sentence of its own. No sensor, no line. */
function allWellHtml(plan) {
  const st = plan.statEntity("_all_well");
  if (hasNoState(st)) return "";
  const hass = plan.host.hass;
  const a = attrsOf(st);
  const say = (b) => b.notice
    ? hass.localize(\`component.heatpump_optimizer.issues.\${b.notice}.title\`, b.placeholders || {})
    : b.entity_id ? attrsOf(hass.states[b.entity_id]).friendly_name || b.entity_id
    : healthInputLabel(b.input, plan.attrRaw("setup_topology", null)) || b.input;
  const because = Array.isArray(a.because) ? a.because : [];
  const learning = st.state === "learning" && learnerPhase(((healthModelAttrs(plan) || {}).learner_progress || {}).house);
  const why = because.length ? say(because[0]) + (because.length > 1 ? \` (+\${because.length - 1})\` : "")
    : learning ? learning.text : "";
  const word = (attr) => hass.formatEntityAttributeName(st, attr);
  const at = (iso) => fmtExpiry(new Date(iso), "time.today");
  const figures = [
    !Array.isArray(a.next_day) ? "" : \`\${word("next_day")} \${fmtNum(a.next_day[0], 1)}\\u2013\${fmtTemp(a.next_day[1])}\`,
    ...["hot_water_ready", "heating_next"].map((name) => !a[name] ? "" : Number.isNaN(Date.parse(a[name]))
      ? hass.formatEntityAttributeValue(st, name) : \`\${word(name)} \${at(a[name])}\`),     // a time beside its label, or the word itself
  ].filter(Boolean);
  const tone = HOUSE_TONE[st.state] || "ok";
  const go = because.length || learning ? \` role="button" tabindex="0"\` : "";
  return \`<div class="all-well tone-\${tone}" data-house="\${st.state}"\${go}>\` +
    \`<svg viewBox="0 0 24 24" aria-hidden="true">\${HOUSE_MARK[tone]}</svg><span class="aw-text">\` +
    \`<span class="aw-line">\${esc(hass.formatEntityState(st))}</span>\` +
    (why ? \`<span class="aw-why">\${esc(why)}</span>\` : "") +
    (figures.length ? \`<span class="aw-why">\${figures.map((f) => \`<span class="aw-fig">\${esc(f)}</span>\`).join(" ")}</span>\` : "") +
    \`</span></div>\`;
}

/** The compact stats row under the header, or nothing at all.`);
swap("      .headline {\n", `      .all-well {
        display: flex; align-items: flex-start; gap: var(--hpo-space-2, 8px);
        padding: 0 var(--hpo-space-1, 4px) var(--hpo-space-3, 12px); line-height: 1.35;
      }
      .all-well[role="button"] { cursor: pointer; min-height: \${targetFloorPx}px; box-sizing: border-box; }
      .all-well svg { width: 22px; height: 22px; flex: 0 0 22px; fill: none; stroke: currentColor; stroke-width: 2;
        stroke-linecap: round; stroke-linejoin: round; }
      .all-well.tone-ok svg { color: var(--hpo-ok, #1c7350); }
      .all-well.tone-idle svg { color: var(--secondary-text-color, #727272); }
      .all-well.tone-warn svg { color: var(--hpo-warn, #8a5a00); fill: var(--hpo-warn-bg, #fbf1de); }
      .all-well.tone-crit svg { color: var(--hpo-crit, #b3261e); fill: var(--hpo-crit-bg, #fbe9e7); }
      .aw-text { min-width: 0; }
      .aw-line { display: block; font-size: var(--hpo-text-md, 15px); font-weight: 600; }
      .aw-why { display: block; font-size: var(--hpo-text-sm, 13px); color: var(--secondary-text-color, #727272); }
      .aw-fig { white-space: nowrap; margin-right: var(--hpo-space-3, 12px); display: inline-block; }
      .hl-stat.hl-savings { grid-column: 1 / -1; }
      .headline {
`);
// The score leaves the front. Its sensor, its history and its breakdown stay: the Health page shows both, always open.
const scoreItem = src.slice(src.indexOf('  const score = plan.statNumber("_plan_optimization_score");'), src.indexOf("  // The narrative arrives already rendered in Home Assistant's language"));
if (scoreItem.length < 400 || scoreItem.length > 2000) throw new Error("the score item moved");
src = src.replace(scoreItem, "");
swap("function healthPageHtml(host) {", `function healthScoreHtml(plan) {
  const score = plan.statNumber("_plan_optimization_score");
  if (score === null) return "";
  return \`<div class="health-score"><h3 class="health-h">\${esc(L("headline.score"))}: \${esc(gradeText(score))}</h3>\` +
    \`\${scoreBreakdownHtml(plan)}</div>\`;
}

function healthPageHtml(host) {`);
swap("    ${healthModelHtml(plan)}\n", "    ${healthModelHtml(plan)}\n    ${healthScoreHtml(plan)}\n");
// The line stands first on the card, and in the dialog where the health pill was.
swap("        ${stats}${boost}\n", "        ${allWellHtml(this.plan)}${stats}${boost}\n");
swap("        pill: healthPillHtml(this.plan),\n", "        line: allWellHtml(this.plan),\n");
swap("html({ title, legend, body, pill }) {", "html({ title, legend, body, line }) {");
swap('<span class="title">${esc(title)}</span>${pill || ""}', '<span class="title">${esc(title)}</span>');
swap('        ${legend}\n        <div class="dlg-body">', '        ${line}${legend}\n        <div class="dlg-body">');
// The pill keeps what the pump does; the three words about the plan itself are the line's.
swap("function statusPillHtml(pill) {\n  if (!pill) return \"\";", "function statusPillHtml(pill) {\n  if (!pill || [\"planning\", \"fallback\", \"stale\"].includes(pill.key)) return \"\";");
writeFileSync(process.argv[3], src);
console.log("written", src.length);
