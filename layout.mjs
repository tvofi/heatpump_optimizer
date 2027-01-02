// Trial: which zones keep their name, at which width, count, language and text size. Arithmetic only, no browser.
// The card's own two measures are read from the card file; `roboto` is the advance widths of Roboto Regular (units of 2048).
import { readFileSync, writeFileSync } from "node:fs";
const src = readFileSync(process.argv[2], "utf8");
const a = src.indexOf("const GLYPH_W = (() => {"), b = src.lastIndexOf("/**", src.indexOf("function ellipsize("));
writeFileSync(new URL("./measure.mjs", import.meta.url), src.slice(a, b) + "\nexport { setupTextW };\n");
const { setupTextW } = await import("./measure.mjs");
const EM = Number(/const CHAR_WIDTH_EM = ([\d.]+)/.exec(src)[1]);
const R = {}; const put = (s, ws) => [...s].forEach((c, i) => { R[c] = ws[i]; });
put("ABCDEFGHIJKLMNOPQRSTUVWXYZ", [1336,1275,1333,1343,1164,1132,1395,1460,557,1130,1284,1102,1788,1460,1408,1292,1408,1261,1215,1222,1328,1303,1817,1284,1230,1226]);
put("abcdefghijklmnopqrstuvwxyz", [1114,1149,1072,1155,1085,711,1149,1128,497,489,1038,497,1795,1130,1168,1149,1164,693,1057,669,1129,992,1538,1015,969,1015]);
put(" .,-'&…°/()", [507,539,402,565,357,1273,1370,765,844,700,712]); [..."0123456789"].forEach((c) => { R[c] = 1150; });
put("åäáàöóéèüøæßÅÄÖØÆ", [1114,1114,1114,1114,1168,1168,1085,1085,1129,1160,1729,1218,1336,1336,1408,1408,1914]);
const roboto = (s, px) => [...String(s)].reduce((w, c) => w + (R[c] ?? 1150), 0) / 2048 * px;
const MEASURE = { roboto, glyphs: (s, px) => setupTextW(s, px, false), flat: (s, px) => String(s).length * px * EM };

