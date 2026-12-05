#!/usr/bin/env python3
"""Recruiting tracker data for the ticker: writes data/recruits.json.

Reads CollegeFootballData.com (the 247Sports Composite numbers) with the free API key kept in the repo's
GitHub secret CFBD_API_KEY (never in the code), plus ESPN's team list for logos and colors.
  - the national team class rankings
  - every high school recruit in the class (who's committed where)
  - your teams' classes (USC, Wisconsin): each commit, the star counts, the average rating
  - a feed of moves: compares every recruit's school with last time (data/recruits-state.json) and notes new
    commits, flips and decommitments by 4- and 5-stars and anyone tied to your teams
  - the transfer portal for your teams: who's coming in (and from where), who's left (and where he landed),
    with the portal moves in the same feed
No key yet: prints a note and changes nothing.
"""
import json, os, sys, time, urllib.request, urllib.parse, datetime

MINE = ['USC', 'Wisconsin']
PORTAL_OPENS = '2027-01-04'          # the January window (the ticker counts down to it); update each season
OUT, STATE = 'data/recruits.json', 'data/recruits-state.json'
API = 'https://api.collegefootballdata.com'
ESPN_TEAMS = 'https://site.api.espn.com/apis/site/v2/sports/football/college-football/teams?limit=1000'


def get(url, key=None):
    h = {'Accept': 'application/json', 'User-Agent': 'fancave-wire'}
    if key:
        h['Authorization'] = 'Bearer ' + key
    for i in range(3):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=40).read().decode('utf-8'))
        except Exception as e:
            err = e
            time.sleep(4)
    raise err


def class_year(now):
    # the class that signs next: the December / February signing periods belong to next fall's class
    return now.year + 1 if now.month >= 3 else now.year


def espn_teams():
    out = {}
    try:
        d = get(ESPN_TEAMS)
        for sp in d.get('sports', []):
            for lg in sp.get('leagues', []):
                for t in lg.get('teams', []):
                    t = t.get('team', t)
                    info = {'id': str(t.get('id', '')), 'ab': t.get('abbreviation', ''), 'color': t.get('color', ''), 'alt': t.get('alternateColor', ''),
                            'nick': t.get('name', ''), 'logo': (t.get('logos') or [{}])[0].get('href', '')}
                    for k in (t.get('location'), t.get('shortDisplayName'), t.get('displayName'), t.get('abbreviation')):
                        if k and k.lower() not in out:
                            out[k.lower()] = info
    except Exception as e:
        print('ESPN teams unavailable:', e)
    return out


ALIAS = {'miami': 'miami', 'ole miss': 'ole miss', 'usc': 'usc', 'lsu': 'lsu', 'ucf': 'ucf', 'smu': 'smu', 'byu': 'byu', 'tcu': 'tcu', 'ucla': 'ucla',
         'texas a&m': 'texas a&m', 'nc state': 'nc state', 'pittsburgh': 'pittsburgh', 'hawai\'i': 'hawai\'i', 'san josé state': 'san josé state',
         'uconn': 'uconn', 'massachusetts': 'massachusetts', 'louisiana monroe': 'ul monroe', 'appalachian state': 'app state'}


def look(teams, name):
    k = (name or '').lower()
    return teams.get(ALIAS.get(k, k)) or teams.get(k) or {}


