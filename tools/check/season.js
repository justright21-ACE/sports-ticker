// Playoff switch check (Dec 26): a fake clock in mid-January with ESPN saying "postseason": the rooting guide, playoff
// picture, standings, power rankings and leaders must be gone, and no script errors.
const { chromium } = require('playwright'); const path = require('path');
const ROOT = require('path').resolve(__dirname, '..', '..');
const SB = JSON.stringify({ season: { type: 3, year: 2026 }, week: { number: 1 }, leagues: [{ calendar: [] }], events: [] });
(async () => {
  const b = await chromium.launch(); let bad = 0;
  for (const [when, view] of [['2027-01-12T12:00:00-06:00', ''], ['2027-01-16T12:00:00-06:00', 'view=matchup']]) {
    const p = await b.newPage({ viewport: { width: 1920, height: 1080 } }); const errs = [];
    p.on('pageerror', e => errs.push(String(e.message)));
    await p.clock.install({ time: new Date(when) });
    await p.route('**/*', r => { const u = r.request().url(); if (u.startsWith('file://')) return r.continue();
      return r.fulfill({ status: 200, contentType: 'application/json', body: /football\/nfl\/scoreboard/.test(u) ? SB : '{}' }); });
    await p.goto('file://' + ROOT + '/index.html' + (view ? '?' + view : ''));
    await p.clock.runFor(20000);
    const r = await p.evaluate(() => ({ phase: seasonPhase.nfl, root: rootGuideNow(), inPost: inPost('nfl'), pic: playoffPictureOpen('nfl'),
      kept: postFilter([{ lg: 'nfl', power: true }, { lg: 'nfl', stand: true }, { lg: 'nfl', root: true }, { lg: 'nfl', leaders: true }, { lg: 'nfl', games: [] }]).length }));
    const ok = r.phase === 3 && r.root === null && r.inPost && !r.pic && r.kept === 1 && !errs.length; if (!ok) bad++;
    console.log((ok ? 'ok   ' : 'FAIL ') + when + ' ' + (view || 'main') + ' ' + JSON.stringify(r) + (errs.length ? ' ERRS ' + errs.slice(0, 3) : ''));
    await p.close();
  }
  await b.close();
  console.log('=== season switch: ' + (bad ? 'FAIL' : 'PASS') + ' ===');
  process.exit(bad ? 1 : 0);
})();