const cut = (s, w, px, m) => { if (m(s, px) <= w) return s; let t = s; while (t.length > 1 && m(t + "…", px) > w) t = t.slice(0, -1); return t.trimEnd() + "…"; };
const lines = (s, w, px, m) => { if (m(s, px) <= w) return [s]; const p = s.split(" "); let l = ""; while (p.length && m((l ? l + " " : "") + p[0], px) <= w) l += (l ? " " : "") + p.shift(); return l ? [l, cut(p.join(" "), w, px, m)] : [cut(s, w, px, m)]; };
// the approved rule: boxes at least 98 wide while all rows fit in the cap, else numbered tiles of 46
function house(names, W, cap, m, tanks) {
  const PAD = 12, GAP = 8, ROW = 12, SIDE = 58, MINW = 98, n = names.length, right = W - 1, inner = right + 1 - 2 * PAD;
  const rowsOf = (cols) => { const r = Math.ceil(n / cols), base = Math.floor(n / r), extra = n - base * r, o = []; let k = 0; for (let q = 0; q < r; q++) { const c = base + (q >= r - extra ? 1 : 0); o.push(names.slice(k, k + c)); k += c; } return o; };
  const span = (rows, q) => !tanks && q === rows.length - 1 && rows[q].length === 1 ? right + 1 - SIDE - 2 * PAD : inner;
  const most = Math.max(1, Math.floor((inner + GAP) / (MINW + GAP)));
  for (let cols = Math.min(most, n > 1 ? 2 : 1); cols <= most; cols++) {
    const rows = rowsOf(cols), room = rows.map((r, q) => (span(rows, q) - (r.length - 1) * GAP) / r.length - 16);
    const hs = rows.map((r, q) => (r.some((s) => m(s, 13) > room[q]) ? 76 : 61)), H = hs.reduce((x, h) => x + h + ROW, 0);
    if (H <= cap) return { boxes: true, cols, rows: rows.length, H, cells: rows.flatMap((r, q) => r.map((s) => ({ s, room: room[q], out: (hs[q] > 70 ? lines(s, room[q], 13, m) : [cut(s, room[q], 13, m)]) }))) };
  }
  const cols = Math.max(1, Math.floor((inner + 6) / 52)), rows = Math.ceil(n / cols);
  return { boxes: false, cols, rows, H: rows * 56, cells: [] };
}
const N = {
  en: "Kitchen and living room,Main bedroom,Children's bedroom,Guest bedroom,Upstairs bathroom,Downstairs bathroom,Hall and stairs,Utility room,Study,Office,Workshop,Garage,Basement,Attic,Conservatory,Dining room,Library,Laundry room,Sauna,Storage room,Playroom,TV room,Music room,Gym,Wine cellar,Annex,Guest flat,Entrance,Landing,Dressing room,Boiler room,Summer room",
  sv: "Kök och vardagsrum,Stora sovrummet,Barnens sovrum,Gästrum,Badrum övervåning,Badrum bottenvåning,Hall och trappa,Groventré,Arbetsrum,Kontor,Verkstad,Garage,Källare,Vind,Uterum,Matsal,Bibliotek,Tvättstuga,Bastu,Förråd,Lekrum,TV-rum,Musikrum,Gym,Vinkällare,Gäststuga,Lägenhet,Entré,Allrum,Klädkammare,Pannrum,Vinterträdgård",
  nb: "Kjøkken og stue,Hovedsoverom,Barnas soverom,Gjesterom,Bad andre etasje,Bad første etasje,Gang og trapp,Vaskerom,Arbeidsrom,Kontor,Verksted,Garasje,Kjeller,Loft,Vinterhage,Spisestue,Bibliotek,Grovkjøkken,Badstue,Bod,Lekerom,TV-stue,Musikkrom,Treningsrom,Vinkjeller,Gjestehus,Hybelleilighet,Inngang,Kjellerstue,Garderobe,Fyrrom,Hagestue",
  da: "Køkken og alrum,Soveværelse,Børneværelse,Gæsteværelse,Badeværelse førstesal,Badeværelse stueetage,Gang og trappe,Bryggers,Arbejdsværelse,Kontor,Værksted,Garage,Kælder,Loft,Udestue,Spisestue,Bibliotek,Vaskerum,Sauna,Pulterrum,Legeværelse,TV-stue,Musikrum,Motionsrum,Vinkælder,Gæstehus,Lejlighed,Entré,Repos,Omklædningsrum,Fyrrum,Orangeri",
  de: "Küche und Wohnzimmer,Elternschlafzimmer,Kinderzimmer links,Kinderzimmer rechts,Badezimmer Obergeschoss,Badezimmer Erdgeschoss,Flur und Treppenhaus,Hauswirtschaftsraum,Arbeitszimmer,Büro,Werkstatt,Garage,Kellergeschoss,Dachgeschoss,Wintergarten,Esszimmer,Bibliothek,Waschküche,Sauna,Abstellraum,Spielzimmer,Fernsehzimmer,Musikzimmer,Fitnessraum,Weinkeller,Gästehaus,Einliegerwohnung,Eingangsbereich,Galerie,Ankleidezimmer,Heizungsraum,Gartenzimmer",
  fi: "Keittiö ja olohuone,Päämakuuhuone,Lastenhuone,Vierashuone,Kylpyhuone yläkerta,Kylpyhuone alakerta,Eteinen ja portaat,Kodinhoitohuone,Työhuone,Toimisto,Verstas,Autotalli,Kellarikerros,Ullakko,Viherhuone,Ruokailuhuone,Kirjasto,Pesuhuone,Sauna,Varasto,Leikkihuone,Televisiohuone,Musiikkihuone,Kuntosali,Viinikellari,Vierastalo,Sivuasunto,Sisäänkäynti,Aulatila,Pukeutumishuone,Pannuhuone,Kesähuone",
};
for (const k of Object.keys(N)) N[k] = N[k].split(",");
const LONG = Array.from({ length: 32 }, (_, i) => `Kinderzimmer im Obergeschoss ${["links", "rechts", "hinten", "vorne"][i % 4]}${i > 3 ? " " + (1 + (i >> 2)) : ""}`.slice(0, 40));
const WIDTHS = [[145, 264, "390 px at 200 %"], [227, 264, "390 at 150 %"], [250, 264, "390 at 130 %"], [270, 264, "320"], [310, 264, "360"], [340, 264, "390"], [470, 264, "520"], [520, 264, "700 to 1920"], [358, 340, "enlarged 390"], [520, 340, "enlarged wide"]];
const same = (c) => { const seen = {}; c.forEach((x) => { const t = x.out.join("|"); (seen[t] = seen[t] || new Set()).add(x.s); }); return Object.values(seen).filter((s) => s.size > 1).reduce((t, s) => t + s.size, 0); };
console.log("A. most zones that keep a box with a name (no tank / with a tank), by measure; and names cut at that count");
for (const [W, cap, what] of WIDTHS) {
  const row = Object.keys(N).map((l) => { const at = (m, t) => { let best = 0; for (let n = 1; n <= 32; n++) if (house(N[l].slice(0, n), W, cap, MEASURE[m], t).boxes) best = n; return best; }; const n = at("roboto", 1), h = house(N[l].slice(0, n || 1), W, cap, roboto, 1); return `${l} ${at("roboto", 0)}/${n} glyphs ${at("glyphs", 1)} flat ${at("flat", 1)} cut ${h.cells.filter((c) => c.out.join(" ") !== c.s).length}`; });
  console.log(`${String(W).padStart(4)} (${what}): ${row.join(" | ")}`);
}
console.log("\nB. 3 and 8 zones, a tank: names cut, and names drawn past their box when a measure other than the font's own decides (Roboto, px over)");
for (const k of [1, 2, 3, 5, 8, 9]) for (const [W, cap, what] of WIDTHS.filter((w) => [250, 270, 310, 340, 520].includes(w[0]) && w[1] === 264)) {
  const out = Object.keys(N).map((l) => { const res = Object.entries(MEASURE).map(([m, f]) => { const h = house(N[l].slice(0, k), W, cap, f, 1); if (!h.boxes) return `${m[0]}:tiles`; const over = Math.max(0, ...h.cells.flatMap((c) => c.out.map((t) => roboto(t, 13) - c.room))); return `${m[0]}:${h.cells.filter((c) => c.out.join(" ") !== c.s).length}${over > 0.5 ? "+" + over.toFixed(0) + "px" : ""}`; }); return `${l} ${res.join(" ")}`; });
  console.log(`${k} at ${W}: ${out.join(" | ")}`);
}
console.log("\nC. names of 40 characters that differ at the end: boxes that read the same");
for (const k of [2, 3, 5, 8]) console.log(`${k}: ` + WIDTHS.map(([W, cap]) => { const h = house(LONG.slice(0, k), W, cap, roboto, 1); return `${W}${cap > 300 ? "e" : ""} ${h.boxes ? same(h.cells) + " of " + k : "tiles"}`; }).join(", "));
const ex = house(LONG.slice(0, 3), 340, 264, roboto, 1).cells.map((c) => c.out.join(" / ")); console.log("   shown at 340:", ex.join("  ;  "));
console.log("\nD. text larger by itself (layout in px does not follow): room between the three rows of a box, px; names past the box");
for (const s of [1, 1.15, 1.3, 1.5, 2]) for (const [H, l2] of [[61, false], [76, true]]) { const name = 17 + (l2 ? 15 : 0) + 0.21 * 13 * s, num = H - 23, top = num - 0.711 * 18 * s, sc = H - 6 - 0.711 * 12 * s; const h = house(N.de.slice(0, 8), 340, 264, roboto, 1); const over = Math.max(...h.cells.flatMap((c) => c.out.map((t) => roboto(t, 13) * s - c.room - 8))); console.log(`x${s} box ${H}: name to number ${(top - name).toFixed(1)}, number to scale ${(sc - num).toFixed(1)}; longest German line past the box's edge ${over.toFixed(0)}; tile 46: "21,5" ${(roboto("21,5", 14) * s).toFixed(0)} of 34, number row to tile number ${(29 - 0.711 * 14 * s - 13).toFixed(1)}`); }
console.log("\nE. tiles at 32 zones: " + WIDTHS.map(([W, cap]) => { const h = house(N.en, W, cap, roboto, 1); return `${W}${cap > 300 ? "e" : ""}: ${h.cols}x${h.rows}, ${h.H} high`; }).join("; "));
const S = { en: ["{a} of {n} within limits", "{n} too cold", "{n} too warm", "{n} without a reading", "{n} without heating"], sv: ["{a} av {n} inom gränserna", "{n} för kall", "{n} för varm", "{n} utan avläsning", "{n} utan värme"], nb: ["{a} av {n} innenfor", "{n} for kald", "{n} for varm", "{n} uten måling", "{n} uten varme"], da: ["{a} af {n} inden for", "{n} for kold", "{n} for varm", "{n} uden måling", "{n} uden varme"], de: ["{a} von {n} in den Grenzen", "{n} zu kalt", "{n} zu warm", "{n} ohne Messwert", "{n} ohne Heizung"], fi: ["{a}/{n} rajoissa", "{n} liian kylmä", "{n} liian lämmin", "{n} ilman lukemaa", "{n} ilman lämmitystä"] };
const V = [[20, 32], 3, 2, 4, 3];
console.log("\nF. the fold line with every count (12 px), and how many of its five parts fit beside 'House' and the play button (110 px)");
for (const [l, p] of Object.entries(S)) { const parts = p.map((t, i) => t.replace("{a}", V[i][0]).replace("{n}", V[i][1] ?? V[i])); const w = parts.map((t) => roboto(t, 12)); console.log(`${l}: ${Math.round(roboto(parts.join(", "), 12))} px; fit at ` + [270, 310, 340, 520].map((W) => { let c = 0, x = 0; for (const q of w) { x += q + (c ? roboto(", ", 12) : 0); if (x > W - 110) break; c++; } return `${W}: ${c}`; }).join(", ")); }
console.log("\nG. names of 40 characters again, a shared beginning cut from the front: boxes that read the same");
const front = (all) => all.map((s) => { let k = 0; for (const o of all) if (o !== s) { let i = 0; while (i < s.length && i < o.length && s[i] === o[i]) i++; k = Math.max(k, i); } const at = s.lastIndexOf(" ", Math.min(k, s.length - 6)) + 1; return k >= 12 && at > 0 ? "…" + s.slice(at) : s; });
for (const k of [2, 3, 5, 8]) { const f = front(LONG.slice(0, k)); console.log(`${k}: ` + WIDTHS.map(([W, cap]) => { const h = house(f, W, cap, roboto, 1); return `${W}${cap > 300 ? "e" : ""} ${h.boxes ? same(h.cells) + " of " + k : "tiles"}`; }).join(", ") + "  e.g. " + f.slice(0, 5).join(" ; ")); }
