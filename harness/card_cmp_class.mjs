// usage: node cmp.class.mjs before.json after.json [--quiet]
import fs from "fs";
// mode 0: collapse blanks separating attributes; mode 1: also drop blanks before > or />
export function norm(h, tail) {
  let o = "", i = 0;
  const N = h.length;
  while (i < N) {
    if (h.startsWith("<!--", i)) { let e = h.indexOf("-->", i + 4); e = e < 0 ? N : e + 3; o += h.slice(i, e); i = e; continue; }
    if (h[i] !== "<" || !/[A-Za-z\/!]/.test(h[i + 1] || "")) { o += h[i++]; continue; }
    const name = (/^<\/?[^\s\/>]*/.exec(h.slice(i, i + 80)) || ["<"])[0];
    o += name; i += name.length;
    let q = "";
    while (i < N) {
      const c = h[i];
      if (q) { o += c; i++; if (c === q) q = ""; continue; }
      if (c === '"' || c === "'") { q = c; o += c; i++; continue; }
      if (/\s/.test(c)) {
        const run = /^\s+/.exec(h.slice(i))[0]; i += run.length;
        if (h[i] === "=" || o.endsWith("=")) o += run;
        else if (h[i] === ">" || h.startsWith("/>", i)) o += tail ? "" : run;
        else o += " ";
        continue;
      }
      o += c; i++;
      if (c === ">") break;
    }
    const raw = /^<(style|script|textarea|title)$/i.exec(name);
    if (raw) { const m = new RegExp("</" + raw[1], "i").exec(h.slice(i)); const e = m ? i + m.index : N; o += h.slice(i, e); i = e; }
  }
  return o;
}
const toks = (s) => s.match(/<[^>]*>|[^<]+|</g) || [];
function hunks(a, b) {
  let A = toks(a), B = toks(b), p = 0, s = 0;
  while (p < A.length && p < B.length && A[p] === B[p]) p++;
  while (s < A.length - p && s < B.length - p && A[A.length - 1 - s] === B[B.length - 1 - s]) s++;
  A = A.slice(p, A.length - s); B = B.slice(p, B.length - s);
  if (A.length * B.length > 4e7) return [[A.join(""), B.join("")]];
  const L = Array.from({ length: A.length + 1 }, () => new Int32Array(B.length + 1));
  for (let i = A.length - 1; i >= 0; i--) for (let j = B.length - 1; j >= 0; j--)
    L[i][j] = A[i] === B[j] ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
  const out = []; let i = 0, j = 0, x = "", y = "";
  const flush = () => { if (x || y) out.push([x, y]); x = y = ""; };
  while (i < A.length || j < B.length) {
    if (i < A.length && j < B.length && A[i] === B[j]) { flush(); i++; j++; }
    else if (j >= B.length || (i < A.length && L[i + 1][j] >= L[i][j + 1])) x += A[i++];
    else y += B[j++];
  }
  flush(); return out;
}
export function classify(before, after) {
  const res = {}; const c = []; const tally = { between: 0, tail: 0 }; const pairs = new Map();
  for (const name of new Set([...Object.keys(before), ...Object.keys(after)])) {
    let rank = 0; const up = (r) => { rank = Math.max(rank, r); };
    const bad = (where, x, y) => { up(3); c.push({ name, where, x, y }); };
    const walk = (a, b, at) => {
      for (const k of ["tag", "attrs", "classes", "dataset", "style", "text"]) {
        const x = JSON.stringify(a[k]), y = JSON.stringify(b[k]);
        if (x !== y) bad(at + "." + k, x, y);
      }
      if (a.html !== b.html) {
        const x = norm(a.html, true), y = norm(b.html, true);
        if (x === y) {
          up(norm(a.html, false) === norm(b.html, false) ? 1 : 2);
          for (const [u, v] of hunks(a.html, b.html)) {
            const k = JSON.stringify([u, v]); pairs.set(k, (pairs.get(k) || 0) + 1);
            if (norm(u, false) === norm(v, false)) tally.between++; else tally.tail++;
          }
        } else for (const [u, v] of hunks(x, y)) bad(at + ".html", u, v);
      }
      if (a.children.length !== b.children.length) bad(at + ".childCount", String(a.children.length), String(b.children.length));
      a.children.slice(0, b.children.length).forEach((ch, i) => walk(ch, b.children[i], at + "/" + i + ":" + ch.tag));
    };
    const a = before[name], b = after[name];
    if (a === undefined || b === undefined) bad("state", String(a), String(b));
    else if (a !== b) {
      if (a[0] === "{" && b[0] === "{") walk(JSON.parse(a), JSON.parse(b), "root");
      else bad("string", a, b);
    }
    res[name] = ["a", "b", "b-tail", "c"][rank];
  }
  return { res, c, tally, pairs };
}
if (process.argv[1].endsWith("cmp.class.mjs")) {
  const [x, y] = process.argv.slice(2, 4).map((f) => JSON.parse(fs.readFileSync(f, "utf8")));
  const { res, c, tally, pairs } = classify(x, y);
  const n = {}; for (const v of Object.values(res)) n[v] = (n[v] || 0) + 1;
  console.log("states", Object.keys(res).length, JSON.stringify(n), "whitespace hunks", JSON.stringify(tally), "distinct", pairs.size);
  console.log("threw:", [x, y].map((s) => Object.values(s).filter((v) => v.startsWith("THREW")).length).join("/"));
  const seen = new Map();
  for (const d of c) { const k = JSON.stringify([d.where.replace(/\d+:/g, ""), d.x, d.y]); (seen.get(k) || seen.set(k, []).get(k)).push(d.name); }
  console.log("class c differences:", c.length, "distinct", seen.size);
  if (!process.argv.includes("--quiet")) for (const [k, names] of seen) { const [w, u, v] = JSON.parse(k); console.log(`C ${w} [${names.join(",")}]\n  before: ${JSON.stringify(u)}\n  after:  ${JSON.stringify(v)}`); }
}
