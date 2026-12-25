// node mock/render.js : the four mock renders beside mock.html
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const b = await chromium.launch();
  for (const [size, width] of [['desktop', 1240], ['phone', 390]]) for (const mode of ['light', 'dark']) {
    const p = await b.newPage({ viewport: { width, height: 800 }, deviceScaleFactor: 2 });
    await p.goto('file://' + path.join(__dirname, 'mock.html') + '#' + mode);
    const over = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth);
    await p.screenshot({ path: path.join(__dirname, `${size}-${mode}.png`), fullPage: true });
    console.log(size, mode, over ? 'OVERFLOWS' : 'fits');
  }
  await b.close();
})();
