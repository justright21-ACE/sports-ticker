#!/usr/bin/env python3
"""(Dec 27, Jamie) Builds data/replay2005/ for the 2005 replay season (the White Sox's World Series year), shown while the
2027 season is locked out. Input: Retrosheet's 2005 event files (github.com/chadwickbureau/retrosheet, seasons/2005) run
through the Chadwick tools (github.com/chadwickbureau/chadwick: cwgame, cwevent, cwdaily). Run by hand, once:
    python3 tools/replay2005/build.py <retrosheet>/seasons/2005 <chadwick bin dir>
Output: one small file per 2005 date (games with inning line scores, winning/losing/save pitchers and starters; the
standings and league leaders as of that morning; the White Sox's leaders), plus index.json.

Retrosheet's notice (required, and shown on the screens): The information used here was obtained free of charge from and
is copyrighted by Retrosheet. Interested parties may contact Retrosheet at www.retrosheet.org."""
import csv, glob, io, json, os, subprocess, sys
from collections import defaultdict

SRC, BIN = sys.argv[1], sys.argv[2]
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'replay2005')
AB = {'ANA': 'LAA', 'CHA': 'CHW', 'CHN': 'CHC', 'NYA': 'NYY', 'NYN': 'NYM', 'KCA': 'KC', 'LAN': 'LAD', 'SDN': 'SD', 'SFN': 'SF',
      'SLN': 'STL', 'TBA': 'TB', 'FLO': 'MIA', 'WAS': 'WSH'}
NAME = {'LAA': 'Angels', 'CHW': 'White Sox', 'CHC': 'Cubs', 'NYY': 'Yankees', 'NYM': 'Mets', 'KC': 'Royals', 'LAD': 'Dodgers', 'SD': 'Padres',
        'SF': 'Giants', 'STL': 'Cardinals', 'TB': 'Devil Rays', 'MIA': 'Marlins', 'WSH': 'Nationals', 'ARI': 'Diamondbacks', 'ATL': 'Braves',
        'BAL': 'Orioles', 'BOS': 'Red Sox', 'CIN': 'Reds', 'CLE': 'Indians', 'COL': 'Rockies', 'DET': 'Tigers', 'HOU': 'Astros', 'MIL': 'Brewers',
        'MIN': 'Twins', 'OAK': 'Athletics', 'PHI': 'Phillies', 'PIT': 'Pirates', 'SEA': 'Mariners', 'TEX': 'Rangers', 'TOR': 'Blue Jays'}
CITY = {'LAA': 'Los Angeles', 'CHW': 'Chicago', 'CHC': 'Chicago', 'NYY': 'New York', 'NYM': 'New York', 'KC': 'Kansas City', 'LAD': 'Los Angeles',
        'SD': 'San Diego', 'SF': 'San Francisco', 'STL': 'St. Louis', 'TB': 'Tampa Bay', 'MIA': 'Florida', 'WSH': 'Washington', 'ARI': 'Arizona',
        'ATL': 'Atlanta', 'BAL': 'Baltimore', 'BOS': 'Boston', 'CIN': 'Cincinnati', 'CLE': 'Cleveland', 'COL': 'Colorado', 'DET': 'Detroit',
        'HOU': 'Houston', 'MIL': 'Milwaukee', 'MIN': 'Minnesota', 'OAK': 'Oakland', 'PHI': 'Philadelphia', 'PIT': 'Pittsburgh', 'SEA': 'Seattle',
        'TEX': 'Texas', 'TOR': 'Toronto'}
DIV = [('AL East', 'AL', ['NYY', 'BOS', 'TOR', 'BAL', 'TB']), ('AL Central', 'AL', ['CHW', 'CLE', 'MIN', 'DET', 'KC']),
       ('AL West', 'AL', ['LAA', 'OAK', 'TEX', 'SEA']), ('NL East', 'NL', ['ATL', 'PHI', 'MIA', 'NYM', 'WSH']),
       ('NL Central', 'NL', ['STL', 'HOU', 'MIL', 'CHC', 'CIN', 'PIT']), ('NL West', 'NL', ['SD', 'ARI', 'SF', 'LAD', 'COL'])]
LEAGUE = {t: lg for _, lg, ts in DIV for t in ts}
TZ = {'NYY': 1, 'NYM': 1, 'BOS': 1, 'TOR': 1, 'BAL': 1, 'TB': 1, 'MIA': 1, 'ATL': 1, 'PHI': 1, 'WSH': 1, 'CLE': 1, 'DET': 1, 'CIN': 1, 'PIT': 1,
      'COL': -1, 'ARI': -2, 'LAA': -2, 'OAK': -2, 'SEA': -2, 'SD': -2, 'SF': -2, 'LAD': -2}   # hours from Central (summer; Arizona = Pacific)
