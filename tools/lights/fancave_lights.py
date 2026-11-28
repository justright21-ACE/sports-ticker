#!/usr/bin/env python3
"""FanCave lights: Kasa bulbs flash team colors when your teams score.

Runs on any always-on Linux box at home, or an Android tablet in Termux. Watches ESPN's
scoreboards like the ticker does and talks to the bulbs straight over your Wi-Fi,
so a score shows up in a few seconds. Your Kasa login stays in
~/fancave-lights/lights.json on this computer only (readable by you alone).

  python3 fancave_lights.py setup        ask for the Kasa login, find the bulbs, save
  python3 fancave_lights.py test [team]  flash once (team: bears, usc, wisconsin, eagles,
                                         bulls, spurs, whitesox, blackhawks, or td)
  python3 fancave_lights.py find <ip>    list the Kasa devices on that network
  python3 fancave_lights.py run          watch the games (what the background service runs)

What flashes (same rules as the ticker's old lights):
  - your teams' games, every sport, and the NFL's prime-time / special-day games
  - touchdown: the long show; field goal, safety, two points: a quick blast
  - hockey goal: a quick blast; baseball: home runs only; basketball: your team winning
  - only your team's scores in your teams' games ("opponents": true for both sides);
    both teams in prime-time games neither of your teams is in
After a show each bulb goes back to exactly how it was (color, white, brightness, off).
"""
import asyncio
import colorsys
import datetime
import getpass
import ipaddress
import json
import os
import sys
import time
import urllib.request

HOME = os.path.expanduser('~/fancave-lights')
CFG = os.path.join(HOME, 'lights.json')
ESPN = 'https://site.api.espn.com/apis/site/v2/sports/'
LEAGUES = {'nfl': 'football/nfl', 'ncaaf': 'football/college-football', 'nba': 'basketball/nba',
           'mlb': 'baseball/mlb', 'nhl': 'hockey/nhl'}
DEFAULTS = {
    'email': '', 'password': '',          # your Kasa (TP-Link) login: newer bulbs need it, kept on this computer only
    'bulbs': [],                          # the bulbs' IP addresses
    'teams': {'nfl': ['CHI', 'PHI'], 'ncaaf': ['USC', 'WIS'], 'nba': ['SA', 'CHI'],
              'mlb': ['CHW', 'CWS'], 'nhl': ['CHI']},
    'primetime_nfl': True,                # NFL night games and every non-Sunday game too
    'opponents': False,                   # in your teams' games: flash for the other team's scores too
    'delay_sec': 0,                       # TV a bit behind? wait this long before flashing (no spoilers)
    'quick_flashes': 4, 'td_flashes': 10, 'step_sec': 1.2,
    'brightness': 100,
    'timezone': 'America/Chicago',
}
# your teams' colors, already bulb-friendly (a bulb can't show navy or black: those become a bright version or white)
COLORS = {
    'nfl:CHI': ['ff4a00', '1a3cff'], 'nfl:PHI': ['00c060', 'ffffff'], 'ncaaf:USC': ['ff0018', 'ffb400'],
    'ncaaf:WIS': ['ff0000', 'ffffff'], 'nba:CHI': ['ff0030', 'ffffff'], 'nba:SA': ['ffffff', 'b0c4d0'],
    'nba:SAS': ['ffffff', 'b0c4d0'], 'mlb:CHW': ['ffffff', 'b0c4d0'], 'mlb:CWS': ['ffffff', 'b0c4d0'],
    'nhl:CHI': ['ff0020', 'ffc000'],
}
NICK = {'bears': 'nfl:CHI', 'eagles': 'nfl:PHI', 'usc': 'ncaaf:USC', 'wisconsin': 'ncaaf:WIS', 'bulls': 'nba:CHI',
        'spurs': 'nba:SA', 'whitesox': 'mlb:CHW', 'blackhawks': 'nhl:CHI'}


def log(*a):
    print(time.strftime('%m-%d %H:%M:%S'), *a, flush=True)


def load_cfg():
    cfg = dict(DEFAULTS)
    try:
        with open(CFG) as f:
            cfg.update(json.load(f))
    except FileNotFoundError:
        pass
    return cfg


def save_cfg(cfg):
    os.makedirs(HOME, exist_ok=True)
    fd = os.open(CFG, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)   # only you can read it
    with os.fdopen(fd, 'w') as f:
        json.dump(cfg, f, indent=2)
    os.chmod(CFG, 0o600)


# ---------------------------------------------------------------- colors
def _rgb(h):
    h = str(h or '').lstrip('#')
    if len(h) != 6:
        return None
    try:
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return None


