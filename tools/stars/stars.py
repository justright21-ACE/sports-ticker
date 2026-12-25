#!/usr/bin/env python3
"""STAR MATCHUP data for the matchup screen (pre-game only).

Writes data/stars.json and the player cutouts in data/stars/ (run by .github/workflows/stars.yml).

  NFL    every game in the next 8 days: each team's biggest star (league rank in counting stats this season,
         plus how established he is: career production and years in the league), head to head, with the
         numbers and a one-line note. Rate stats (passer rating, completion %) never pick a star.
  UFC    the main event (and a title co-main) from ESPN, with ESPN's standing photos (linked, not copied).
  Boxing the main event from TheSportsDB, the tale of the tape from Wikipedia.
  WWE    the main event and title matches of a premium live event, from its Wikipedia page.

Photos (football, boxing, WWE): the player's Wikimedia Commons folder. Every recent, freely licensed photo is
scored by an image model (CLIP): standing in uniform / ring gear scores high, interviews, suits, press
conferences and close-ups low. The best one is cut out keeping only the main person (person segmentation
plus background removal), so an interviewer's arm or a second player is dropped. Wrestlers must be in ring
gear. No good photo: the screen uses ESPN's headshot (football) or none. Each cutout carries its credit and
license (shown on screen). Photos are kept for 60 days, then looked for again.

Needs: requests-free (urllib), pillow, numpy, torch, open_clip_torch, ultralytics, rembg.
STARS_NO_PHOTOS=1 skips the photo step (quick runs).
"""
import json, os, re, sys, time, io, html, datetime, urllib.request, urllib.parse, hashlib, traceback

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'data', 'stars.json')
IMG_DIR = os.path.join(ROOT, 'data', 'stars')
CACHE = os.path.join(IMG_DIR, 'photos.json')
UA = 'FanCaveWire/1.0 (personal sports ticker; https://github.com/justright21-ACE/sports-ticker)'
ESPN = 'https://site.api.espn.com/apis/site/v2/sports/'
CORE = 'https://sports.core.api.espn.com/v2/sports/'
WEB = 'https://site.web.api.espn.com/apis/common/v3/sports/'
WIKI = 'https://en.wikipedia.org/w/api.php?format=json&'
COMMONS = 'https://commons.wikimedia.org/w/api.php?format=json&'
WIKIDATA = 'https://www.wikidata.org/w/api.php?format=json&'
TSDB = 'https://www.thesportsdb.com/api/v1/json/123/'
NOW = datetime.datetime.now(datetime.timezone.utc)
PHOTO_DAYS = 60
NOT_GAME = re.compile(r'interview|press conference|presser|podium|media day|red carpet|award|gala|charity|softball|golf|celebrity|ceremony|signing|speaks|speaking|visit|meets|tour\b|parade|announcement', re.I)
MARQUEE = 1.5                                            # both stars at least this: a marquee matchup
PHOTO_RULES = 4                                          # bump to look for every photo again
OK_LICENSE = re.compile(r'^(CC[ -]?BY([ -]SA)?[ -]?\d|CC0|Public domain|PD|CC BY|CC BY-SA)', re.I)
log = lambda *a: print(*a, flush=True)


def fetch(url, tries=3, raw=False, timeout=40):
    for t in range(tries):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=timeout).read()
            return b if raw else json.loads(b)
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(8 * (t + 1)); continue
            if e.code in (400, 403, 404): return None
            time.sleep(2)
        except Exception:
            time.sleep(2)
    return None


_tsdb_last = [0.0]
def tsdb(path):                                         # the free key: about 30 calls a minute
    w = 2.2 - (time.time() - _tsdb_last[0])
    if w > 0: time.sleep(w)
    _tsdb_last[0] = time.time()
    return fetch(TSDB + path) or {}


def ordinal(n):
    n = int(n)
    return '%d%s' % (n, 'TH' if 10 <= n % 100 <= 20 else {1: 'ST', 2: 'ND', 3: 'RD'}.get(n % 10, 'TH'))


def clean_html(s):
    s = re.sub(r'<[^>]+>', '', s or '')
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


def split_name(n):
    w = n.split()
    for i in range(1, len(w) - 1):                       # St. Brown, Van Ginkel, De Vito...
        if w[i].rstrip('.').lower() in ('st', 'van', 'von', 'de', 'da', 'del', 'della', 'la', 'le', 'di', 'mac', 'ter'):
            return ' '.join(w[:i]), ' '.join(w[i:])
    if len(w) > 2 and w[-1].rstrip('.') in ('Jr', 'Sr', 'II', 'III', 'IV', 'V'): return ' '.join(w[:-2]), ' '.join(w[-2:])
    return (' '.join(w[:-1]), w[-1]) if len(w) > 1 else ('', n)


# ------------------------------------------------------------------ NFL
NFL_CATS = {   # leader category: (weight, short label, overview stat name)
    'passingYards': (1.0, 'PASS YARDS', 'passingYards'), 'passingTouchdowns': (1.0, 'PASS TD', 'passingTouchdowns'),
    'rushingYards': (0.95, 'RUSH YARDS', 'rushingYards'), 'rushingTouchdowns': (0.8, 'RUSH TD', 'rushingTouchdowns'),
    'receivingYards': (0.95, 'REC YARDS', 'receivingYards'), 'receptions': (0.75, 'CATCHES', 'receptions'),
    'receivingTouchdowns': (0.8, 'REC TD', 'receivingTouchdowns'), 'sacks': (1.0, 'SACKS', 'sacks'),
    'interceptions': (0.85, 'INTERCEPTIONS', 'interceptions'), 'totalTackles': (0.6, 'TACKLES', 'totalTackles'),
    'passesDefended': (0.55, 'PASSES DEFENDED', 'passesDefended'),
}
CAREER_BENCH = {'QB': ('passingYards', 30000), 'RB': ('rushingYards', 7000), 'FB': ('rushingYards', 7000),
                'WR': ('receivingYards', 7000), 'TE': ('receivingYards', 5000), 'DE': ('sacks', 60), 'DT': ('sacks', 45),
                'LB': ('totalTackles', 700), 'OLB': ('sacks', 55), 'ILB': ('totalTackles', 700), 'MLB': ('totalTackles', 700),
                'EDGE': ('sacks', 60), 'CB': ('interceptions', 22), 'S': ('interceptions', 20), 'FS': ('interceptions', 20), 'SS': ('interceptions', 20), 'DB': ('interceptions', 20)}