POST = {'ALD1': 'ALDS', 'ALD2': 'ALDS', 'NLD1': 'NLDS', 'NLD2': 'NLDS', 'ALCS': 'ALCS', 'NLCS': 'NLCS', 'WS': 'World Series'}

def ab(r): return AB.get(r, r)
def run(args):
    return list(csv.DictReader(io.StringIO(subprocess.run([os.path.join(BIN, args[0])] + args[1:], cwd=SRC, capture_output=True, text=True).stdout)))

files = sorted(f for f in os.listdir(SRC) if f[-4:-1] == '.EV' and f != '2005AS.EVE')   # (not the All-Star Game)
games = run(['cwgame', '-n', '-y', '2005', '-f', '0-11,18,32-39,42-44'] + files)
half = run(['cwevent', '-n', '-y', '2005', '-f', '0,2,3', '-x', '5,8'] + files)
daily = run(['cwdaily', '-n', '-y', '2005'] + files)
who = {}
for f in glob.glob(os.path.join(SRC, '*.ROS')):
    for r in csv.reader(open(f, encoding='latin-1')):
        if len(r) >= 3: who[r[0]] = (r[2] + ' ' + r[1]).strip()
def nm(pid): return who.get(pid, pid)

line = defaultdict(lambda: [[], []])
for r in half:
    if r['INN_END_FL'] == 'T':
        side = int(r['BAT_HOME_ID']); inn = int(r['INN_CT'])
        L = line[r['GAME_ID']][side]
        while len(L) < inn - 1: L.append(0)
        if len(L) < inn: L.append(int(r['INN_RUNS_CT']))
post_of = {}
for f in files:
    k = f[4:-4]
    if k in POST:
        for ln in open(os.path.join(SRC, f), encoding='latin-1'):
            if ln.startswith('id,'): post_of[ln.strip()[3:]] = POST[k]

def ct_time(hhmm, home):
    hhmm = int(hhmm or 0); h, m = hhmm // 100, hhmm % 100
    if h == 0: return None
    if not (h in (10, 11) or h == 12): h += 12                  # 1:05 = PM; 10:35 / 11:05 = morning games; 12:35 = noon
    h -= TZ.get(home, 0)
    return '%02d:%02d' % (h, m)

G = defaultdict(list)
for g in games:
    a, h = ab(g['AWAY_TEAM_ID']), ab(g['HOME_TEAM_ID'])
    L = line[g['GAME_ID']]
    G[g['GAME_DT']].append({'id': g['GAME_ID'], 'n': int(g['GAME_CT']), 'a': a, 'h': h, 'as': int(g['AWAY_SCORE_CT']), 'hs': int(g['HOME_SCORE_CT']),
        'ls': [L[0], L[1]], 'ct': ct_time(g['START_GAME_TM'], h), 'dn': g['DAYNIGHT_PARK_CD'], 'mins': int(g['MINUTES_GAME_CT'] or 0) or 175,
        'att': int(g['ATTEND_PARK_CT'] or 0), 'he': [int(g['AWAY_HITS_CT'] or 0), int(g['HOME_HITS_CT'] or 0), int(g['AWAY_ERR_CT'] or 0), int(g['HOME_ERR_CT'] or 0)], 'asp': nm(g['AWAY_START_PIT_ID']), 'hsp': nm(g['HOME_START_PIT_ID']),
        'wp': nm(g['WIN_PIT_ID']) if g['WIN_PIT_ID'] else '', 'lp': nm(g['LOSE_PIT_ID']) if g['LOSE_PIT_ID'] else '', 'sv': nm(g['SAVE_PIT_ID']) if g['SAVE_PIT_ID'] else '',
        'post': post_of.get(g['GAME_ID'], '')})