def bulb_color(h):
    """A team color as a bulb can show it: colorful ones at full strength, black / white / gray as white."""
    c = _rgb(h)
    if not c:
        return 'ffffff'
    mx, mn = max(c), min(c)
    if not mx or (mx - mn) / mx <= 0.3:
        return 'ffffff'
    k = 255 / mx
    return ''.join('%02x' % min(255, round(v * k)) for v in c)


def team_colors(lg, team):
    ab = str(team.get('abbreviation', '')).upper()
    if lg + ':' + ab in COLORS:
        return COLORS[lg + ':' + ab]
    c1, c2 = bulb_color(team.get('color')), bulb_color(team.get('alternateColor'))
    if c1 == 'ffffff' and c2 != 'ffffff':
        c1, c2 = c2, c1
    if c2 == c1:
        c2 = 'ffffff' if c1 != 'ffffff' else ''         # all white: white and your normal light, back and forth
    return [c1, c2]


def hsv_of(h):
    r, g, b = _rgb(h)
    hh, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return round(hh * 360) % 360, round(s * 100)


# ---------------------------------------------------------------- bulbs
class Bulbs:
    def __init__(self, cfg):
        self.cfg, self.devs = cfg, {}

    def _creds(self):
        from kasa import Credentials
        return Credentials(self.cfg['email'], self.cfg['password']) if self.cfg.get('email') else None

    async def _dev(self, ip):
        from kasa import Discover
        d = self.devs.get(ip)
        if d is None:
            d = await Discover.discover_single(ip, credentials=self._creds(), discovery_timeout=5)
            if d is None:
                raise RuntimeError('no answer from ' + ip)
            self.devs[ip] = d
        await d.update()
        return d

    async def _each(self, fn):
        async def one(ip):
            try:
                await fn(await self._dev(ip))
            except Exception as e:                                  # a bulb that's unplugged / off the Wi-Fi: skip it, reconnect next time
                self.devs.pop(ip, None)
                log('bulb', ip, 'skipped:', type(e).__name__, e)
        await asyncio.gather(*(one(ip) for ip in self.cfg['bulbs']))

    async def show(self, cols, n, label=''):
        from kasa import Module
        saved = {}

        async def keep(d):
            L = d.modules[Module.Light]
            ct = 0
            try:
                ct = L.color_temp or 0
            except Exception:
                pass
            saved[d.host] = (d.is_on, tuple(L.hsv) if not ct else None, ct, L.brightness)

        await self._each(keep)
        log('show', label, 'x%d' % n, ' / '.join(c or 'normal' for c in cols))
        step = float(self.cfg['step_sec'])
        for i in range(max(1, n)):
            c = cols[i % 2]
            t0 = time.time()

            async def paint(d, c=c):
                L = d.modules[Module.Light]
                if c:
                    hh, s = hsv_of(c)
                    if not d.is_on:
                        await d.turn_on()
                    await L.set_hsv(hh, s, int(self.cfg['brightness']), transition=0)
                else:
                    await self._restore(d, saved.get(d.host))

            await self._each(paint)
            await asyncio.sleep(max(0.1, step - (time.time() - t0)))
        await self._each(lambda d: self._restore(d, saved.get(d.host)))

    async def _restore(self, d, s):
        from kasa import Module
        if not s:
            return
        on, hsv, ct, br = s
        L = d.modules[Module.Light]
        if not on:
            await d.turn_off()
            return
        if ct:
            await L.set_color_temp(ct, brightness=br, transition=0)
        elif hsv:
            await L.set_hsv(hsv[0], hsv[1], hsv[2], transition=0)


# ---------------------------------------------------------------- games
def get_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 fancave-lights'})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)


def local_time(iso, tzname):
    t = datetime.datetime.fromisoformat(str(iso).replace('Z', '+00:00'))
    try:
        from zoneinfo import ZoneInfo
        return t.astimezone(ZoneInfo(tzname))
    except Exception:
        return t.astimezone(datetime.timezone(datetime.timedelta(hours=-6)))


def primetime(ev, tzname):
    """The ticker's NFL big games: every game not on a Sunday, and Sunday night (or a Sunday-morning game overseas)."""
    try:
        t = local_time(ev['date'], tzname)
    except Exception:
        return False
    return t.weekday() != 6 or t.hour >= 18 or t.hour < 11