SHOW = {   # what each kind of player shows, from his ESPN overview ('names')
    'QB': [('passingYards', 'PASS YARDS'), ('passingTouchdowns', 'TOUCHDOWNS'), ('interceptions', 'INTERCEPTIONS'), ('completionPct', 'COMPLETION %'), ('QBRating', 'PASSER RATING')],
    'RB': [('rushingYards', 'RUSH YARDS'), ('rushingTouchdowns', 'RUSH TD'), ('yardsPerRushAttempt', 'YARDS / CARRY'), ('receptions', 'CATCHES'), ('receivingYards', 'REC YARDS')],
    'REC': [('receptions', 'CATCHES'), ('receivingYards', 'REC YARDS'), ('receivingTouchdowns', 'TOUCHDOWNS'), ('yardsPerReception', 'YARDS / CATCH'), ('longReception', 'LONGEST')],
    'DEF': [('totalTackles', 'TACKLES'), ('sacks', 'SACKS'), ('interceptions', 'INTERCEPTIONS'), ('fumblesForced', 'FORCED FUMBLES'), ('passesDefended', 'PASSES DEFENDED')],
}
LOWER_BETTER = {'interceptions_QB'}


def group_of(pos):
    if pos == 'QB': return 'QB'
    if pos in ('RB', 'FB'): return 'RB'
    if pos in ('WR', 'TE'): return 'REC'
    return 'DEF'


def nfl_season():
    return NOW.year if NOW.month >= 8 else NOW.year - 1


def ref_id(x, what):
    m = re.search(r'/%s/(\d+)' % what, (x or {}).get('$ref') or '')
    return m.group(1) if m else ''


def nfl_leaders(season):
    """athlete id -> {team id, ranks {category: league rank}} for the top 60 in each counting stat"""
    d = fetch(CORE + 'football/leagues/nfl/seasons/%d/types/2/leaders?limit=60' % season) or {}
    out = {}
    for c in d.get('categories') or []:
        nm = c.get('name')
        if nm not in NFL_CATS: continue
        for r, x in enumerate(c.get('leaders') or []):
            aid, tid = ref_id(x.get('athlete'), 'athletes'), ref_id(x.get('team'), 'teams')
            if not aid: continue
            e = out.setdefault(aid, {'tid': tid, 'ranks': {}})
            e['ranks'][nm] = r + 1
    log('leaders: %d players ranked' % len(out))
    return out


def star_score(ranks):
    pts = sorted([NFL_CATS[c][0] * max(0, 61 - r) / 60.0 for c, r in ranks.items()], reverse=True)
    return (pts[0] + 0.3 * sum(pts[1:3])) if pts else 0


def overview(aid):
    ov = fetch(WEB + 'football/nfl/athletes/%s/overview' % aid) or {}
    st = ov.get('statistics') or {}
    names = st.get('names') or []
    splits = {s.get('displayName'): s.get('stats') or [] for s in st.get('splits') or []}
    def pick(split):
        v = splits.get(split) or []
        return {names[i]: v[i] for i in range(min(len(names), len(v)))}
    return pick('Regular Season'), pick('Career'), pick('Last 5 Games')


def athlete(aid):
    a = (fetch(WEB + 'football/nfl/athletes/%s' % aid) or {}).get('athlete') or {}
    t = a.get('team') or {}
    exp = a.get('experience') or {}
    return {'id': str(aid), 'name': a.get('displayName') or '', 'pos': (a.get('position') or {}).get('abbreviation') or '',
            'jersey': a.get('jersey') or '', 'team': t.get('abbreviation') or '', 'teamName': t.get('displayName') or '',
            'teamNick': t.get('name') or t.get('shortDisplayName') or '', 'color': t.get('color') or '', 'alt': t.get('alternateColor') or '',
            'years': (exp.get('years') if isinstance(exp, dict) else 0) or max(0, int((re.findall(r'\d+', a.get('displayExperience') or '') or [1])[0]) - 1), 'age': a.get('age'),
            'head': ((a.get('headshot') or {}).get('href')) or 'https://a.espncdn.com/i/headshots/nfl/players/full/%s.png' % aid}


def num(v):
    m = re.search(r'-?\d+(?:\.\d+)?', str(v or '').replace(',', ''))
    return float(m.group(0)) if m else 0.0


def known_score(p, career):
    b = CAREER_BENCH.get(p['pos'])
    c = min(1.0, num(career.get(b[0])) / b[1]) if b else 0
    return 0.55 * c + 0.2 * min(1.0, (p.get('years') or 0) / 10.0)


def nfl_games(season):
    sb = fetch(ESPN + 'football/nfl/scoreboard') or {}
    out = []
    for e in sb.get('events') or []:
        c = (e.get('competitions') or [{}])[0]
        st = ((e.get('status') or {}).get('type') or {}).get('state')
        t = datetime.datetime.fromisoformat(e['date'].replace('Z', '+00:00'))
        if st != 'pre' or t > NOW + datetime.timedelta(days=8): continue
        teams = {}
        for cp in c.get('competitors') or []:
            tm = cp.get('team') or {}
            teams[cp.get('homeAway')] = {'id': str(tm.get('id')), 'ab': tm.get('abbreviation'), 'name': tm.get('displayName'), 'nick': tm.get('name') or tm.get('shortDisplayName'), 'color': tm.get('color'), 'alt': tm.get('alternateColor')}
        out.append({'id': str(e['id']), 'date': e['date'], 'name': e.get('shortName'), 'teams': teams})
    return out


def team_candidates(tid, leaders, season):
    cands = {aid: x for aid, x in leaders.items() if x['tid'] == tid}
    # the team's own leaders, in case nobody made the league lists
    d = fetch(CORE + 'football/leagues/nfl/seasons/%d/types/2/teams/%s/leaders' % (season, tid)) or {}
    for c in d.get('categories') or []:
        if c.get('name') not in NFL_CATS: continue
        for x in (c.get('leaders') or [])[:1]:
            aid = ref_id(x.get('athlete'), 'athletes')
            if aid and aid not in cands: cands[aid] = {'tid': tid, 'ranks': {}}
    return cands


ROSTERS = {}
OUT_STATUS = re.compile(r'injured reserve|^out$|suspend|physically unable|non-football|reserve', re.I)


def roster(tid):
    """The team's current roster from ESPN: {athlete id: injury / roster status ('' when healthy)}. None if it can't be read."""
    if tid in ROSTERS: return ROSTERS[tid]
    d = fetch(ESPN + 'football/nfl/teams/%s/roster' % tid) or {}
    out = {}
    for grp in d.get('athletes') or []:
        for a in grp.get('items') or []:
            inj = ' '.join(str(i.get('status') or '') for i in (a.get('injuries') or []))
            st = (a.get('status') or {}).get('name') or ''
            out[str(a.get('id'))] = (inj + ' ' + ('' if st.lower() == 'active' else st)).strip()
    ROSTERS[tid] = out if out else None
    return ROSTERS[tid]


