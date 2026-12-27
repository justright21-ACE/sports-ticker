// Pre-update check for the TV pages and the remote (Dec 26): loads each page headless from this working copy
// (ESPN and the other sites answer "{}" so nothing outside is touched), lets each run ~12 s, and fails on any
// uncaught script error. Usage:  NODE_PATH=$(npm root -g) node tools/check/screens.js   (needs playwright)
const { chromium } = require('playwright');
const path = require('path');
const ROOT = path.resolve(__dirname, '..', '..');
const PAGES = ['index.html', 'index.html?view=matchup', 'stats.html', 'bar.html', 'remote.html?code=smoketest1', 'index.html?movie=1', 'index.html?view=matchup&gameskin=1'];
(async () => {
  const b = await chromium.launch();
  let bad = 0;
  for (const pg of PAGES) {
    const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
    const errs = [];
    p.on('pageerror', e => errs.push(String(e && e.message || e)));
    await p.route('**/*', r => {
      const u = r.request().url();
      if (u.startsWith('file://')) return r.continue();
      return r.fulfill({ status: 200, contentType: 'application/json', body: '{}' });
    });
    try {
      await p.goto('file://' + path.join(ROOT, pg.split('?')[0]) + (pg.indexOf('?') > 0 ? '?' + pg.split('?')[1] : ''), { timeout: 20000 });
      await p.waitForTimeout(12000);
    } catch (e) { errs.push('load: ' + e.message); }
    console.log((errs.length ? 'FAIL ' : 'ok   ') + pg + (errs.length ? '\n   - ' + errs.slice(0, 5).join('\n   - ') : ''));
    if (errs.length) bad++;
    await p.close();
  }
  await b.close();
  console.log('\n=== screens smoke test: ' + (bad ? 'FAIL (' + bad + ')' : 'PASS') + ' ===');
  process.exit(bad ? 1 : 0);
})();
