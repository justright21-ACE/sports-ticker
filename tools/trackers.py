#!/usr/bin/env python3
"""Star trackers for the ticker and the lights: writes data/trackers.json.

  - Wembanyama (Spurs): career totals and this season's averages (ESPN), and the next round-number milestones
  - Bedard (Blackhawks): career goals / points and this season (the NHL's own stats)
  - Bears record watch: this season's team leaders against the franchise single-season records
  - Ronaldo: his career goal count, from the ticker's own checked total (index.html, CR7 base and day) plus every
    Al Nassr goal since (ESPN), with the goals per match, so the lights can catch No. 1,000 the moment it happens
Runs every 2 hours (.github/workflows/trackers.yml). No keys needed.
"""
import datetime, json, os, re, sys, time, urllib.request

OUT = 'data/trackers.json'
ESPN = 'https://site.api.espn.com/apis/site/v2/sports/'
WEB = 'https://site.web.api.espn.com/apis/common/v3/'
CORE = 'https://sports.core.api.espn.com/v2/sports/'
NHL = 'https://api-web.nhle.com/v1/'

# Bears single-season franchise records (checked Dec 5 2026: chicagobears.com, ESPN)
BEARS_RECORDS = [
    {'cat': 'passingYards', 'label': 'passing yards', 'record': 3942, 'holder': 'Caleb Williams', 'year': 2025},
    {'cat': 'rushingYards', 'label': 'rushing yards', 'record': 1852, 'holder': 'Walter Payton', 'year': 1977},
    {'cat': 'receivingYards', 'label': 'receiving yards', 'record': 1508, 'holder': 'Brandon Marshall', 'year': 2012},
    {'cat': 'sacks', 'label': 'sacks', 'record': 18.5, 'holder': 'Robert Quinn', 'year': 2021},
]


def get(url):
    for i in range(3):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'fancave-wire', 'Accept': 'application/json'}), timeout=30).read().decode('utf-8'))
        except Exception as e:
            err = e
            time.sleep(3)
    raise err