def pick_star(tid, ab, leaders, cache, season):
    cands = team_candidates(tid, leaders, season)
    ro = roster(tid)
    if ro is not None:                                       # season leaders include players who've been cut, traded or hurt
        for aid in list(cands):                              # (Aaron Rodgers, cut by the Steelers in Nov 2026): only players on the
            if aid not in ro:                                # roster now, and not out for the game
                log('   %-3s %s: not on the roster now, skipped' % (ab, aid)); cands.pop(aid)
            elif OUT_STATUS.search(ro[aid]):
                log('   %-3s %s: %s, skipped' % (ab, aid, ro[aid])); cands.pop(aid)
    allsc = sorted(((star_score(x['ranks']), aid) for aid, x in cands.items()), reverse=True)
    isqb = lambda x: any(c.startswith('passing') for c in cands[x[1]]['ranks'])
    scored = allsc[:6] + ([] if any(isqb(x) for x in allsc[:6]) else [x for x in allsc[6:] if isqb(x)][:1])   # (+ the QB, even after missed games)
    best, ranked = None, []
    for s, aid in scored:
        if aid not in cache:
            p = athlete(aid)
            season_st, career, last5 = overview(aid)
            cache[aid] = (p, season_st, career, last5)
        p, season_st, career, last5 = cache[aid]
        k = known_score(p, career)
        tot = s + k
        log('   %-3s %-24s %-4s star %.2f known %.2f = %.2f' % (ab, p['name'], p['pos'], s, k, tot))
        ranked.append((tot, aid, s, k))
        if not best or tot > best[0]: best = (tot, aid, s, k)
    if not best: return None
    def out(b):
        p, season_st, career, last5 = cache[b[1]]
        return dict(p, score=round(b[0], 2), star=round(b[2], 2), known=round(b[3], 2), ranks=cands[b[1]]['ranks'], season=season_st, last5=last5, career=career)
    ranked.sort(reverse=True)
    top = out(best)
    qb = [b for b in ranked[:3] if cache[b[1]][0].get('pos') == 'QB']     # the team's QB, if he's one of its top three
    top['qb3'] = out(qb[0]) if qb else None
    return top


def stat_rows(a, b):
    ga, gb = group_of(a['pos']), group_of(b['pos'])
    def rank_txt(p, stat):
        for c, (w, lab, ov) in NFL_CATS.items():
            if ov == stat and c in p['ranks'] and p['ranks'][c] <= 10: return ordinal(p['ranks'][c]) + ' IN NFL'
        return ''
    rows = []
    if ga == gb:
        for stat, lab in SHOW[ga]:
            va, vb = a['season'].get(stat, '–'), b['season'].get(stat, '–')
            lower = stat == 'interceptions' and ga == 'QB'
            win = ''
            if num(va) != num(vb): win = 'a' if (num(va) < num(vb)) == lower else 'b'
            rows.append({'k': lab, 'a': va, 'b': vb, 'ra': rank_txt(a, stat), 'rb': rank_txt(b, stat), 'win': win})
    else:
        A, B = SHOW[ga], SHOW[gb]
        for i in range(max(len(A), len(B))):
            r = {'k': '', 'win': ''}
            if i < len(A): r.update({'ka': A[i][1], 'a': a['season'].get(A[i][0], '–'), 'ra': rank_txt(a, A[i][0])})
            if i < len(B): r.update({'kb': B[i][1], 'b': b['season'].get(B[i][0], '–'), 'rb': rank_txt(b, B[i][0])})
            rows.append(r)
    return rows


def kind_of(a, b):
    ga, gb = group_of(a['pos']), group_of(b['pos'])
    nm = {'QB': 'QB', 'RB': 'RUNNING BACK', 'REC': 'RECEIVER', 'DEF': 'DEFENSE'}
    def lab(p, g):
        if g == 'DEF':
            if 'sacks' in p['ranks'] or p['pos'] in ('DE', 'DT', 'EDGE', 'OLB'): return 'PASS RUSHER'
            if p['pos'] in ('CB', 'S', 'FS', 'SS', 'DB'): return 'DEFENSIVE BACK'
            return 'LINEBACKER' if 'LB' in p['pos'] else 'DEFENDER'
        return nm[g]
    return lab(a, ga) + ' VS ' + lab(b, gb)


def note_for(a, b):
    out = []
    for p in (a, b):
        if not p['ranks']: continue
        c, r = min(p['ranks'].items(), key=lambda x: x[1])
        lab = NFL_CATS[c][1].lower().replace('pass td', 'passing touchdowns').replace('rush td', 'rushing touchdowns').replace('rec td', 'receiving touchdowns').replace('rec yards', 'receiving yards').replace('rush yards', 'rushing yards').replace('pass yards', 'passing yards')
        val = p['season'].get(NFL_CATS[c][2], '')
        last = split_name(p['name'])[1]
        if r == 1: out.append('%s leads the NFL in %s (%s).' % (last, lab, val))
        elif r <= 10: out.append('%s is %s in the NFL in %s (%s).' % (last, ordinal(r).lower(), lab, val))
    if not out:
        for p in (a, b):
            if (p.get('years') or 0) >= 8: out.append('%s is in his %s season.' % (split_name(p['name'])[1], ordinal(p['years']).lower())); break
    return ' '.join(out[:2])