def main():
    key = os.environ.get('CFBD_API_KEY', '').strip()
    if not key:
        print('No CFBD_API_KEY secret yet: nothing to do. (Add it under Settings > Secrets and variables > Actions.)')
        return 0
    now = datetime.datetime.now(datetime.timezone.utc)
    year = int(os.environ.get('RECRUIT_YEAR') or class_year(now))
    ranks = get(API + '/recruiting/teams?year=%d' % year, key) or []
    players = get(API + '/recruiting/players?year=%d&classification=HighSchool' % year, key) or []
    teams = espn_teams()

    def who(p):
        return {'id': str(p.get('id') or p.get('athleteId') or p.get('name')), 'name': p.get('name', ''), 'pos': p.get('position') or '',
                'stars': int(p.get('stars') or 0), 'rating': round(float(p.get('rating') or 0), 4), 'rank': p.get('ranking'),
                'ht': p.get('height'), 'wt': p.get('weight'), 'school': p.get('school') or '',
                'town': ', '.join([x for x in [p.get('city'), p.get('stateProvince')] if x]), 'team': p.get('committedTo') or ''}

    P = [who(p) for p in players]
    by_team = {}
    for p in P:
        if p['team']:
            by_team.setdefault(p['team'], []).append(p)

    def summary(name, rk=None, pts=None):
        c = sorted(by_team.get(name, []), key=lambda p: -p['rating'])
        t = look(teams, name)
        return {'team': name, 'rank': rk, 'points': pts, 'n': len(c), 'five': sum(1 for p in c if p['stars'] == 5), 'four': sum(1 for p in c if p['stars'] == 4),
                'three': sum(1 for p in c if p['stars'] == 3), 'avg': round(sum(p['rating'] for p in c) / len(c), 4) if c else 0,
                'ab': t.get('ab', ''), 'nick': t.get('nick', ''), 'color': t.get('color', ''), 'alt': t.get('alt', ''), 'logo': t.get('logo', ''), 'tid': t.get('id', '')}

    ranks = sorted([r for r in ranks if r.get('rank')], key=lambda r: r['rank'])
    print('class rankings from CFBD: %d teams; recruits: %d' % (len(ranks), len(players)))
    rank_of = {r['team']: r for r in ranks}
    table = [summary(r['team'], r['rank'], round(float(r.get('points') or 0), 2)) for r in ranks[:25]]
    for m in (MINE if table else []):                                  # no national rankings yet: no rankings screen
        if m not in [t['team'] for t in table]:
            r = rank_of.get(m, {})
            table.append(summary(m, r.get('rank'), round(float(r.get('points') or 0), 2) if r else None))
    mine = {}
    for m in MINE:
        r = rank_of.get(m, {})
        s = summary(m, r.get('rank'), round(float(r.get('points') or 0), 2) if r else None)
        s['commits'] = sorted(by_team.get(m, []), key=lambda p: -p['rating'])
        mine[m] = s
    ranked = sorted([p for p in P if p['rank']], key=lambda p: p['rank'])
    top = ranked[:30]

    # the moves since last time
    try:
        with open(STATE) as f:
            st = json.load(f)
    except Exception:
        st = {}
    try:
        with open(OUT) as f:
            feed = json.load(f).get('feed', [])
    except Exception:
        feed = []
    prev = st.get('teams', {}) if st.get('year') == year else None
    watch = {p['id']: p for p in P if p['stars'] >= 4 or p['team'] in MINE or (prev and prev.get(p['id']) in MINE)}
    stamp = now.strftime('%Y-%m-%dT%H:%M:%SZ')
    if prev is not None:
        for pid, p in watch.items():
            if pid not in prev and not p['team']:
                continue
            was = prev.get(pid) or ''
            if was == p['team']:
                continue
            if not was and p['team']:
                kind = 'commit'
            elif was and p['team']:
                kind = 'flip'
            else:
                kind = 'decommit'
            ev = {'t': stamp, 'kind': kind, 'name': p['name'], 'pos': p['pos'], 'stars': p['stars'], 'rank': p['rank'], 'to': p['team'], 'from': was or ''}
            for side in ('to', 'from'):
                tm = look(teams, ev[side]) if ev[side] else {}
                ev[side + 'Logo'], ev[side + 'Ab'] = tm.get('logo', ''), tm.get('ab', '')
            feed.insert(0, ev)
    # the transfer portal (CollegeFootballData's season = the season the players transfer for)
    try:
        portal = get(API + '/player/portal?year=%d' % year, key) or []
    except Exception as e:
        print('portal unavailable:', e)
        portal = None
    pmine, pseen = {}, {}
    prev_p = st.get('portal') if st.get('year') == year else None
    for x in portal or []:
        o, d = x.get('origin') or '', x.get('destination') or ''
        if o not in MINE and d not in MINE:
            continue
        name = ' '.join([v for v in (x.get('firstName'), x.get('lastName')) if v]).strip()
        if not name:
            continue
        pid = (name + '|' + o).lower()
        try:
            rt = round(float(x.get('rating') or 0), 4)
        except (TypeError, ValueError):
            rt = 0
        e = {'name': name, 'pos': x.get('position') or '', 'stars': int(x.get('stars') or 0), 'rating': rt,
             'from': o, 'to': d, 'date': (x.get('transferDate') or '')[:10], 'elig': x.get('eligibility') or ''}
        for side in ('from', 'to'):
            tm = look(teams, e[side]) if e[side] else {}
            e[side + 'Logo'], e[side + 'Ab'] = tm.get('logo', ''), tm.get('ab', '')
        for m in MINE:
            box = pmine.setdefault(m, {'in': [], 'out': []})
            if d == m:
                box['in'].append(e)
            if o == m:
                box['out'].append(e)
        pseen[pid] = d
        if prev_p is not None and prev_p.get(pid, None) != d:          # new in the portal, or just picked a school
            kind = 'pin' if d in MINE else 'pout'
            if pid in prev_p and o in MINE and d and d not in MINE:
                kind = 'pland'                                         # one of yours found his new school
            ev = {'t': stamp, 'kind': kind, 'name': name, 'pos': e['pos'], 'stars': e['stars'], 'rank': None, 'to': d, 'from': o,
                  'toLogo': e['toLogo'], 'toAb': e['toAb'], 'fromLogo': e['fromLogo'], 'fromAb': e['fromAb']}
            feed.insert(0, ev)
    for m in pmine:
        for k in ('in', 'out'):
            pmine[m][k].sort(key=lambda e: (-e['stars'], -e['rating'], e['name']))
    st = {'year': year, 'teams': {p['id']: p['team'] for p in P}}   # every recruit's school, for next time
    st['portal'] = pseen if portal is not None else (prev_p or {})
    feed = feed[:40]

    logos = {}
    for p in top:
        if p['team'] and p['team'] not in logos:
            t = look(teams, p['team'])
            logos[p['team']] = {'logo': t.get('logo', ''), 'ab': t.get('ab', ''), 'color': t.get('color', '')}
    out = {'year': year, 'source': '247Sports Composite via CollegeFootballData.com', 'mine': mine, 'table': table, 'top': top, 'logos': logos, 'feed': feed,
           'portal': {'opens': PORTAL_OPENS, 'teams': pmine}}
    if portal is None:                                                  # the portal list didn't load: keep the last one
        try:
            with open(OUT) as f:
                out['portal'] = json.load(f).get('portal') or out['portal']
        except Exception:
            pass
    old = None
    try:
        with open(OUT) as f:
            old = json.load(f)
            old.pop('updated', None)
    except Exception:
        pass
    os.makedirs('data', exist_ok=True)
    if old != out:
        out['updated'] = stamp
        with open(OUT, 'w') as f:
            json.dump(out, f, separators=(',', ':'))
        print('recruits.json updated: %d ranked classes, %d recruits, %d moves in the feed' % (len(table), len(P), len(feed)))
    else:
        print('no change')
    with open(STATE, 'w') as f:
        json.dump(st, f, separators=(',', ':'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
