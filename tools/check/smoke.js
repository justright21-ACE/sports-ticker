// The TV safety check: loads each screen in a real browser (with the internet blocked, plus the built-in demo
// games) and fails if any of them throws an error. Run by .github/workflows/check.yml on every change.
const { chromium } = require('playwright');
const path = require('path');
const PAGE = 'file://' + path.resolve(__dirname, '../../index.html');
const RUNS = [
  ['main screen', '?framed=1'], ['main screen, demo games', '?framed=1&demo=1'], ['matchup screen', '?framed=1&view=matchup'],
  ['matchup screen, demo games', '?framed=1&view=matchup&demo=1'], ['stats screen', '?framed=1&view=stats'], ['stats screen, demo games', '?framed=1&view=stats&demo=1'],
  ['wrap', '?framed=1&wrap=morning&demo=1'], ['small screen', '?framed=1&demo=1', 800, 480], ['square screen', '?framed=1&demo=1', 1280, 1024]
];
(async () => {
  const b = await chromium.launch();
  let bad = 0;
  for (const [name, q, w, h] of RUNS) {
    const ctx = await b.newContext({ viewport: { width: w || 1920, height: h || 1080 } });
    await ctx.route(/^https?:/, r => r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: '{}' }));
    const p = await ctx.newPage(), errs = [];
    p.on('pageerror', e => errs.push(e.message));
    await p.goto(PAGE + q);
    await p.waitForTimeout(8000);
    const alive = await p.evaluate(() => typeof state === 'object' && typeof renderPage === 'function').catch(() => false);
    if (!alive) errs.push('the ticker never started');
    if (alive) {                                  // step through every screen once
      const n = await p.evaluate(() => state.pages.length);
      for (let i = 0; i < Math.min(n, 60); i++) await p.evaluate(i => { state.pageIndex = i; try { renderPage(); } catch (e) { setTimeout(() => { throw e; }); } }, i);
      await p.waitForTimeout(1500);
    }
    console.log((errs.length ? 'FAIL ' : 'ok   ') + name + (errs.length ? ': ' + [...new Set(errs)].slice(0, 3).join(' | ') : ''));
    if (errs.length) bad++;
    await ctx.close();
  }
  await b.close();
  process.exit(bad ? 1 : 0);
})();