# ------------------------------------------------------------------ fights
def ufc_events():
    sb = fetch(ESPN + 'mma/ufc/scoreboard') or {}
    out = []
    for ev in sb.get('events') or []:
        t = datetime.datetime.fromisoformat(ev['date'].replace('Z', '+00:00'))
        if t < NOW - datetime.timedelta(hours=12) or t > NOW + datetime.timedelta(days=8): continue
        comps = ev.get('competitions') or []
        if not comps: continue
        # the main event is the last bout on the card; a title fight just before it counts too
        if any(c.get('matchNumber') for c in comps): order = sorted(comps, key=lambda c: c.get('matchNumber') or 99)   # 1 = the main event
        else: order = list(reversed(comps))                                                                     # else the last bout listed
        bouts = [order[0]]
        if len(order) > 1 and re.search(r'\btitle (fight|bout)\b|championship', json.dumps(order[1]), re.I): bouts.append(order[1])
        for i, c in enumerate(bouts):
            cps = c.get('competitors') or []
            if len(cps) < 2: continue
            F = [ufc_fighter(cp.get('id') or (cp.get('athlete') or {}).get('id')) for cp in cps[:2]]
            if not all(F): continue
            wc = ((c.get('type') or {}).get('text') or (c.get('type') or {}).get('abbreviation') or F[0].get('wclass') or '')
            rounds = ((c.get('format') or {}).get('regulation') or {}).get('periods') or (5 if i == 0 else 3)
            fe = fight_entry('UFC', ev.get('name'), c.get('date') or ev['date'], F[0], F[1], wc, rounds, 'MAIN EVENT' if i == 0 else 'CO-MAIN EVENT', str(ev.get('id')))
            fe['tv'] = ' / '.join(dict.fromkeys(n for b in (c.get('broadcasts') or []) if str((b.get('market') or {}).get('type') if isinstance(b.get('market'), dict) else b.get('market') or 'national').lower() == 'national' for n in (b.get('names') or [])).keys())
            out.append(fe)
    return out


def ufc_fighter(aid):
    a = fetch(CORE + 'mma/athletes/%s' % aid)
    if not a: return None
    rec = {}
    r = a.get('records')
    if isinstance(r, dict) and r.get('$ref'):
        items = (fetch(r['$ref'].replace('http:', 'https:')) or {}).get('items') or []
        if items:
            rec = {'summary': items[0].get('summary') or ''}
            for s in items[0].get('stats') or []: rec[s.get('name')] = s.get('displayValue')
    first, last = a.get('firstName') or split_name(a.get('displayName', ''))[0], a.get('lastName') or split_name(a.get('displayName', ''))[1]
    u = ufc_com(a.get('displayName') or '')
    if u.get('byKO') and not rec.get('tkos'): rec['tkos'] = u['byKO']
    if u.get('bySUB') and not rec.get('submissions'): rec['submissions'] = u['bySUB']
    return {'id': str(aid), 'name': a.get('displayName'), 'first': first, 'last': last, 'nick': a.get('nickname') or '',
            'slpm': u.get('slpm', ''), 'strdef': u.get('strdef', ''), 'tdavg': u.get('tdavg', ''), 'tddef': u.get('tddef', ''), 'aft': u.get('aft', ''),
            'country': a.get('citizenship') or '', 'height': a.get('displayHeight') or '', 'reach': a.get('displayReach') or '',
            'age': a.get('age'), 'stance': ((a.get('stance') or {}).get('text') or ''), 'wclass': ((a.get('weightClass') or {}).get('text') or ''),
            'record': rec.get('summary', ''), 'ko': rec.get('tkos', ''), 'sub': rec.get('submissions', ''), 'titleWins': rec.get('titleWins', ''),
            'photo': {'kind': 'stand', 'left': 'https://a.espncdn.com/i/headshots/mma/players/stance/left/%s.png' % aid,
                      'right': 'https://a.espncdn.com/i/headshots/mma/players/stance/right/%s.png' % aid, 'ufc': u.get('img', ''), 'credit': ''}}


def ufc_com(name):
    """UFC.com's fighter page: striking / grappling numbers, wins by method, the fight-week full-body photo"""
    slug = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
    try:
        t = urllib.request.urlopen(urllib.request.Request('https://www.ufc.com/athlete/' + slug, headers={'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}), timeout=30).read().decode('utf-8', 'replace')
    except Exception:
        return {}
    st = {html.unescape(b).strip(): a.strip() for a, b in re.findall(r'class="c-stat-compare__number">\s*([^<]*?)\s*(?:<[^>]*>[^<]*</[^>]*>)?\s*</div>\s*<div class="c-stat-compare__label">\s*([^<]*)<', t)}
    by = {html.unescape(a).strip(): b.strip() for a, b in re.findall(r'class="c-stat-3bar__label">\s*([^<]*)</[^>]+>\s*<[^>]*class="c-stat-3bar__value">\s*([^<]*)<', t)}
    img = (re.findall(r'https://[^"\' ]+athlete_bio_full_body[^"\' ]+', t) or [''])[0]
    return {'slpm': st.get('Sig. Str. Landed', ''), 'sapm': st.get('Sig. Str. Absorbed', ''), 'tdavg': st.get('Takedown avg', ''),
            'strdef': (st.get('Sig. Str. Defense') + '%') if st.get('Sig. Str. Defense') else '', 'tddef': (st.get('Takedown Defense') + '%') if st.get('Takedown Defense') else '',
            'kdavg': st.get('Knockdown Avg', ''), 'aft': st.get('Average fight time', ''),
            'byKO': by.get('KO/TKO', '').split(' ')[0], 'bySUB': by.get('SUB', '').split(' ')[0], 'byDEC': by.get('DEC', '').split(' ')[0], 'img': img.replace('&amp;', '&')}


def fight_entry(promo, event, date, A, B, wclass, rounds, billing, eid):
    def h(v):
        m = re.match(r"(\d+)'\s*(\d+)", v or '')
        return int(m.group(1)) * 12 + int(m.group(2)) if m else 0
    rows = []
    def add(k, va, vb, better=None):
        if not va and not vb: return
        win = ''
        if better and num(va) != num(vb) and va and vb: win = 'a' if (num(va) > num(vb)) == (better == 'high') else 'b'
        rows.append({'k': k, 'a': va or '–', 'b': vb or '–', 'win': win})
    add('RECORD', A.get('record'), B.get('record'))
    if promo != 'WWE':
        add('KO / TKO WINS', A.get('ko'), B.get('ko'), 'high')
        if promo == 'UFC': add('SUBMISSION WINS', A.get('sub'), B.get('sub'), 'high')
    add('HEIGHT', A.get('height'), B.get('height'))
    if h(A.get('height')) and h(B.get('height')) and h(A.get('height')) != h(B.get('height')): rows[-1]['win'] = 'a' if h(A['height']) > h(B['height']) else 'b'
    add('WEIGHT' if promo == 'WWE' else 'REACH', A.get('weight' if promo == 'WWE' else 'reach'), B.get('weight' if promo == 'WWE' else 'reach'), 'high')
    if promo == 'UFC':
        add('STRIKES LANDED / MIN', A.get('slpm'), B.get('slpm'), 'high')
        add('STRIKING DEFENSE', A.get('strdef'), B.get('strdef'), 'high')
        add('TAKEDOWNS / 15 MIN', A.get('tdavg'), B.get('tdavg'), 'high')
    add('AGE', str(A.get('age') or ''), str(B.get('age') or ''))
    add('STANCE' if promo != 'WWE' else 'FROM', A.get('stance' if promo != 'WWE' else 'from'), B.get('stance' if promo != 'WWE' else 'from'))
    if promo == 'WWE': add('IN WWE SINCE', A.get('debut'), B.get('debut'))
    note = ''
    ra, rb = num(A.get('reach')), num(B.get('reach'))
    if promo != 'WWE' and ra and rb and abs(ra - rb) >= 2:
        big, small = (A, B) if ra > rb else (B, A)
        note = '%s has %d inches of reach on %s.' % (big['last'], int(abs(ra - rb)), small['last'])
    ka, kb = num(A.get('ko')), num(B.get('ko'))
    wa = num((A.get('record') or '0').split('-')[0])
    if ka and wa: note += (' ' if note else '') + '%d of %s’s %d wins are knockouts.' % (ka, A['last'], wa)
    if promo == 'WWE' and A.get('title'): note = A['title']
    return {'promo': promo, 'event': event, 'eid': eid, 'date': date, 'billing': billing, 'wclass': wclass, 'rounds': rounds, 'a': A, 'b': B, 'rows': rows, 'note': note.strip()}


def wiki_infobox(title):
    d = fetch(WIKI + 'action=parse&prop=wikitext&redirects=1&page=' + urllib.parse.quote(title))
    wt = (((d or {}).get('parse') or {}).get('wikitext') or {}).get('*') or ''
    box = {}
    for m in re.finditer(r'\n\s*\|\s*([a-z_ ]+?)\s*=\s*(.*)', wt[:20000]):
        k = m.group(1).strip()
        if k not in box: box[k] = m.group(2).strip()
    return box, wt


def wclean(v):
    v = re.sub(r'<ref[^>]*/>|<ref[^>]*>.*?</ref>|<!--.*?-->', '', v or '')
    v = re.sub(r'\{\{(?:convert|cvt)\|([\d.]+)\|(ft|in|lb|kg|cm|m)\|?([\d.]*)\|?(in)?[^}]*\}\}', lambda m: m.group(1) + ' ' + m.group(2) + ((' ' + m.group(3) + ' in') if m.group(3) else ''), v)
    v = re.sub(r'\{\{(?:birth date and age|birth date)\|(\d{4})\|.*?\}\}', r'\1', v, flags=re.I)
    v = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]+)\]\]', r'\1', v)
    v = re.sub(r'\{\{[^{}]*\}\}', '', v)
    v = re.sub(r"'''?|<br\s*/?>.*|<[^>]+>", '', v)
    return re.sub(r'\s+', ' ', v).strip(' ,;')