class Watcher:
    def __init__(self, cfg, bulbs):
        self.cfg, self.bulbs = cfg, bulbs
        self.seen, self.last, self.next_at = {}, {}, {}
        self.queue = asyncio.Queue()

    def mine(self, lg, ab):
        return str(ab).upper() in [x.upper() for x in self.cfg['teams'].get(lg, [])]

    def check(self, lg, data, first=False):
        """One scoreboard: what scored since the last look. Returns True if a watched game is live."""
        live = False
        for ev in data.get('events', []):
            try:
                comp = ev['competitions'][0]
                side = {c['homeAway']: c for c in comp['competitors']}
                a, h = side['away'], side['home']
                state = comp.get('status', ev.get('status', {}))['type']['state']
            except (KeyError, IndexError, TypeError):
                continue
            ours = [s for s in ('away', 'home') if self.mine(lg, side[s]['team'].get('abbreviation'))]
            pt = lg == 'nfl' and self.cfg['primetime_nfl'] and primetime(ev, self.cfg['timezone'])
            if not ours and not pt:
                continue
            try:
                sa, sh = int(a.get('score') or 0), int(h.get('score') or 0)
            except ValueError:
                continue
            gid, fin = str(ev.get('id')), state == 'post'
            if state == 'in':
                live = True
            p = self.seen.get(gid)
            self.seen[gid] = {'a': sa, 'h': sh, 'fin': fin}
            if first or p is None:                                    # first look at this game: its score is the starting point
                continue
            sides = ours if ours and not self.cfg['opponents'] else ['away', 'home']
            if lg in ('nba', 'ncaab', 'wnba'):                        # basketball: only the winner, when it goes final
                if fin and not p['fin'] and sa != sh:
                    w = 'away' if sa > sh else 'home'
                    if w in sides:
                        self.add(lg, gid, side[w]['team'], 'win', self.cfg['quick_flashes'])
                continue
            if not (state == 'in' or fin):
                continue
            for s, d in (('away', sa - p['a']), ('home', sh - p['h'])):
                if d <= 0 or s not in sides:
                    continue
                n, what = self.cfg['quick_flashes'], 'goal'
                if lg in ('nfl', 'ncaaf'):
                    if d < 2:
                        continue                                      # the extra point: part of the touchdown
                    if d >= 6:
                        n, what = self.cfg['td_flashes'], 'touchdown'
                    else:
                        what = 'field goal' if d == 3 else 'two points'
                elif lg == 'mlb':
                    lp = (comp.get('situation') or {}).get('lastPlay') or {}
                    txt = str(lp.get('text', '')) + ' ' + str((lp.get('type') or {}).get('text', ''))
                    if not any(k in txt.lower() for k in ('home run', 'homer', 'grand slam')):
                        continue                                      # baseball: home runs only
                    what = 'home run'
                self.add(lg, gid + ':' + s, side[s]['team'], what, n)
        return live

    def add(self, lg, key, team, what, n):
        now = time.time()
        if now - self.last.get(key, 0) < 75:                         # the same team again within a minute: one show
            return
        self.last[key] = now
        label = '%s %s %s' % (lg.upper(), team.get('abbreviation', ''), what)
        self.queue.put_nowait((now + float(self.cfg['delay_sec']), team_colors(lg, team), int(n), label))
        log('score:', label)

    async def poll(self):
        first = {lg: True for lg in LEAGUES}
        while True:
            now = time.time()
            for lg, path in LEAGUES.items():
                if not self.cfg['teams'].get(lg) and not (lg == 'nfl' and self.cfg['primetime_nfl']):
                    continue
                if now < self.next_at.get(lg, 0):
                    continue
                url = ESPN + path + '/scoreboard' + ('?groups=80&limit=300' if lg == 'ncaaf' else '?limit=200')
                try:
                    data = await asyncio.to_thread(get_json, url)
                    live = self.check(lg, data, first[lg])
                    first[lg] = False
                    self.next_at[lg] = now + (8 if live else 90)      # a game of yours on: every 8 seconds
                except Exception as e:
                    log('ESPN', lg, 'failed:', type(e).__name__, e)
                    self.next_at[lg] = now + 30
            await asyncio.sleep(2)

    async def shows(self):
        while True:
            at, cols, n, label = await self.queue.get()
            if at > time.time():
                await asyncio.sleep(at - time.time())
            try:
                await self.bulbs.show(cols, n, label)
            except Exception as e:
                log('show failed:', type(e).__name__, e)


# ---------------------------------------------------------------- commands
async def scan(base_ip, creds=None):
    """Every Kasa device on that network, asked one address at a time (twice, slowly) so a sleepy bulb isn't missed."""
    from kasa import Discover
    net = ipaddress.ip_network(base_ip + '/24', strict=False)
    sem, found = asyncio.Semaphore(16), {}

    async def one(ip):
        if str(ip) in found:
            return
        async with sem:
            try:
                d = await Discover.discover_single(str(ip), credentials=creds, discovery_timeout=4)
            except Exception:
                return
            if d is None:
                return
            name = ''
            try:
                await d.update()
                name = d.alias or ''
            except Exception as e:
                msg = str(e).lower()
                name = '(wrong Kasa email / password?)' if 'auth' in msg or 'credential' in msg or 'login' in msg else '(no name: %s)' % type(e).__name__
            try:
                await d.disconnect()
            except Exception:
                pass
            found[str(ip)] = (str(ip), str(d.model or '?'), name)

    for _ in range(2):
        await asyncio.gather(*(one(ip) for ip in net.hosts()))
    return sorted(found.values(), key=lambda x: ipaddress.ip_address(x[0]))