for d in G:   # doubleheaders: the second game starts after the first one (Retrosheet often has no time for it)
    G[d].sort(key=lambda x: (x['ct'] or '99', x['n']))
    for x in G[d]:
        if not x['ct']:
            first = [y for y in G[d] if y['a'] == x['a'] and y['h'] == x['h'] and y['n'] == 1 and y['ct']]
            if first:
                hh, mm = map(int, first[0]['ct'].split(':')); t = hh * 60 + mm + first[0]['mins'] + 30
                x['ct'] = '%02d:%02d' % (t // 60, t % 60)
            else: x['ct'] = '18:05'

per_day = defaultdict(list)
for r in daily: per_day[r['GAME_DT']].append(r)
dates = sorted(G)
W = defaultdict(int); Lo = defaultdict(int); bat = defaultdict(lambda: defaultdict(int)); pit = defaultdict(lambda: defaultdict(int)); team_of = {}
os.makedirs(OUT, exist_ok=True)
index = {}
def leaders(lg):
    tg = {t: W[t] + Lo[t] for t in LEAGUE}
    B = [(p, s) for p, s in bat.items() if LEAGUE.get(team_of.get(p)) == lg]
    P = [(p, s) for p, s in pit.items() if LEAGUE.get(team_of.get(p)) == lg]
    def top(L, key, fmt, rev=True, q=None, n=5):
        L = [x for x in L if (q is None or q(x))]
        L.sort(key=lambda x: key(x[1]), reverse=rev)
        return [[nm(p), team_of.get(p, ''), fmt(key(s))] for p, s in L[:n] if key(s) or not rev]
    qa = lambda x: x[1]['PA'] >= 3.1 * max(1, tg.get(team_of.get(x[0]), 0))
    qe = lambda x: x[1]['OUT'] >= 3 * max(1, tg.get(team_of.get(x[0]), 0))
    return {'HR': top(B, lambda s: s['HR'], str), 'AVG': top(B, lambda s: s['H'] / s['AB'] if s['AB'] else 0, lambda v: ('%.3f' % v).lstrip('0'), q=qa),
            'RBI': top(B, lambda s: s['RBI'], str), 'SB': top(B, lambda s: s['SB'], str), 'W': top(P, lambda s: s['W'], str),
            'ERA': top(P, lambda s: s['ER'] * 27.0 / s['OUT'] if s['OUT'] else 99, lambda v: '%.2f' % v, rev=False, q=qe),
            'SO': top(P, lambda s: s['SO'], str), 'SV': top(P, lambda s: s['SV'], str)}
for d in dates:
    reg = [g for g in G[d] if not g['post']]
    std = [{'div': dn, 'teams': sorted([[t, W[t], Lo[t]] for t in ts], key=lambda x: (-(x[1] - x[2]), -x[1]))} for dn, lg, ts in DIV]
    sox = sorted([[nm(p), s['H'], s['AB'], s['HR'], s['RBI']] for p, s in bat.items() if team_of.get(p) == 'CHW' and s['AB'] >= 20], key=lambda x: -x[3])[:4]
    day = {'d': d[:4] + '-' + d[4:6] + '-' + d[6:], 'games': G[d], 'std': std, 'lead': {'AL': leaders('AL'), 'NL': leaders('NL')}, 'sox': sox,
           'names': {t: [CITY[t], NAME[t]] for t in NAME}}
    json.dump(day, open(os.path.join(OUT, d + '.json'), 'w'), separators=(',', ':'))
    index[d] = len(G[d])
    for g in reg:                                         # then count the day (standings/leaders are as of the next morning)
        if g['as'] > g['hs']: W[g['a']] += 1; Lo[g['h']] += 1
        elif g['hs'] > g['as']: W[g['h']] += 1; Lo[g['a']] += 1
    regid = set(g['id'] for g in reg)
    for r in per_day[d]:
        if r['GAME_ID'] not in regid: continue
        p = r['PLAYER_ID']; team_of[p] = ab(r['TEAM_ID'])
        for k, f in (('PA', 'B_PA'), ('AB', 'B_AB'), ('H', 'B_H'), ('HR', 'B_HR'), ('RBI', 'B_RBI'), ('SB', 'B_SB')): bat[p][k] += int(r[f] or 0)
        if int(r['P_G'] or 0):
            for k, f in (('W', 'P_W'), ('SV', 'P_SV'), ('OUT', 'P_OUT'), ('ER', 'P_ER'), ('SO', 'P_SO')): pit[p][k] += int(r[f] or 0)
json.dump({'season': 2005, 'shift_days': 8036, 'dates': index,
           'notice': 'The information used here was obtained free of charge from and is copyrighted by Retrosheet. Interested parties may contact Retrosheet at www.retrosheet.org.'},
          open(os.path.join(OUT, 'index.json'), 'w'), indent=1)
print(len(dates), 'days,', sum(index.values()), 'games;', 'final CHW', W['CHW'], '-', Lo['CHW'])