def ft_in(v):
    m = re.search(r'(\d)\s*ft\s*(\d+)', v or '') or re.search(r"(\d)\s*'\s*(\d+)", v or '')
    return "%s'%s\"" % (m.group(1), m.group(2)) if m else ''


def fighter_from_wiki(name, kind):
    title = wiki_title(name, 'boxer' if kind == 'BOX' else 'professional wrestler')
    if not title: return None
    box, wt = wiki_infobox(title)
    first, last = split_name(name)
    by = re.search(r'birth date[^|]*\|(\d{4})', wt[:6000], re.I)
    age = (NOW.year - int(by.group(1))) if by else ''
    f = {'id': 'wiki:' + title, 'name': name, 'first': first, 'last': last, 'wiki': title, 'age': age, 'nick': wclean(box.get('nickname', '')).split(',')[0][:40]}
    if kind == 'BOX':
        w, l, d, ko = (wclean(box.get(k, '')) for k in ('wins', 'losses', 'draws', 'KO'))
        f.update({'record': '%s-%s-%s' % (w or 0, l or 0, d or 0) if w else '', 'ko': ko, 'height': ft_in(wclean(box.get('height', ''))),
                  'reach': (re.search(r'(\d+(?:\.\d+)?)\s*in', wclean(box.get('reach', ''))) or [None, ''])[1] + ('"' if box.get('reach') else ''),
                  'stance': wclean(box.get('stance', '')).capitalize(), 'country': wclean(box.get('nationality', '')) or wclean(box.get('nationality2', ''))})
    else:
        f.update({'height': ft_in(wclean(box.get('billed_height', '') or box.get('height', ''))),
                  'weight': (re.search(r'(\d{3})\s*lb', wclean(box.get('billed_weight', '') or box.get('weight', ''))) or [None, ''])[1] + (' lb' if box.get('billed_weight') or box.get('weight') else ''),
                  'from': wclean(box.get('billed_from', ''))[:40], 'debut': (re.search(r'(\d{4})', wclean(box.get('debut', ''))) or [None, ''])[1]})
    return f


def boxing_events():
    out, seen = [], set()
    for d in range(0, 8):
        day = (NOW + datetime.timedelta(days=d)).strftime('%Y-%m-%d')
        evs = (tsdb('eventsday.php?d=%s&s=Boxing' % day).get('events') or [])
        for ev in evs:
            title = re.sub(r'^\s*boxing\s*[:\-]\s*', '', ev.get('strEvent') or '', flags=re.I)
            m = re.split(r'\s+vs\.?\s+', title, flags=re.I)
            if len(m) < 2 or ev.get('idEvent') in seen: continue
            seen.add(ev.get('idEvent'))
            A, B = fighter_from_wiki(m[0].strip(), 'BOX'), fighter_from_wiki(re.sub(r'\(.*?\)', '', m[1]).strip(), 'BOX')
            if not A or not B: continue
            ts = ev.get('strTimestamp') or ((ev.get('dateEvent') or day) + 'T' + (ev.get('strTime') or '20:00:00'))
            fe = fight_entry('BOXING', title, ts if re.search(r'Z|[+-]\d\d:?\d\d$', ts) else ts + 'Z', A, B, '', '', 'MAIN EVENT', 'box' + str(ev.get('idEvent')))
            fe['tv'] = fight_tv(' '.join(str(ev.get(k) or '') for k in ('strDescriptionEN', 'strEvent', 'strLeague', 'strTVStation')))
            out.append(fe)
    return out


FIGHT_TV = [(r'\bDAZN\b', 'DAZN'), (r'prime video|amazon prime', 'Prime Video'), (r'\bnetflix\b', 'Netflix'), (r'paramount\s*\+|paramount plus', 'Paramount+'),
            (r'\bESPN\s*\+|espn plus', 'ESPN+'), (r'\bpeacock\b', 'Peacock'), (r'\bHBO\b', 'HBO Max'), (r'\bshowtime\b', 'Showtime'), (r'\bfox (sports|ppv)\b', 'FOX'),
            (r'\bESPN\b(?!\s*\+)', 'ESPN'), (r'\bTNT\b', 'TNT'), (r'pay.?per.?view|\bPPV\b', 'Pay-per-view')]