def my_ip():
    """This device's address on the home Wi-Fi (no traffic is sent)."""
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 53))
        ip = s.getsockname()[0]
        s.close()
        return ip if ipaddress.ip_address(ip).is_private and not ip.startswith('100.115.') else ''
    except Exception:
        return ''


def ask(q, default=''):
    a = input('%s%s: ' % (q, ' [%s]' % default if default else '')).strip()
    return a or default


async def cmd_setup():
    from kasa import Credentials
    cfg = load_cfg()
    print('\nFanCave lights setup. Your Kasa login is saved on this computer only (%s, readable by you alone).\n' % CFG)
    cfg['email'] = ask('Kasa app email', cfg.get('email', ''))
    pw = getpass.getpass('Kasa app password (typing is hidden; Enter keeps the saved one): ')
    if pw:
        cfg['password'] = pw
    me = my_ip()
    print('\nTo find the bulbs: this device\'s Wi-Fi address' + (' (found it: press Enter)' if me else
          ' (Samsung: Settings > Connections > Wi-Fi > the gear by your network > IP address; it looks like 192.168.1.37)'))
    print('Or type the bulbs\' addresses yourself, separated by spaces.')
    a = ask('Address', me)
    ips = a.split()
    if len(ips) == 1:
        print('Looking for Kasa devices on %s.x (about a minute)...' % '.'.join(ips[0].split('.')[:3]))
        creds = Credentials(cfg['email'], cfg['password']) if cfg['email'] else None
        found = await scan(ips[0], creds)
        if not found:
            print('No Kasa devices answered. Check the address, or type the bulbs\' addresses instead (Kasa app or your router).')
            return
        for i, (ip, model, name) in enumerate(found, 1):
            print('  %d. %-15s %-8s %s' % (i, ip, model, name))
        bulbs = [f for f in found if str(f[1]).upper().startswith(('KL', 'LB', 'L5', 'L6', 'L9'))]
        if not bulbs:
            print('\nNo color bulbs answered (KL125s would show as KL125). Is every lamp with one in it switched on?')
            print('Turn them on (the Kasa app should show them online), then run setup again. Nothing was changed.')
            return
        pick = ask('Which ones flash? Numbers separated by spaces, or Enter for every bulb (%d)' % len(bulbs))
        ips = [found[int(x) - 1][0] for x in pick.split() if x.isdigit() and 0 < int(x) <= len(found)] if pick else [b[0] for b in bulbs]
        if not ips:
            print('No bulbs picked. Nothing was changed.')
            return
    cfg['bulbs'] = ips
    save_cfg(cfg)
    print('\nSaved %d bulb(s): %s. Test flash (Bears colors) now...' % (len(ips), ', '.join(ips)))
    await Bulbs(cfg).show(COLORS['nfl:CHI'], cfg['quick_flashes'], 'TEST')
    print('Done. Tip: in your router, reserve these addresses for the bulbs so they never change.')


async def cmd_test(arg):
    cfg = load_cfg()
    if not cfg['bulbs']:
        sys.exit('No bulbs saved yet: run  python3 fancave_lights.py setup')
    key = NICK.get((arg or 'bears').lower(), 'nfl:CHI')
    n = cfg['td_flashes'] if arg == 'td' else cfg['quick_flashes']
    await Bulbs(cfg).show(COLORS[key], n, 'TEST ' + (arg or 'bears'))


async def cmd_run():
    cfg = load_cfg()
    if not cfg['bulbs']:
        sys.exit('No bulbs saved yet: run  python3 fancave_lights.py setup')
    log('watching:', ', '.join('%s %s' % (k.upper(), '/'.join(v)) for k, v in cfg['teams'].items() if v),
        '+ NFL prime time' if cfg['primetime_nfl'] else '', '| bulbs:', ', '.join(cfg['bulbs']))
    w = Watcher(cfg, Bulbs(cfg))
    await asyncio.gather(w.poll(), w.shows())


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'run'
    if cmd == 'setup':
        asyncio.run(cmd_setup())
    elif cmd == 'test':
        asyncio.run(cmd_test(sys.argv[2] if len(sys.argv) > 2 else ''))
    elif cmd == 'find' and len(sys.argv) > 2:
        for f in asyncio.run(scan(sys.argv[2])):
            print('%-15s %-8s %s' % f)
    elif cmd == 'run':
        asyncio.run(cmd_run())
    else:
        print(__doc__)


if __name__ == '__main__':
    main()