def next_round(n, step):
    return (int(n) // step + 1) * step


def nba_season(now):
    return now.year + 1 if now.month >= 9 else now.year


def wemby(now):
    out = {}
    try:
        s = get(WEB + 'search?query=Victor%20Wembanyama&limit=5&type=player')
        pid = ''
        for it in (s.get('items') or s.get('results') or []):
            for x in (it.get('contents') or [it]):
                if re.search(r'wembanyama', json.dumps(x), re.I) and re.search(r'basketball|nba', json.dumps(x), re.I):
                    pid = str(x.get('id') or '')
                    m = re.search(r'athletes?/(\d+)', json.dumps(x))
                    if not pid.isdigit() and m:
                        pid = m.group(1)
                    if pid.isdigit():
                        break
            if pid.isdigit():
                break
        if not pid.isdigit():
            pid = '5104157'
        out['id'] = pid
        st = get(WEB + 'sports/basketball/nba/athletes/%s/stats' % pid)
        cats = {c.get('name'): c for c in st.get('categories', [])}
        print('wemby categories:', list(cats))
        def career(cat):
            c = cats.get(cat) or {}
            labels = c.get('labels') or c.get('names') or []
            tot = c.get('totals') or []
            return dict(zip(labels, tot)) if tot else {}
        def season(cat):
            c = cats.get(cat) or {}
            labels = c.get('labels') or c.get('names') or []
            rows = c.get('statistics') or []
            row = rows[-1] if rows else {}
            yr = (row.get('season') or {}).get('year')
            return yr, dict(zip(labels, row.get('stats') or []))
        tot = career('totals')
        yr, avg = season('averages')
        print('wemby totals:', tot, '| averages', yr, avg)
        num = lambda v: float(str(v).replace(',', '')) if v not in (None, '', '-') else 0
        out['career'] = {'PTS': num(tot.get('PTS')), 'REB': num(tot.get('REB')), 'BLK': num(tot.get('BLK')), 'AST': num(tot.get('AST')), 'GP': num(tot.get('GP'))}
        out['season'] = {'year': yr, 'PTS': num(avg.get('PTS')), 'REB': num(avg.get('REB')), 'BLK': num(avg.get('BLK')), 'AST': num(avg.get('AST')), 'GP': num(avg.get('GP'))}
        c = out['career']
        out['next'] = [{'stat': 'BLK', 'label': 'career blocks', 'now': c['BLK'], 'at': next_round(c['BLK'], 100)},
                       {'stat': 'PTS', 'label': 'career points', 'now': c['PTS'], 'at': next_round(c['PTS'], 1000)},
                       {'stat': 'REB', 'label': 'career rebounds', 'now': c['REB'], 'at': next_round(c['REB'], 500)}]
    except Exception as e:
        print('wemby: unavailable', type(e).__name__, e)
    return out


def bedard():
    out = {}
    try:
        pid = ''
        r = get(NHL + 'roster/CHI/current')
        for grp in ('forwards', 'defensemen', 'goalies'):
            for p in r.get(grp, []):
                if (p.get('lastName') or {}).get('default') == 'Bedard':
                    pid = str(p.get('id'))
        pid = pid or '8484144'
        d = get(NHL + 'player/%s/landing' % pid)
        car = (d.get('careerTotals') or {}).get('regularSeason') or {}
        sub = ((d.get('featuredStats') or {}).get('regularSeason') or {}).get('subSeason') or {}
        out = {'id': pid, 'career': {'G': car.get('goals', 0), 'A': car.get('assists', 0), 'P': car.get('points', 0), 'GP': car.get('gamesPlayed', 0)},
               'season': {'G': sub.get('goals', 0), 'A': sub.get('assists', 0), 'P': sub.get('points', 0), 'GP': sub.get('gamesPlayed', 0)}}
        out['next'] = [{'stat': 'G', 'label': 'career goals', 'now': out['career']['G'], 'at': next_round(out['career']['G'], 50)},
                       {'stat': 'P', 'label': 'career points', 'now': out['career']['P'], 'at': next_round(out['career']['P'], 50)}]
        print('bedard:', out)
    except Exception as e:
        print('bedard: unavailable', type(e).__name__, e)
    return out


def bears(now):
    out = {'records': [], 'games_left': None}
    season = now.year if now.month >= 6 else now.year - 1
    try:
        t = get(ESPN + 'football/nfl/teams/3')
        recs = (((t.get('team') or {}).get('record') or {}).get('items') or [])
        gp = 0
        for it in recs:
            if it.get('type') == 'total':
                for s in it.get('stats', []):
                    if s.get('name') == 'gamesPlayed':
                        gp = int(s.get('value') or 0)
        out['games_left'] = max(0, 17 - gp) if gp else None
        L = get(CORE + 'football/leagues/nfl/seasons/%d/types/2/teams/3/leaders' % season)
        cats = {c.get('name'): c for c in L.get('categories', [])}
        print('bears leader categories:', list(cats)[:20], '| games played', gp)
        for r in BEARS_RECORDS:
            c = cats.get(r['cat'])
            if not c or not c.get('leaders'):
                continue
            ld = c['leaders'][0]
            name = ''
            try:
                a = get(ld['athlete']['$ref'].replace('http://', 'https://'))
                name = a.get('displayName') or a.get('fullName') or ''
            except Exception:
                pass
            val = float(ld.get('value') or 0)
            row = dict(r, player=name, now=val)
            if gp:
                row['pace'] = round(val / gp * 17, 1)
            out['records'].append(row)
        print('bears records:', out['records'])
    except Exception as e:
        print('bears: unavailable', type(e).__name__, e)
    return out


def cr7(now):
    """Ronaldo's career goals: the ticker's checked total plus every goal for Al Nassr since, per match."""
    out = {}
    try:
        src = open('index.html', encoding='utf-8').read()
        m = re.search(r"var CR7 = \{[^\n]*?base: (\d+),[^\n]*?day: '(\d{4}-\d\d-\d\d)'", src)
        lg = re.search(r"leagues: \[([^\]]+)\], team: /nassr/i", src)
        base, day = int(m.group(1)), m.group(2)
        leagues = re.findall(r"'([^']+)'", lg.group(1)) if lg else ['ksa.1', 'ksa.kings.cup', 'afc.champions', 'afc.cup']
        start = datetime.date.fromisoformat(day) + datetime.timedelta(days=1)
        months, d = [], datetime.date(start.year, start.month, 1)
        while d <= now.date():
            months.append(d.strftime('%Y%m'))
            d = datetime.date(d.year + (d.month == 12), d.month % 12 + 1, 1)
        per, seen = {}, set()
        for L in leagues:
            for mo in months:
                try:
                    sb = get(ESPN + 'soccer/%s/scoreboard?dates=%s&limit=500' % (L, mo))
                except Exception:
                    continue
                for ev in sb.get('events', []):
                    if ev.get('id') in seen:
                        continue
                    t = datetime.datetime.fromisoformat(ev['date'].replace('Z', '+00:00')).date()
                    if t < start:
                        continue
                    comp = (ev.get('competitions') or [{}])[0]
                    me = [c for c in comp.get('competitors', []) if re.search(r'nassr', (c.get('team') or {}).get('displayName', ''), re.I)]
                    if not me:
                        continue
                    seen.add(ev.get('id'))
                    n = 0
                    for g in comp.get('details') or []:
                        if not g.get('scoringPlay') or g.get('ownGoal') or g.get('shootout'):
                            continue
                        if str((g.get('team') or {}).get('id', '')) != str(me[0].get('team', {}).get('id', '')):
                            continue
                        if any(re.search(r'cristiano ronaldo', a.get('displayName', '') or '', re.I) for a in g.get('athletesInvolved') or []):
                            n += 1
                    if n:
                        per[str(ev.get('id'))] = n
        out = {'base': base, 'day': day, 'total': base + sum(per.values()), 'events': per}
        print('cr7:', out)
    except Exception as e:
        print('cr7: unavailable', type(e).__name__, e)
    return out


def main():
    now = datetime.datetime.now(datetime.timezone.utc)
    out = {'wemby': wemby(now), 'bedard': bedard(), 'bears': bears(now), 'cr7': cr7(now)}
    try:
        with open(OUT) as f:
            old = json.load(f)
        old.pop('updated', None)
    except Exception:
        old = None
    for k in ('wemby', 'bedard', 'bears', 'cr7'):              # a source that didn't answer this time: keep the last good one
        if not out[k] and old and old.get(k):
            out[k] = old[k]
    if out != old:
        out['updated'] = now.strftime('%Y-%m-%dT%H:%M:%SZ')
        os.makedirs('data', exist_ok=True)
        with open(OUT, 'w') as f:
            json.dump(out, f, separators=(',', ':'))
        print('trackers.json updated')
    else:
        print('no change')
    return 0


if __name__ == '__main__':
    sys.exit(main())