def fight_tv(text):
    out = [n for rx, n in FIGHT_TV if re.search(rx, text or '', re.I)]
    return ' / '.join(list(dict.fromkeys(out))[:2])


WWE_WEEKLY = re.compile(r'^(monday night raw|raw|friday night smackdown|smackdown|nxt|wwe nxt|main event|speed|level up|nxt level up|evolve)$', re.I)
def wwe_events():
    out, seen = [], set()
    for d in range(0, 8):
        day = (NOW + datetime.timedelta(days=d)).strftime('%Y-%m-%d')
        for ev in (tsdb('eventsday.php?d=%s&s=Fighting' % day).get('events') or []):
            nm = ev.get('strEvent') or ''
            if not re.search(r'\bwwe\b', (ev.get('strLeague') or '') + ' ' + nm, re.I) or ev.get('idEvent') in seen: continue
            show = re.sub(r'^\s*wwe\s*[:\-]?\s*', '', nm, flags=re.I).strip()
            show = re.sub(r'\s*[\-:#]?\s*(\d{1,2}[/.\-]\d{1,2}([/.\-]\d{2,4})?|\d{4}-\d{2}-\d{2})\s*$', '', show)
            if not show or WWE_WEEKLY.match(show): continue
            seen.add(ev.get('idEvent'))
            out += wwe_card(show, ev, day)
    return out


def wwe_card(show, ev, day):
    title = wiki_title(show + ' ' + day[:4], 'WWE event') or wiki_title(show, 'WWE event')
    if not title: return []
    box, wt = wiki_infobox(title)
    P = {}
    for m in re.finditer(r'\n\s*\|\s*(match|stip)(\d+)\s*=([^\n]*)', wt):
        P[m.group(1) + m.group(2)] = m.group(3)
    n = sorted({int(k[5:]) for k in P if k.startswith('match')})
    picks = []
    for k in reversed(n):                                  # the main event is the last match; title matches too (up to 3)
        st = wclean(P.get('stip%d' % k, ''))
        if k == n[-1] or re.search(r'championship|title', st, re.I): picks.append((k, st))
        if len(picks) >= 3: break
    out = []
    ts = ev.get('strTimestamp') or ((ev.get('dateEvent') or day) + 'T' + (ev.get('strTime') or '23:00:00'))
    for k, st in picks:
        raw = P.get('match%d' % k, '')
        names = re.findall(r'\[\[(?:([^|\]]+)\|)?([^\]]+)\]\]', raw)
        if not re.search(r'\bvs\.?\b', wclean(raw)) or len(names) != 2: continue      # singles matches only (and not decided yet)
        F = [fighter_from_wiki(nm1 or nm2, 'WWE') for nm1, nm2 in names]
        if not all(F): continue
        for f, (nm1, nm2) in zip(F, names): f['name'] = nm2 or nm1; f['first'], f['last'] = split_name(f['name'])
        F[0]['title'] = st if re.search(r'championship|title', st, re.I) else ''
        e = fight_entry('WWE', show, ts if re.search(r'Z|[+-]\d\d:?\d\d$', ts) else ts + 'Z', F[0], F[1], st, '', 'MAIN EVENT' if k == n[-1] else 'TITLE MATCH', 'wwe' + str(ev.get('idEvent')) + '-' + str(k))
        e['note'] = st if st else e['note']
        e['tv'] = 'Peacock' if re.search(r'saturday night', show, re.I) else ('' if re.search(r'\bnxt\b', show, re.I) else 'ESPN')
        out.append(e)
    return out


def wiki_title(name, hint):
    d = fetch(WIKI + 'action=query&list=search&srlimit=5&srsearch=' + urllib.parse.quote('%s %s' % (name, hint))) or {}
    last = split_name(name)[1].lower().rstrip('.')
    for r in (d.get('query') or {}).get('search') or []:
        t = r.get('title') or ''
        if last.split()[0] in t.lower() and not t.lower().startswith('list of'): return t
    return None


# ------------------------------------------------------------------ photos
_models = {}
def models():
    if not _models:
        import torch, open_clip
        from ultralytics import YOLO
        m, _, pre = open_clip.create_model_and_transforms('ViT-B-32', pretrained='laion2b_s34b_b79k')
        _models.update(torch=torch, clip=m.eval(), pre=pre, tok=open_clip.get_tokenizer('ViT-B-32'), yolo=YOLO('yolo11n-seg.pt'))
        from rembg import new_session
        _models['rembg'] = new_session('u2net_human_seg')
        from rapidocr_onnxruntime import RapidOCR
        _models['ocr'] = RapidOCR()
    return _models


PROMPTS = {
    'NFL': (['a full-body photo of an American football player in uniform standing on the field',
             'an American football player in uniform during a game', 'a football player in uniform and helmet on the sideline'],
            ['a person speaking into a microphone in an interview', 'a man wearing a suit and tie', 'a press conference at a podium',
             'a close-up portrait of a face', 'a person in casual clothes', 'a group of several people posing together', 'fans in the stands', 'a person holding a trophy at a ceremony',
             'a baseball or softball player in a baseball jersey', 'a soldier or honor guard in military uniform', 'a cheerleader or band member']),
    'BOX': (['a boxer in boxing trunks and gloves in the ring', 'a shirtless boxer with gloves posing', 'a boxer fighting in a boxing match'],
            ['a person speaking into a microphone in an interview', 'a man wearing a suit and tie', 'a press conference at a podium',
             'a close-up portrait of a face', 'a person in casual clothes', 'a group of several people posing together']),
    'WWE': (['a professional wrestler in wrestling attire in the ring', 'a pro wrestler in ring gear posing at a wrestling event', 'a shirtless professional wrestler wearing wrestling trunks'],
            ['a person speaking into a microphone in an interview', 'a man wearing a suit and tie', 'a person in a t-shirt and street clothes',
             'a close-up portrait of a face', 'a press conference', 'a group of several people posing together', 'a person at a red carpet event']),
}


