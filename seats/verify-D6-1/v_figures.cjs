// D6-s2-02, D6-s2-10: what a reader sees, drawn through an <img> element in a page (as GitHub and the docs site embed it), from a screenshot.
// Metric 1: percent of pixels of the figure's own box with luminance < 40, per tracked SVG under docs/img.
// Metric 2: at each x where both are painted in chart-anatomy.svg, which of the solar and price paths document.elementsFromPoint returns first (top).
// Run from the tree root: node $HOME/verify-D6-1/v_figures.cjs [--fix]   (--fix: the two-tank figure's style block, in memory)
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const walk = d => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name)) : e.name.endsWith('.svg') ? [path.join(d, e.name)] : []);
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1000, height: 900 } });
  const two = fs.readFileSync('docs/img/model/hydronic-two-tank.svg', 'utf8').match(/<style>[\s\S]*?<\/style>/)[0];
  const rows = [];
  for (const f of walk('docs/img')) {
    let s = fs.readFileSync(f, 'utf8'); if (process.argv.includes('--fix') && f.includes('single-buffer')) s = s.replace(/<style>[\s\S]*?<\/style>/, () => two);
    await p.setContent(`<body style="margin:0;background:#fff"><img id=i style="width:800px" src="data:image/svg+xml;base64,${Buffer.from(s).toString('base64')}">`);
    await p.waitForFunction(() => document.getElementById('i').complete);
    const png = (await p.locator('#i').screenshot()).toString('base64');
    const v = await p.evaluate(async d => { const i = new Image(); i.src = 'data:image/png;base64,' + d; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height;
      const g = c.getContext('2d'); g.drawImage(i, 0, 0); const q = g.getImageData(0, 0, i.width, i.height).data; let n = 0; for (let k = 0; k < q.length; k += 4) if (.299 * q[k] + .587 * q[k + 1] + .114 * q[k + 2] < 40) n++; return 400 * n / q.length; }, png);
    rows.push([v, f]);
  }
  rows.sort((a, b) => b[0] - a[0]); for (const [v, f] of rows) console.log(`RESULT dark_${path.basename(f)}=${v.toFixed(1)} percent`);
  const svg = fs.readFileSync('docs/img/card/chart-anatomy.svg', 'utf8');
  await p.setContent(`<body style="margin:0">${svg.slice(svg.indexOf('<svg'))}`);
  console.log(JSON.stringify(await p.evaluate(() => { const S = k => [...document.querySelectorAll(`path[data-key="${k}"]`)]; const info = e => { const c = getComputedStyle(e); return [c.fill, c.fillOpacity, c.stroke, c.opacity]; };
    for (const e of document.querySelectorAll('path')) e.style.pointerEvents = 'visiblePainted';
    const box = S('solar')[0].getBoundingClientRect(); let top = { solar: 0, price: 0 };
    for (let x = box.left; x < box.right; x += 2) for (let y = box.top; y < box.bottom; y += 2) { const k = document.elementsFromPoint(x, y).map(e => e.dataset && e.dataset.key).filter(k => k === 'solar' || k === 'price'); if (k.includes('solar') && k.includes('price')) top[k[0]]++; }
    return { solar: S('solar').map(info), price: S('price').map(info), solar_follows_price: !!(S('price').at(-1).compareDocumentPosition(S('solar')[0]) & 4), points_where_both_painted_top: top }; })));
  await b.close();
})();
