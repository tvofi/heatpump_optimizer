// card_shot.cjs <card.js> <topos.json> <plandata.json> <outdir> <lang>: the real card in Chromium; setup drawing and process flow, texts, pipes, text outside the drawing
const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const [card, topos, plan, out, lang] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const T = JSON.parse(fs.readFileSync(topos)), P = JSON.parse(fs.readFileSync(plan)); const rig = await import(process.cwd() + '/tests/card_rig.mjs');
  const states = rig.planStates(P); const b = await chromium.launch(); const full = lang === 'en';
  for (const [dark, w] of full ? [[0, 1100], [1, 390]] : [[0, 390]]) { const p = await b.newPage({ viewport: { width: w, height: 1500 }, deviceScaleFactor: 1 }); const err = []; p.on('pageerror', e => err.push(e.message));
    await p.setContent(`<style>body{margin:0;background:${dark ? '#111' : '#fafafa'};--primary-text-color:${dark ? '#e1e1e1' : '#212121'};--secondary-text-color:${dark ? '#9b9b9b' : '#727272'};--card-background-color:${dark ? '#1c1c1c' : '#fff'};--ha-card-background:${dark ? '#1c1c1c' : '#fff'};--divider-color:${dark ? '#333' : '#e0e0e0'};--primary-color:#03a9f4;font-family:Roboto,sans-serif}</style>`);
    await p.addScriptTag({ content: fs.readFileSync(card, 'utf8') });
    for (const k of Object.keys(T)) for (const view of ['setup', 'process']) {
      const r = await p.evaluate(([st, topo, sp, view, lang]) => { document.querySelectorAll('heatpump-optimizer-card').forEach(e => e.remove()); const s = JSON.parse(JSON.stringify(st)); s[sp].attributes.setup_topology = topo;
        for (const [n, v] of [['livingroom', 21.3], ['top', 52], ['low', 33], ['l', 20.6]]) s['sensor.' + n] = { state: String(v), attributes: { unit_of_measurement: '°C' } };
        const c = document.createElement('heatpump-optimizer-card'); c.setConfig({ type: 'custom:heatpump-optimizer-card' }); document.body.append(c); c.hass = { states: s, language: lang, locale: { language: lang } }; c._onCardClick({}); c.dialog.page = 'setup'; c.setupView = view; c._render();
        const root = c.shadowRoot, v = root.querySelector(view === 'setup' ? '.setup-svg' : '.pv-canvas svg'); if (!v) return { none: true, plant: !!topo.plant }; v.setAttribute('data-shot', '1'); const vb = v.getBoundingClientRect();
        const ts = [...v.querySelectorAll('text')], bad = ts.filter(t => { const q = t.getBoundingClientRect(); return q.width && (q.right > vb.right + 1 || q.left < vb.left - 1 || q.bottom > vb.bottom + 1); }).map(t => t.textContent.trim());
        const page = root.textContent; return { edges: [...v.querySelectorAll('[data-edge]')].map(e => e.dataset.edge).join(' '), texts: ts.map(t => t.textContent.trim()).filter(Boolean).join(' | '), outside: bad, raw: (page.match(/\b(?:setup|process)\.[a-z_]+(?:\.[a-z_]+)*\b|undefined|NaN/g) || []) }; }, [states, T[k], rig.DEFAULT_SPACE, view, lang]);
      if (!dark) console.log(lang, k, view, JSON.stringify(r)); if (r.none) continue;
      if (full || /^(layered|uniform)-3z$/.test(k)) { const h = await p.$('heatpump-optimizer-card >> [data-shot]'); if (h) await h.screenshot({ path: `${out}/${lang}-${k}-${view}-${dark ? 'dark' : 'light'}-${w}.png` }); } }
    console.log(lang, 'page errors', dark, w, JSON.stringify(err.slice(0, 3))); await p.close(); } await b.close(); })();