def commons_files(name, hint):
    title = wiki_title(name, hint)
    cat = None
    if title:
        d = fetch(WIKI + 'action=query&prop=pageprops&ppprop=wikibase_item&redirects=1&titles=' + urllib.parse.quote(title)) or {}
        for p in ((d.get('query') or {}).get('pages') or {}).values():
            q = (p.get('pageprops') or {}).get('wikibase_item')
            if q:
                w = fetch(WIKIDATA + 'action=wbgetentities&props=claims&ids=' + q) or {}
                cl = ((w.get('entities') or {}).get(q) or {}).get('claims') or {}
                for c in cl.get('P373') or []:
                    cat = ((c.get('mainsnak') or {}).get('datavalue') or {}).get('value')
    files, cats = [], (['Category:' + cat] if cat else [])
    for depth in range(2):
        nxt = []
        for c in cats[:8]:
            d = fetch(COMMONS + 'action=query&list=categorymembers&cmtype=file|subcat&cmlimit=300&cmtitle=' + urllib.parse.quote(c)) or {}
            for m in (d.get('query') or {}).get('categorymembers') or []:
                t = m.get('title') or ''
                if t.startswith('File:'): files.append(t)
                elif t.startswith('Category:') and depth == 0 and not re.search(r'signature|logo|card|draw|art', t, re.I): nxt.append(t)
        # the most recent sub-folders first ("... in 2025")
        cats = sorted(nxt, key=lambda t: -int((re.findall(r'(20\d\d)', t) or ['0'])[-1]))
    if not files:                                         # no folder: a plain search
        d = fetch(COMMONS + 'action=query&list=search&srnamespace=6&srlimit=40&srsearch=' + urllib.parse.quote(name)) or {}
        files = [r['title'] for r in (d.get('query') or {}).get('search') or []]
    files = [f for f in dict.fromkeys(files) if re.search(r'\.(jpe?g|png)$', f, re.I)]
    info = []
    for i in range(0, min(len(files), 250), 50):
        d = fetch(COMMONS + 'action=query&prop=imageinfo&iiprop=url|size|extmetadata|timestamp&iiurlwidth=900&titles=' + urllib.parse.quote('|'.join(files[i:i + 50]))) or {}
        for p in ((d.get('query') or {}).get('pages') or {}).values():
            ii = (p.get('imageinfo') or [{}])[0]
            em = ii.get('extmetadata') or {}
            lic = (em.get('LicenseShortName') or {}).get('value') or ''
            if not OK_LICENSE.search(lic) or (ii.get('width') or 0) < 500: continue
            dt = (em.get('DateTimeOriginal') or {}).get('value') or ii.get('timestamp') or ''
            yr = int((re.findall(r'(19\d\d|20\d\d)', dt) or ['0'])[0])
            info.append({'file': p.get('title'), 'thumb': ii.get('thumburl') or ii.get('url'), 'w': ii.get('width'), 'h': ii.get('height'), 'year': yr,
                         'license': lic, 'artist': clean_html((em.get('Artist') or {}).get('value'))[:80], 'page': ii.get('descriptionurl'),
                         'text': (p.get('title') or '') + ' ' + clean_html((em.get('ImageDescription') or {}).get('value'))[:600] + ' ' + clean_html((em.get('ObjectName') or {}).get('value')) + ' ' + ((em.get('Categories') or {}).get('value') or '')})
    return info


