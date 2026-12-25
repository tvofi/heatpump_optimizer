// Census of the card: every function, class, top constant and condition HEAD has and BASE has not.
// usage: NODE_PATH=<dir with typescript> node census_card.js <base card.js> <head card.js> <merge-base card.js> > census_card.tsv
const ts = require("typescript"), fs = require("fs");
function scan(p) {
  const src = ts.createSourceFile("c.js", fs.readFileSync(p, "utf8"), ts.ScriptTarget.Latest, true), rows = [];
  const line = (n) => src.getLineAndCharacterOfPosition(n.getStart()).line + 1, text = (n) => n.getText().replace(/\s+/g, " ");
  const K = ts.SyntaxKind;
  (function walk(n, q, inTest) {
    let q2 = q;
    if (ts.isClassDeclaration(n) || ts.isFunctionDeclaration(n) || ts.isMethodDeclaration(n) || ts.isGetAccessor(n) || ts.isSetAccessor(n) ||
        ((ts.isArrowFunction(n) || ts.isFunctionExpression(n)) && ts.isVariableDeclaration(n.parent))) {
      const name = n.name ? n.name.getText() : n.parent.name.getText();
      q2 = q.concat(name); rows.push([ts.isClassDeclaration(n) ? "class" : "def", q2.join("."), "", line(n), n.getText().split("\n").length]);
    } else if (!q.length && ts.isVariableDeclaration(n) && n.initializer) rows.push(["const", n.name.getText(), text(n.initializer).slice(0, 80), line(n), 1]);
    const c = ts.isIfStatement(n) || ts.isWhileStatement(n) ? n.expression : ts.isConditionalExpression(n) ? n.condition : null;
    if (c) rows.push(["cond:" + K[n.kind], q2.join(".") || "<module>", text(c), line(c), 1]);
    if (ts.isBinaryExpression(n) && [K.AmpersandAmpersandToken, K.BarBarToken, K.QuestionQuestionToken].includes(n.operatorToken.kind) && !inTest) {
      rows.push(["cond:bool", q2.join(".") || "<module>", text(n), line(n), 1]); inTest = true; }
    ts.forEachChild(n, (k) => walk(k, q2, k === c || (inTest && !ts.isArrowFunction(k))));
  })(src, [], false);
  return rows;
}
const b = scan(process.argv[2]), h = scan(process.argv[3]), m0 = new Set(scan(process.argv[4]).map((r) => r[0] + r[1] + r[2]));
const left = new Map(), texts = new Set(b.filter((r) => r[0].startsWith("cond")).map((r) => r[2])), names = new Set(b.map((r) => r[0] + r[1]));
const inc = (m, k, d) => m.set(k, (m.get(k) || 0) + d);
b.forEach((r) => inc(left, r[1] + "\0" + r[2], 1));
const out = [];
for (const r of h) {
  const k = r[1] + "\0" + r[2];
  if (r[0].startsWith("cond")) { if (left.get(k) > 0) { inc(left, k, -1); continue; } out.push([...r, texts.has(r[2]) ? "moved" : "new"]); }
  else if (!names.has(r[0] + r[1])) out.push([...r, "new"]);
  else if (r[0] === "const" && !left.get(k)) out.push([...r, "value"]);
}
const total = out.length, own = out.filter((r) => !m0.has(r[0] + r[1] + r[2])); out.length = 0; out.push(...own);
console.error("INHERITED from the merge base, left out:", total - own.length);
console.log("kind\twhere\ttext\tline\tlines\tstate");
out.forEach((r) => console.log([r[0], r[1], r[2].slice(0, 200), r[3], r[4], r[5]].join("\t")));
const n = {}; out.forEach((r) => { const k = r[0].split(":")[0] + "/" + r[5]; n[k] = (n[k] || 0) + 1; });
console.error("CENSUS", out.length, JSON.stringify(n), "defs base/head", b.filter((r) => r[0] === "def").length, h.filter((r) => r[0] === "def").length, "conds", b.filter((r) => r[0].startsWith("cond")).length, h.filter((r) => r[0].startsWith("cond")).length);
