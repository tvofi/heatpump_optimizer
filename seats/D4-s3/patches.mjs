// In-memory perturbations of heatpump-optimizer-card.js, by name. Nothing is written to disk.
const sub = (s, a, b) => { if (!s.includes(a)) throw new Error(`patch text absent: ${a.slice(0, 80)}`); return s.replaceAll(a, b); };
export const PATCHES = {
  none: (s) => s,
  // tooltipHtml: a price is printed with the tile's two decimals
  tooltip_price: (s) => sub(s, "(r.prefix || \"\") + fmtTick(r.value)",
    "(r.prefix || \"\") + (String(r.unit).endsWith(\"/kWh\") ? r.value.toFixed(3) : fmtTick(r.value))"),
  // the legend's swatches get their own size back from the card-wide `svg { width: 100% }`
  legend_swatch: (s) => sub(s, ".replay svg { width: 100%", ".replay-leg span svg { width: 26px !important; height: 8px; flex: none; }\n.replay svg { width: 100%"),
  // RECEIPT_CSS: every reason row shares one value column
  receipt_bars: (s) => sub(s, "minmax(0, 1fr) 7em auto", "minmax(0, 1fr) 7em 7em"),
  receipt_case: (s) => sub(s, "L(`receipt.line_${n}`).toLowerCase()", "L(`receipt.line_${n}`)"),
  receipt_nowrap: (s) => sub(s, ".replay svg { width: 100%", ".receipt-table .num { white-space: nowrap; }\n.replay svg { width: 100%"),
  replay_cap: (s) => sub(s, ".replay svg { width: 100%", ".replay svg { max-width: 600px; width: 100%"),
  tile_comma: (s) => sub(s, "value: price.toFixed(2), unit", "value: price.toFixed(2).replace(\".\", (0.5).toLocaleString(ACTIVE_LANG)[1]), unit"),
  clock_24: (s) => sub(s, "return new Date(ms).toLocaleString(ACTIVE_LANG, {", "return new Date(ms).toLocaleString(ACTIVE_LANG, { hour12: false,"),
  away_field: (s) => sub(s, "      .away-strip {", "      .away-strip input[type=\"datetime-local\"] { background: var(--hpo-surface, #ffffff); border-radius: 0.4em; font: inherit; }\n      .away-strip {"),
  pct_style: (s) => sub(s, "`${row.savings_pct.toFixed(0)} %`", "`${row.savings_pct.toFixed(0)}%`"),
};