def best_photo(name, kind, team='', nick='', jersey=''):
    """The best freely licensed photo of this person standing, in uniform / ring gear. Rules:
       - it must be him: his last name in the file's name, description or categories, and (football) no other
         jersey number readable on the main person; his own number earns a bonus
       - football: his current team named on the file, unless it's from this season or last and shows his number
       - standing: the main person at least 1.5x as tall as wide, filling most of the frame's height, nobody else
         about as big (interviews, group shots and close-ups fail)
       - the image model must call it a uniform / ring-gear photo, not an interview, a suit or street clothes"""
    import numpy as np
    from PIL import Image
    M = models()
    hint = {'NFL': 'American football', 'BOX': 'boxer', 'WWE': 'professional wrestler'}[kind]
    files = commons_files(name, hint)
    last = split_name(name)[1].lower().rstrip('.')
    last_key = re.sub(r'\s+(jr|sr|ii|iii|iv)\.?$', '', last)
    files = [f for f in files if last_key in f['text'].lower() and not NOT_GAME.search(f['text'])]
    files.sort(key=lambda f: (-f['year'], -(f['h'] / float(f['w'] or 1))))
    files = [f for f in files if f['year'] >= NOW.year - (4 if kind == 'NFL' else 8)][:30]
    log('     %s: %d candidate photos' % (name, len(files)))
    if not files: return None
    pos, neg = PROMPTS[kind]
    torch = M['torch']
    with torch.no_grad():
        tf = M['clip'].encode_text(M['tok'](pos + neg)); tf /= tf.norm(dim=-1, keepdim=True)
    best = None
    for f in files:
        team_ok = kind != 'NFL' or (nick and nick.lower() in f['text'].lower()) or (team and team.lower() in f['text'].lower())
        if kind == 'NFL' and not team_ok and f['year'] < NOW.year - 1: continue
        in_name = last_key in re.sub(r'^File:', '', f['file']).lower()
        b = fetch(f['thumb'], raw=True, timeout=60)
        if not b: continue
        try: im = Image.open(io.BytesIO(b)).convert('RGB')
        except Exception: continue
        with torch.no_grad():
            imf = M['clip'].encode_image(M['pre'](im).unsqueeze(0)); imf /= imf.norm(dim=-1, keepdim=True)
            pr = (100 * imf @ tf.T).softmax(dim=-1)[0].tolist()
        clip = sum(pr[:len(pos)])
        if clip < 0.6: continue
        r = M['yolo'](np.array(im), classes=[0], verbose=False)[0]
        if r.masks is None or not len(r.boxes): continue
        W, H = im.size
        cand = []
        for i, bx in enumerate(r.boxes.xyxy.tolist()):
            x0, y0, x1, y1 = bx
            area = (x1 - x0) * (y1 - y0) / (W * H)
            cx = abs((x0 + x1) / 2 / W - 0.5)
            cand.append((area * (1 - cx), i, bx))
        cand.sort(reverse=True)
        sc, idx, (x0, y0, x1, y1) = cand[0]
        tall = (y1 - y0) / max(1.0, (x1 - x0))
        if (y1 - y0) / H < 0.6 or tall < 1.5: continue            # not standing / not the main subject
        if any(c[0] > 0.3 * sc for c in cand[1:]): continue           # someone else about as big
        num_bonus = 0
        if kind == 'NFL' and jersey:
            try:
                ocr, _ = M['ocr'](np.array(im.crop((int(x0), int(y0), int(x1), int(y1)))))
            except Exception:
                ocr = None
            ch = max(1.0, y1 - y0)                                    # jersey-sized digits only (not a sleeve, a sign or a scoreboard)
            nums = {re.sub(r'\D', '', t[1]) for t in (ocr or []) if re.fullmatch(r'\s*\d{1,2}\s*', t[1] or '') and float(t[2] or 0) > 0.6
                    and (max(q[1] for q in t[0]) - min(q[1] for q in t[0])) > 0.07 * ch}
            if nums and str(int(jersey)) not in nums: continue        # another player's number
            if str(int(jersey)) in nums: num_bonus = 0.4
            if not team_ok and not num_bonus: continue               # not his team on file, and his number not seen
            if not in_name and not num_bonus: continue               # only mentioned in the description: his number must show
        s = clip + 0.25 * min(1.0, tall / 2.4) + 0.05 * (f['year'] - NOW.year + 4) + num_bonus
        if not best or s > best[0]: best = (s, f, im, r.masks.xy[idx], (x0, y0, x1, y1), tall, clip)
    if not best: return None
    s, f, im, mask, box, tall, clip = best
    from rembg import remove
    from PIL import ImageFilter, ImageDraw
    W, H = im.size
    m = Image.new('L', (W, H), 0)
    if len(mask) > 2: ImageDraw.Draw(m).polygon([tuple(map(float, pt)) for pt in mask], fill=255)
    m = m.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(4))
    cut = remove(im, session=M['rembg'])
    a = np.minimum(np.array(cut.split()[-1]), np.array(m))
    cut.putalpha(Image.fromarray(a))
    bb = cut.getbbox()
    if bb: cut = cut.crop(bb)
    if cut.height > 900: cut = cut.resize((int(cut.width * 900 / cut.height), 900), Image.LANCZOS)
    key = hashlib.md5(f['file'].encode()).hexdigest()[:10]
    fn = '%s-%s.png' % (re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-'), key)
    cut.save(os.path.join(IMG_DIR, fn), optimize=True)
    body = 'stand' if tall >= 1.9 and box[3] > 0.85 * H else 'cut'
    log('     -> %s  clip %.2f tall %.1f %s (%s, %s)' % (f['file'], clip, tall, body, f['license'], f['year']))
    return {'src': 'data/stars/' + fn, 'kind': body, 'credit': '%s photo: %s, %s (Wikimedia Commons)' % (split_name(name)[1], f['artist'] or 'unknown', f['license']),
            'page': f['page'], 'file': f['file'], 'score': round(s, 2), 'year': f['year']}


def photo_for(key, name, kind, cache, team='', fallback=None, nick='', jersey=''):
    c = cache.get(key)
    if c and c.get('v') != PHOTO_RULES: c = None                 # the photo rules changed: look again
    if c and (NOW - datetime.datetime.fromisoformat(c['at'])).days < PHOTO_DAYS and (not c.get('photo') or os.path.exists(os.path.join(ROOT, c['photo']['src']))):
        return c.get('photo') or fallback
    p = None
    if not os.environ.get('STARS_NO_PHOTOS'):
        try: p = best_photo(name, kind, team, nick, jersey)
        except Exception: traceback.print_exc()
    if c and c.get('photo') and not p: p = c['photo']            # keep the old one when nothing better turns up (same rules)
    cache[key] = {'at': NOW.isoformat(), 'name': name, 'photo': p, 'v': PHOTO_RULES}
    return p or fallback


# ------------------------------------------------------------------ main
def main():
    os.makedirs(IMG_DIR, exist_ok=True)
    try: cache = json.load(open(CACHE))
    except Exception: cache = {}
    out = {'updated': NOW.isoformat(), 'nfl': {}, 'fights': []}
    season = nfl_season()
    games = nfl_games(season)
    log('NFL: %d upcoming games' % len(games))
    if games:
        leaders = nfl_leaders(season)
        ac = {}
        for g in games:
            log(' ', g['name'])
            A = pick_star(g['teams']['away']['id'], g['teams']['away']['ab'], leaders, ac, season)
            B = pick_star(g['teams']['home']['id'], g['teams']['home']['ab'], leaders, ac, season)
            if not A or not B: continue
            marquee = min(A['score'], B['score']) >= MARQUEE         # (from each team's top star, before any QB swap)
            if A.get('qb3') and B.get('qb3') and not (A['pos'] == 'QB' and B['pos'] == 'QB'):
                log('   both QBs in their team\'s top three: QB vs QB')   # Dec 25, Jamie: Love vs Caleb, not Love vs Simmons
                A, B = A['qb3'], B['qb3']
            A.pop('qb3', None); B.pop('qb3', None)
            for p in (A, B):
                p['first'], p['last'] = split_name(p['name'])
                p['photo'] = photo_for('nfl:' + p['id'], p['name'], 'NFL', cache, p['teamName'], {'src': p['head'], 'kind': 'head', 'credit': ''}, p['teamNick'], p['jersey'])
                for k in ('career', 'last5'): p.pop(k, None)
            out['nfl'][g['id']] = {'date': g['date'], 'name': g['name'], 'marquee': marquee,
                                   'matchups': [{'kind': kind_of(A, B), 'a': A, 'b': B, 'rows': stat_rows(A, B), 'note': note_for(A, B)}]}
            log('   => %s (%.2f) vs %s (%.2f)%s' % (A['name'], A['score'], B['name'], B['score'], '  MARQUEE' if marquee else ''))
    for src in (ufc_events, boxing_events, wwe_events):
        try:
            for f in src():
                if f['promo'] != 'UFC':
                    kind = 'BOX' if f['promo'] == 'BOXING' else 'WWE'
                    for side in ('a', 'b'):
                        p = f[side]
                        p['photo'] = photo_for(kind.lower() + ':' + p['id'], p['name'], kind, cache)
                out['fights'].append(f)
                log('FIGHT %s %s: %s vs %s' % (f['promo'], f['event'], f['a']['name'], f['b']['name']))
        except Exception:
            traceback.print_exc()
    # photos nobody has used for 120 days go
    used = {json.dumps(out)}
    for fn in os.listdir(IMG_DIR):
        if fn.endswith('.png') and fn not in ''.join(used):
            keep = any(c.get('photo') and c['photo'].get('src', '').endswith(fn) and (NOW - datetime.datetime.fromisoformat(c['at'])).days < 120 for c in cache.values())
            if not keep: os.remove(os.path.join(IMG_DIR, fn))
    json.dump(cache, open(CACHE, 'w'), indent=1, sort_keys=True)
    json.dump(out, open(OUT, 'w'), indent=1)
    log('wrote %d games, %d fights' % (len(out['nfl']), len(out['fights'])))


if __name__ == '__main__':
    main()
