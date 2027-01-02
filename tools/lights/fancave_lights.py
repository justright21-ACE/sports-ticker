#!/usr/bin/env python3
"""FanCave lights: Kasa bulbs flash team colors when your teams score.  (FANCAVE_LIGHTS)

Runs on any always-on Linux box at home, or an Android tablet in Termux. Watches ESPN's
scoreboards like the ticker does and talks to the bulbs straight over your Wi-Fi,
so a score shows up in a few seconds. Your Kasa login stays in
~/fancave-lights/lights.json on this computer only (readable by you alone).

  python3 fancave_lights.py setup          ask for the Kasa login, find the bulbs, save
  python3 fancave_lights.py test [what]    one show. what: a team (bears, usc, wisconsin, eagles, bulls,
                                           spurs, whitesox, blackhawks) or a show (td, win, gw, turnover,
                                           kick, record, dance), or both: test bears dance
  python3 fancave_lights.py find <ip>      list the Kasa devices on that network
  python3 fancave_lights.py swap OLD NEW   a replaced bulb: swap 53 60 (it takes the old one's place)
  python3 fancave_lights.py run            watch the games (what the background service runs)

What flashes:
  - your teams' games, every sport: your team's scores (touchdown: the long show; field goal, safety,
    two points, hockey goal, home run: a quick blast), your team winning (a victory show), the kickoff,
    your defense taking the ball away (interception / fumble), and a game-winner in the last seconds
  - a day the Bears / Eagles don't play: every NFL game kicking off at 3 PM or later, either team
  - the ticker's big games, either team: NFL prime time / special days, bowls and the CFP, the
    World Series / NBA Finals / Stanley Cup Final, March Madness, and close or upset finishes
    (NFL and Top 25 college football within 8 in the 4th, national-TV NBA within 5
    in the last 5 minutes, a Top 25 team or an NFL favorite losing in the 2nd half)
  - a record broken or tied (the ticker's record alerts): gold and white
Game glow (on by default; the remote's Lights row turns it on / off): while your team plays, the bulbs glow low in its
colors, brighter when it's ahead, dim when it's behind; its colors trade back and forth in the red zone, amber breathes
when the other team is in yours, and a close finish pulses. When the game ends they go back to how they were.
After a show each bulb goes back to exactly how it was. With your phone remote's code in lights.json, holding a
game with the remote narrows the lights to that game (plus your teams, by default) until the hold ends.
The hub (on by default): this tablet also serves the ticker to the TVs (http://<tablet>:8080/index.html, a copy of the
GitHub site) and carries the phone remote's messages, all on your home Wi-Fi, so no outside service can limit them.
Each game show also tells the ticker's screens
which game it's for (a short note through ntfy.sh), so the TVs jump to that game. Updates itself from GitHub every 6 hours.
"""
import asyncio
import traceback
import concurrent.futures
import hashlib
import mimetypes
import random
import string
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import colorsys
import datetime
import getpass
import ipaddress
import re
import json
import math
import os
import sys
import threading
import time
import urllib.request, urllib.parse

HOME = os.path.expanduser('~/fancave-lights')
CFG = os.path.join(HOME, 'lights.json')
ESPN = 'https://site.api.espn.com/apis/site/v2/sports/'
RAW = 'https://raw.githubusercontent.com/justright21-ACE/sports-ticker/main/tools/lights'
LEAGUES = {'nfl': 'football/nfl', 'ncaaf': 'football/college-football', 'nba': 'basketball/nba',
           'mlb': 'baseball/mlb', 'nhl': 'hockey/nhl', 'ncaab': 'basketball/mens-college-basketball',
           'wnba': 'basketball/wnba', 'epl': 'soccer/eng.1', 'ucl': 'soccer/uefa.champions'}
IL_IDS = {'356', '77', '2459', '79', '2287', '2197', '2710', '2130', '71', '2350', '305', '82', '2565'}   # Division I schools in Illinois (ESPN ids)
IL_NAMES = re.compile(r'^(Illinois|Northwestern|Northern Illinois|Southern Illinois|Illinois State|Eastern Illinois|Western Illinois|Chicago State|Bradley|Loyola Chicago|Loyola \(IL\)|DePaul|UIC|Illinois Chicago|SIU Edwardsville|SIUE)$', re.I)
BOWL_TEAMS = {'356', '77'}                          # Illinois, Northwestern: your teams in any bowl / Playoff game (ESPN ids)
PICK_ONLY = ('wnba', 'epl', 'ucl')                # looked at only while you hold one of their games with the remote (or follow a team there)
DEFAULTS = {
    'email': '', 'password': '',          # your Kasa (TP-Link) login: newer bulbs need it, kept on this computer only
    'bulbs': [],                          # the bulbs' IP addresses
    'teams': {'nfl': ['CHI', 'PHI'], 'ncaaf': ['USC', 'WIS'], 'nba': ['SA', 'CHI'],
              'mlb': ['CHW', 'CWS'], 'nhl': ['CHI'], 'ncaab': ['WIS']},
    'primetime_nfl': True,                # NFL night games and every non-Sunday game too
    'nfl_late_window': True,              # a day the Bears / Eagles don't play: every NFL game kicking off at 3 PM or later, either team
    'big_games': True,                    # the ticker's big games (bowls / CFP, title series, March Madness, close and upset finishes), either team
    'moments': {'wins': True, 'kickoff': True, 'turnovers': True, 'game_winners': True, 'records': True},
    'auto_update': True,                  # pick up new versions from GitHub by itself
    'root_against': {'nfl': ['DAL', 'GB'], 'ncaaf': ['ND']},   # (Jan 1, Jamie) always root against: their touchdowns get a deflate, their losses a party
    'opponents': False,                   # in your teams' games: flash for the other team's scores too
    'delay_sec': 0,                       # TV a bit behind? wait this long before flashing (no spoilers)
    'quick_flashes': 4, 'td_flashes': 8, 'step_sec': 1.2,
    'td_simple': True,                    # (Dec 25, Jamie) touchdowns: every bulb together, the team's colors back and forth (td_flashes changes, td_step_sec
    'td_step_sec': 0.8,                   # apart, about 6 s); no dance, fight song or video-beat lights. Far fewer, slower commands for the bulbs. False: the dances
    'brightness': 100,
    'timezone': 'America/Chicago',
    'screen_follow': True,                # tell the ticker's TVs which game a show is for, so they put it on screen
    'screen_channel': 'fancave-wire-lights-q7m2x9',   # the ntfy.sh channel the ticker listens on (the same name is in index.html)
    'hub_scores': True,                   # one trigger (Dec 14): scores go to the TVs the moment the lights see them, and a TV's first look comes here
    'matchup_flash': True,                # (Dec 20) a touchdown on the matchup screen in a game the lights aren't on: a short, softer flash
    'sunday_picks': True,                 # (Dec 20) a Sunday the Bears / Eagles don't play: the lights pick a game (rivals first, else the best matchup) and jump to the closest finish late
    'screen_sync_sec': 0.8,               # ...the lights wait this long after telling the TVs, so the show lands with their touchdown package
    'remote_code': '',                    # your phone remote's code (remote.html shows it): while you hold a game with the remote,
                                          # the lights flash for that game (it's watched even if it normally isn't)
    'focus_keep_my_teams': True,          # ...and still for your own teams' games (False: only the game you picked)
    'cr7_goals': True,                    # Cristiano Ronaldo scores (Al Nassr): a goal show in yellow and blue
    'fights': True,                       # UFC main events (and title fights) and boxing main events: the result, a knockout bigger
    'top10_matchups': True,               # college football: two Top 10 teams playing each other is a big game (kickoff and scores)
    'illinois_ranked': True,              # an Illinois school in the college football / basketball Top 25 counts as one of your teams while ranked
    'game_glow': True,                    # while your team plays: a low glow in its colors (brighter ahead, dim behind), a slow pulse in the
                                          # red zone, amber when the other team is in yours, a tense pulse in a close finish (the remote turns it on / off)
    'glow_brightness': 60,
    'glow_lights': [],                    # which lights do the game glow (and pregame / postgame); [] = all of them. The rest do only the shows
    'home_colors': True,                  # the season's team colors as the room's resting light (bar lights; the TV lights too while no game glows)
    'home_start': 8, 'home_end': 23,      # ...from 8 AM to 11 PM; at night the lights go back to how they were (no team colors)
    'home_brightness': 40,                # soft and steady
    'white_dim': 33,                      # (Dec 20) white and silver in team colors play at this % of the colors' brightness (glow, red zone, home colors, shows)
    'rz_split': True,                     # red zone, with glow_lights set: the bar lights trade the colors of the team inside the 20 (either team); the glow lights pulse red only on your drive
    'rz_pulse': 0.35,                     # how bright that red pulse gets, as a share of glow_brightness (faint by default)
    'opp_pulse': True,                    # (Dec 27) your teams' games: the other team inside your 20 = a soft amber pulse on the TV lights
    'rz_watch_pulse': True,               # (Dec 27) a game the lights follow that isn't yours: the TV lights pulse in the colors of the team inside the 20
                                          # (touchdowns, scores, wins, milestones). Set it with:  python fancave_lights.py glowlights 192.168.1.101
    'glow_big_games': True,               # none of your teams playing: the glow follows a premier game (NFL prime time, a conference title game,
                                          # a bowl / the Playoff, a title series, the game you hold with the remote) in the leading team's colors
    'pregame': True,                      # your team's game: the bulbs fade into its colors 30 minutes before the start
    'postgame': True,                     # after a win the bulbs ease back over a minute; after a loss, one slow fade
    'quiet_hours': True,                  # 11 PM to 7 AM: everything plays softer (quiet_start / quiet_end / quiet_brightness %)
    'quiet_start': 23, 'quiet_end': 7, 'quiet_brightness': 35,
    'milestones': True,                   # Wembanyama milestones, a Bears franchise record, Ronaldo's 1,000th goal: their own light shows
    'fight_songs': True,                  # NFL and college touchdowns: the dance follows the team's fight song (its tempo and feel; the opening line's rhythm for the old ones)
    'sound': False,                       # sound through a Bluetooth speaker paired with this tablet (needs the Termux:API app + pkg install termux-api).
                                          # OFF until you turn it on:  python fancave_lights.py sound on   (see "sound" below)
    'sound_mode': 'all',                  # all: calls + drums and horns with the shows | calls: spoken calls only | off
    'sound_volume': 9,                    # the tablet's media volume, 0-15
    'sound_quiet_volume': 4,              # during quiet hours
    'sound_sync_ms': 300,                 # the speaker starts a moment after it's told to: the lights wait this long so the drums land on the pulses
    'sound_keepalive_min': 0,             # a speaker that switches itself off when idle: an inaudible sound every this many minutes (0: off)
    'sound_require_bt': True,             # play only when a Bluetooth speaker is connected (never out of the tablet's own speaker)
    'sound_calls': {'scores': True, 'redzone': True, 'leads': True, 'close': True, 'pregame': True, 'finals': True, 'milestones': True},
    'dance': True,                        # touchdowns (your teams, big games, the game you hold with the remote) and Ronaldo's goals: the bulbs dance (False: flash together)
    'hub': True,                          # the tablet is the room's hub: serves the ticker to the TVs and carries the remote's messages
    'hub_port': 8080,                     # (TVs: http://<this tablet's address>:8080/index.html)                # the brightest the glow gets (the shows still use 'brightness')
}
# your teams' colors, already bulb-friendly (a bulb can't show navy or black: those become a bright version or white)
COLORS = {
    'nfl:CHI': ['ff4a00', '1a3cff'], 'nfl:PHI': ['00c060', '00c060'], 'ncaaf:USC': ['ff0018', 'ffb400'],
    'ncaaf:WIS': ['ff0000', 'ffffff'], 'nba:CHI': ['ff0030', 'ff0030'], 'nba:SA': ['ffffff', 'b0c4d0'],
    'nba:SAS': ['ffffff', 'b0c4d0'], 'mlb:CHW': ['ffffff', 'b0c4d0'], 'mlb:CWS': ['ffffff', 'b0c4d0'],
    'nfl:PIT': ['ffb000', '1a4dff'],      # Steelers: gold, and the logo's blue (their black can't show on a bulb: it came out white)
    'nhl:CHI': ['ff0020', 'ffc000'], 'ncaab:USC': ['ff0018', 'ffb400'], 'ncaab:WIS': ['ff0000', 'ffffff'],
    'cr7:NASSR': ['ffd400', '1a4dff'], 'fight:UFC': ['ff0000', 'ffb400'], 'fight:BOX': ['ffb400', 'ffffff'],
}
NICK = {'bears': 'nfl:CHI', 'eagles': 'nfl:PHI', 'usc': 'ncaaf:USC', 'wisconsin': 'ncaaf:WIS', 'bulls': 'nba:CHI',
        'spurs': 'nba:SA', 'whitesox': 'mlb:CHW', 'blackhawks': 'nhl:CHI'}


def log(*a):
    print(time.strftime('%m-%d %H:%M:%S'), *a, flush=True)


def load_cfg():
    cfg = json.loads(json.dumps(DEFAULTS))
    try:
        with open(CFG) as f:
            mine = json.load(f)
        mom = mine.pop('moments', {})
        tm = mine.pop('teams', None)
        cfg.update(mine)
        cfg['moments'].update(mom if isinstance(mom, dict) else {})
        if isinstance(tm, dict):
            cfg['teams'].update(tm)                                   # yours win; a league you never set keeps the default
    except FileNotFoundError:
        pass
    sw = (cfg.get('bar_switch') or {}).get('ip')
    if sw:                                                            # the bar switch (Alexa's plug) is never one of the lights
        cfg['bulbs'] = [ip for ip in cfg.get('bulbs', []) if ip != sw]
    return cfg


def quiet_now(cfg):
    """Quiet hours (11 PM to 7 AM by default): everything plays softer."""
    if not cfg.get('quiet_hours', True):
        return False
    h = datetime.datetime.now().hour
    a, b = int(cfg.get('quiet_start', 23)), int(cfg.get('quiet_end', 7))
    return (h >= a or h < b) if a > b else (a <= h < b)


def away_holiday(d):
    """(Dec 27) Days off that land on a weekday: New Year's, Memorial Day, July 4, Labor Day, Thanksgiving and the Friday
    after, Christmas Eve, Christmas, New Year's Eve."""
    if (d.month, d.day) in ((1, 1), (7, 4), (12, 24), (12, 25), (12, 31)):
        return True
    if d.month == 5 and d.weekday() == 0 and d.day > 24:              # Memorial Day: the last Monday in May
        return True
    if d.month == 9 and d.weekday() == 0 and d.day <= 7:              # Labor Day: the first Monday in September
        return True
    if d.month == 11 and d.weekday() in (3, 4):                       # Thanksgiving (4th Thursday) and the Friday after
        th = d - datetime.timedelta(days=d.weekday() - 3)
        return 22 <= th.day <= 28
    return False


def away_window(cfg, now=None):
    """(Dec 27, Jamie) Weekdays 1 AM to 6 PM Jamie is asleep or at work, so the tablet can take it easy. lights.json
    "away_hours": {"days": [0, 1, 2, 3, 4], "from": 1, "to": 18} (0 = Monday), or false to turn it off."""
    a = cfg.get('away_hours', {})
    if a is False:
        return False
    a = a if isinstance(a, dict) else {}
    now = now or datetime.datetime.now()
    if now.weekday() not in a.get('days', [0, 1, 2, 3, 4]) or (cfg.get('away_holidays', True) and away_holiday(now.date())):
        return False
    return int(a.get('from', 1)) <= now.hour < int(a.get('to', 18))


def soft(cfg):
    return float(cfg.get('quiet_brightness', 35)) / 100 if quiet_now(cfg) else 1.0


def save_key(k, v):
    """One setting into lights.json, leaving the rest of the file as it is."""
    try:
        with open(CFG) as f:
            mine = json.load(f)
    except (FileNotFoundError, ValueError):
        mine = {}
    mine[k] = v
    save_cfg(mine)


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


_BURG = ['ff0060', 0.0]


def burgundy():
    """(Dec 27) The shade burgundy / maroon gets on the bulbs: lights.json "burgundy" (pick one with `test color`), read at most once a minute."""
    if time.time() - _BURG[1] > 60:
        _BURG[1] = time.time()
        try:
            v = str(json.load(open(CFG)).get('burgundy') or 'ff0060').lstrip('#').lower()
            _BURG[0] = v if re.match(r'^[0-9a-f]{6}$', v) else 'ff0060'
        except Exception:
            pass
    return _BURG[0]


def bulb_color(h):
    """A team color as a bulb can show it: colorful ones at full strength, black / white / gray as white."""
    c = _rgb(h)
    if not c:
        return 'ffffff'
    mx, mn = max(c), min(c)
    if not mx or (mx - mn) / mx <= 0.3:
        return 'ffffff'
    if mx < 0x80 and c[0] == mx and c[1] < mx * 0.45 and c[2] < mx * 0.45:
        return burgundy()                                              # (Dec 26, Jamie: the Commanders looked off) burgundy / maroon can't be dark on a
                                                                       # (Dec 27: #ff0038 still a bit bright red; lights.json "burgundy" picks the shade)
                                                                       # bulb; brightened as is it turns a pale orange red. A wine-leaning crimson reads closer.
    k = 255 / mx
    return ''.join('%02x' % min(255, round(v * k)) for v in c)


# white only where it's really the team's color. A bulb can't show black, gray or silver (they come out white), so those are left
# out and a team's other real color is used instead (THIRD); with none, the one color. Teams whose silver / gray really is
# a main color (the Lions, Raiders, Cowboys...) keep white for it. ESPN's own white (a red-and-white school) always stays.
THIRD = {'nfl:PIT': '1a4dff', 'nfl:JAX': 'ffb020', 'nfl:TB': 'ff7a00', 'nfl:NE': 'ff1030', 'nfl:SEA': '7aff20', 'nfl:BAL': 'ffb000'}
KEEP_SILVER = {'nfl:DET', 'nfl:LV', 'nfl:DAL', 'nfl:IND', 'nfl:NYJ', 'nfl:LA', 'nba:SA', 'nba:SAS', 'nba:BKN', 'mlb:CHW', 'mlb:CWS', 'nhl:VGK', 'nhl:LA'}


def color_kind(h):
    """'color', 'white' (a real white: very light, no tint) or 'dark' (black, gray, silver: not showable on a bulb)."""
    c = _rgb(h)
    if not c:
        return 'dark'
    mx, mn = max(c), min(c)
    if mx and (mx - mn) / mx > 0.3:
        return 'color'
    return 'white' if mn >= 225 else 'dark'


# (Dec 27, Jamie) His own color list for every NFL and FBS team, with the HSB each color should have on a Kasa bulb
# (data/kasa-colors.json: dark colors get more saturation and full brightness so navy, dark green and purple read deep, not
# pale). The lights use it for every NFL and college football team it covers, his own teams included; anything it doesn't
# cover (other leagues, schools not in it) goes the old way. Black is left out (a bulb can't show it), silver / gray only
# for the teams whose silver really is a main color, white when it's a real team color; burgundy / maroon use his pick
# ("burgundy" in lights.json, #ff0080). Read from the site copy at start and every 12 hours.
KASA = {'at': 0.0, 'by': {}}
KASA_ALIAS = {'nfl:WAS': 'WSH', 'nfl:LAR': 'LA', 'ncaaf:TAMU': 'TA&M', 'ncaaf:ULL': 'UL'}


def kasa_load():
    if time.time() - KASA['at'] < (12 * 3600 if KASA['by'] else 600):
        return                                                         # (didn't load: try again in 10 minutes, not on every play)
    KASA['at'] = time.time()
    try:
        body, ct, _, code = SITE_COPY.get('data/kasa-colors.json')
        if code != 200 or not body:
            return
        d, by = json.loads(body), {}
        for src, lg in (('nfl', 'nfl'), ('fbs', 'ncaaf')):
            for t in d.get(src, []):
                k = lg + ':' + str(t.get('abbreviation', '')).upper()
                by[k] = t
                if k in KASA_ALIAS:
                    by[lg + ':' + KASA_ALIAS[k]] = t
                by[lg + ':name:' + str(t.get('team', '')).lower()] = t
        KASA['by'] = by
        log('team colors: your Kasa list (%d NFL, %d college)' % (len(d.get('nfl', [])), len(d.get('fbs', []))))
    except Exception as e:
        log('team colors: your Kasa list didn\'t load (%s); using ESPN\'s colors' % type(e).__name__)


def _hue_gap(a, b):
    ha, hb = [colorsys.rgb_to_hsv(*[x / 255.0 for x in _rgb(v)])[0] * 360 for v in (a, b)]
    return min(abs(ha - hb), 360 - abs(ha - hb))


def kasa_cols(lg, team):
    if lg not in ('nfl', 'ncaaf'):
        return None
    kasa_load()
    ab = str(team.get('abbreviation', '')).upper()
    t = KASA['by'].get(lg + ':' + ab) or KASA['by'].get(lg + ':name:' + str(team.get('displayName', '')).lower())
    if not t:
        return None
    key, chrom, light = lg + ':' + ab, [], []
    for role in ('primary', 'secondary', 'accent'):
        c = (t.get('colors') or {}).get(role)
        if not c:
            continue
        k, raw, hx = c.get('kasa_hsb') or {}, c.get('raw_hsb') or {}, str(c.get('hex', '')).lstrip('#')
        sat = float(k.get('saturation', 0))
        if 'black' in str(c.get('name', '')).lower():
            continue                                                   # black: a bulb can't show it (his list makes #101820 blue)
        if sat >= 40:                                                  # a real color: his hue and saturation, full strength
            nm, hue = str(c.get('name', '')).lower(), float(k.get('hue', 0))
            if 'purple' in nm or 'violet' in nm:                       # (Dec 31, Jamie: the Ravens' purple showed blue) a bulb shows 240-255 as blue:
                hue, sat = max(hue, 272.0), 100.0                      # purple needs to sit past 270
            elif 'gold' in nm:                                         # (and their gold showed nearly white: a deeper amber reads as gold on a bulb)
                hue, sat = min(hue, 42.0), 100.0
            if _rgb(hx) and bulb_color(hx) == burgundy():
                v = burgundy()                                         # burgundy / maroon: his pick, not plain red
            else:
                r, g, b = colorsys.hsv_to_rgb(hue / 360.0, sat / 100.0, 1.0)
                v = '%02x%02x%02x' % (round(r * 255), round(g * 255), round(b * 255))
            if not [x for x in chrom if _hue_gap(x, v) < 20]:          # a second shade of the same color (Cowboys', Titans' blues): skip it
                chrom.append(v)
        elif float(raw.get('brightness', 0)) >= 85 and float(raw.get('saturation', 0)) <= 15:
            light.append('ffffff')                                     # a real white (or cream)
        elif float(raw.get('brightness', 0)) >= 45 and key in KEEP_SILVER:
            light.append('ffffff')                                     # silver that's really the team's color (Lions, Raiders, Cowboys...)
    out = chrom[:2]
    if len(out) < 2 and light:
        out.append('ffffff')
    if not out:
        return ['ffffff', '']
    return out if len(out) == 2 else [out[0], out[0]]


def team_colors(lg, team):
    ab = str(team.get('abbreviation', '')).upper()
    key = lg + ':' + ab
    kc = kasa_cols(lg, team)
    if kc:
        return kc
    if key in COLORS:
        return COLORS[key]
    out = []
    for h in (team.get('color'), team.get('alternateColor')):
        k = color_kind(h)
        c = bulb_color(h)
        if k == 'color' or k == 'white' or key in KEEP_SILVER:
            if c not in out:
                out.append(c)
    if key in THIRD and THIRD[key] not in out:
        out.append(THIRD[key])
    out = [c for c in out if c != 'ffffff'] + [c for c in out if c == 'ffffff']   # a real color first, white second
    if not out:
        return ['ffffff', '']                                         # all black / gray: white and your normal light, back and forth
    if len(out) == 1:
        return [out[0], out[0]] if out[0] != 'ffffff' else ['ffffff', '']
    return out[:2]


HOME_WHITE = {'nfl:DAL', 'ncaaf:LSU'}   # teams that wear white at home (the visitors wear their colors there); add more in lights.json "home_white"


def jersey_cols(lg, team, where, cfg=None):
    """(Dec 25, Jamie) The possession split as the team's jersey today: football's home team in its color (the color on two
    lights, its other color, or white, on the middle one), the road team in white (white on two, the team color in the middle).
    A home team that wears white at home (HOME_WHITE / "home_white") flips both teams. Other sports: the team colors as before."""
    C = team_colors(lg, team)
    if lg not in ('nfl', 'ncaaf'):
        return C
    real = [c for c in C if c and c != 'ffffff']
    if not real:
        return C
    main = real[0]
    raw = team.get('color')
    if color_kind(raw) == 'color' and len(real) > 1:                  # the jersey's color: the team color nearest ESPN's main one (the Bears: navy -> the blue)
        h0 = hsv_of(bulb_color(raw))[0]
        main = min(real, key=lambda c: min(abs(hsv_of(c)[0] - h0), 360 - abs(hsv_of(c)[0] - h0)))
    other = next((c for c in C if c and c != main), 'ffffff')
    return [main, other] if where == 'dark' else ['ffffff', main]


def jersey_of(lg, side, which, cfg=None, flip=False):
    """'dark' or 'white' for side[which] (football): the home team dark, the visitors white, unless the home team wears white at home."""
    hw = set(HOME_WHITE) | set((cfg or {}).get('home_white') or [])
    home_ab = lg + ':' + str(side['home']['team'].get('abbreviation', '')).upper()
    white_home = home_ab in hw
    if flip:                                                           # (Dec 26: the Vikings at home in white, Washington in burgundy) the remote's
        white_home = not white_home                                    # Jerseys: Flipped for this game
    return ('white' if white_home else 'dark') if which == 'home' else ('dark' if white_home else 'white')


def hsv_of(h):
    r, g, b = _rgb(h)
    hh, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return round(hh * 360) % 360, round(s * 100)


PARTY_COLS = ['b14cff', 'ff3fa4', '3f7bff', 'ffc23d', '20d3c2']     # (Dec 31, Jamie) party mode: purple, pink, blue, gold, teal
MODE_VIBES = ('party', 'tv')                                          # party and TV mode ride on game mode: the same quiet (your teams still get through)


GAME_VIBES = {                                                       # game mode's vibes (Dec 23): two colors, brightness %
    'neon': (['8a2be2', '00c8ff'], 45),                               # purple and cyan
    'stealth': (['0f6e64', '8a7a55'], 14),                            # dim teal and khaki (Assassin's Creed)
    'battle': (['c0390b', 'e8a33a'], 20),                             # low amber-red (Battlefield)
}


def led_hsv(c):
    """hsv_of for the lights themselves (Dec 21, Jamie: the Chiefs' red came out pinkish on the strip). An LED's blue is so
    strong that the bit of blue in a team red (the Chiefs' E31837, the Bulls', Alabama's crimson) reads as pink, and a
    color short of full strength lets white in. So reds go to pure red, and strong colors to full strength."""
    hh, s = hsv_of(c)
    if s >= 60 and (hh >= 335 or hh <= 6):
        return 0, 100
    if s >= 85:
        s = 100
    return hh, s


def white_bri(c, bri, cfg):
    """White (and silver, any near-white) at white_dim % of the brightness the colors get (Dec 20, Jamie: the Jets' and the
    Cowboys' white flooded the room): on a bulb white is far brighter than a color at the same setting."""
    try:
        if c and hsv_of(c)[1] < 25:
            return max(1, int(bri * max(5, min(100, float(cfg.get('white_dim', 33)))) / 100))
    except Exception:
        pass
    return bri


def movie_screens(L):
    """(Dec 29) The TVs movie night / game mode covers: a list of 'main', 'stats', 'matchup', or None for every one."""
    L = [x for x in ('main', 'stats', 'matchup') if isinstance(L, list) and x in L]
    return L if 0 < len(L) < 3 else None


def norm_mac(m):
    """A hardware address as AA:BB:CC:DD:EE:FF, or '' if it isn't one."""
    m = re.sub(r'[^0-9a-fA-F]', '', str(m or '')).upper()
    return ':'.join(m[i:i + 2] for i in range(0, 12, 2)) if len(m) == 12 else ''


def home_net():
    """The first three parts of the home network's addresses ('192.168.1')."""
    return '.'.join((my_ip() or '192.168.1.1').split('.')[:3])


def open_hosts(port, skip=(), timeout=0.7):
    """(Dec 28) The addresses on the home network with this port open (a few seconds for all 254)."""
    import socket
    from concurrent.futures import ThreadPoolExecutor
    base, me = home_net(), my_ip()

    def knock(ip):
        try:
            with socket.create_connection((ip, port), timeout):
                return ip
        except Exception:
            return None
    ips = [ip for ip in ('%s.%d' % (base, i) for i in range(1, 255)) if ip not in skip and ip != me]
    with ThreadPoolExecutor(64) as ex:
        return [ip for ip in ex.map(knock, ips) if ip]


def find_samsung(mac, skip=()):
    """(Dec 28) The Samsung with this hardware address (its own wifiMac), wherever it is now; None if it isn't on the network
    (or is off: it only answers while on)."""
    want = norm_mac(mac)
    if not want:
        return None
    for ip in open_hosts(8001, skip):
        if norm_mac((samsung_info(ip) or {}).get('wifiMac')) == want:
            return ip
    return None


def find_chromecast(serial, skip=()):
    """(Dec 28) The Chromecast with this serial number, wherever it is now, among the addresses with port 5555 open; None if
    none (a Chromecast that restarted has Wireless debugging off, so it can't be found this way: screens fix <name> <port>)."""
    if not serial:
        return None
    for ip in open_hosts(5555, skip):
        dev = ip + ':5555'
        out = _adb(['connect', dev], 8)
        if 'connected' not in out or 'unable' in out or 'failed' in out:
            continue
        if _adb(['-s', dev, 'shell', 'getprop', 'ro.serialno'], 8).strip() == serial:
            return ip
        _adb(['disconnect', dev], 5)
    return None


async def scan_kasa(base, creds, want=()):
    """(Dec 28) The Kasa lights and plugs on the home network by hardware address: {MAC: (ip, name, model)}. Asks them all
    at once first; only if one it's looking for didn't answer, goes address by address like `find` (about a minute)."""
    from kasa import Discover
    found = {}

    async def note(d):
        try:
            await d.update()
            m = norm_mac(getattr(d, 'mac', ''))
            if m:
                found[m] = (str(d.host), str(getattr(d, 'alias', '') or ''), str(getattr(d, 'model', '') or '?'))
        except Exception:
            pass
        finally:
            try:
                await d.disconnect()
            except Exception:
                pass
    try:
        devs = await Discover.discover(target=base + '.255', credentials=creds, discovery_timeout=6)
        await asyncio.gather(*(note(d) for d in (devs or {}).values()))
    except Exception:
        pass
    want = {norm_mac(m) for m in want if norm_mac(m)}
    if want - set(found):
        sem = asyncio.Semaphore(16)

        async def one(ip):
            if ip in [v[0] for v in found.values()]:
                return
            async with sem:
                try:
                    d = await Discover.discover_single(ip, credentials=creds, discovery_timeout=4)
                except Exception:
                    return
                if d is not None:
                    await note(d)
        for _ in range(2):
            if not want - set(found):
                break
            await asyncio.gather(*(one('%s.%d' % (base, i)) for i in range(1, 255)))
    return found


def move_ip(cfg, old, new):
    """A light that moved from old to new: every list it's in and its place left to right (light_order), saved and in cfg."""
    rep_ = lambda L: [new if ip == old else ip for ip in L]
    cfg['bulbs'] = rep_(cfg.get('bulbs') or [])
    save_key('bulbs', cfg['bulbs'])
    if isinstance(cfg.get('glow_lights'), list) and old in cfg['glow_lights']:
        cfg['glow_lights'] = rep_(cfg['glow_lights'])
        save_key('glow_lights', cfg['glow_lights'])
    lo = cfg.get('light_order')
    if isinstance(lo, dict) and old in lo:
        lo[new] = lo.pop(old)
        save_key('light_order', lo)


# ---------------------------------------------------------------- bulbs
class Bulbs:
    def __init__(self, cfg):
        self.cfg, self.devs, self.busy = cfg, {}, False
        self.failed = set()                                         # bulbs that dropped a command (a show puts them back after)
        self.ok_at, self.err = {}, {}                               # the health check: each bulb's last answer, its last failure (Dec 14)
        self.fails, self.cool = {}, {}                              # a bulb that keeps failing rests 10 minutes, so it can't hold up the shows (Dec 15)
        self.macs = {}                                              # (Dec 28) each light's hardware address, learned when it answers (to find it if it moves)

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
        m = norm_mac(getattr(d, 'mac', ''))
        if m:
            self.macs[ip] = m
        if str(getattr(d, 'model', '') or '').upper().startswith(('KL400', 'KL420', 'KL430')) and \
                getattr(d, 'LIGHT_SERVICE', '') == 'smartlife.iot.smartbulb.lightingservice':
            d.LIGHT_SERVICE = 'smartlife.iot.lightStrip'             # a Kasa light strip taken for a bulb: it only answers to the strip's commands
            d.SET_LIGHT_METHOD = 'set_light_state'                   # ("module not support" otherwise)
            log('bulb', ip, ': a light strip (%s), using the strip commands' % d.model)
        return d

    async def _each(self, fn, ips=None):
        async def drop(ip):
            d = self.devs.pop(ip, None)
            if d is not None:
                try:
                    await d.disconnect()                            # close its connection (no "Unclosed client session" notes)
                except Exception:
                    pass

        async def one(ip):
            if self.cool.get(ip, 0) > time.time():
                return                                              # resting (it kept failing): not this time
            for tries in (1, 2):
                try:
                    await fn(await self._dev(ip))
                    self.ok_at[ip] = time.time()
                    self.err.pop(ip, None)
                    self.fails[ip] = 0
                    self.cool.pop(ip, None)
                    return
                except Exception as e:
                    await drop(ip)
                    # Dec 25 (Jamie's log): a bulb's session goes stale ("not a KLAP message ... 200 OK", two bulbs in the same
                    # second); a fresh connection right away fixes it. A timeout already waited, so it isn't tried again now.
                    if tries == 1 and not isinstance(e, (asyncio.TimeoutError, TimeoutError)) and 'imeout' not in type(e).__name__:
                        await asyncio.sleep(0.2)
                        continue
                    self.err[ip] = (time.time(), '%s: %s' % (type(e).__name__, str(e)[:80]))
                    self.fails[ip] = self.fails.get(ip, 0) + 1
                    if self.fails[ip] >= 3:                         # (was 2 misses -> 10 minutes out: a 2-second blip cost 10 minutes)
                        self.cool[ip] = time.time() + 120
                        log('bulb', ip, 'keeps failing: leaving it out for 2 minutes so the shows stay on time (signal: python fancave_lights.py signal)')
                    log('bulb', ip, 'skipped%s:' % (' (and on a fresh retry)' if tries == 2 else ''), type(e).__name__, e)
                    self.failed.add(ip)
                    bad.append(ip)
                    return
        bad, L = [], [ip for ip in (ips if ips is not None else self.cfg['bulbs']) if self.cool.get(ip, 0) <= time.time()]
        await asyncio.gather(*(one(ip) for ip in L))
        if len(L) > 1 and len(bad) == len(L):                         # Dec 23: every light failed at once: that's the tablet's own Wi-Fi
            for ip in bad:                                            # dropping (twice that night), not the bulbs; so they rest 30 seconds,
                if self.cool.get(ip, 0) > time.time() + 30:           # not 10 minutes, and come back as soon as the Wi-Fi does
                    self.cool[ip] = time.time() + 30
            log('every light failed at once: the tablet\'s Wi-Fi dropped? trying them again in 30 seconds')

    async def close(self):
        for ip, d in list(self.devs.items()):
            try:
                await d.disconnect()
            except Exception:
                pass
        self.devs = {}

    async def show(self, cols, n, label=''):
        step = float(self.cfg['step_sec'])
        await self.play([((cols[i % 2] or ''), step) for i in range(max(1, n))], label)

    async def snapshot(self, ips=None):
        """Each bulb's light right now (on/off, color or white, brightness), to put back later."""
        from kasa import Module
        saved = {}

        async def keep(d):
            if Module.Light not in d.modules:
                return                                              # not a light (a plug, a switch): leave it alone
            L = d.modules[Module.Light]
            ct = 0
            try:
                ct = L.color_temp or 0
            except Exception:
                pass
            saved[d.host] = (d.is_on, tuple(L.hsv) if not ct else None, ct, L.brightness)

        await self._each(keep, ips)
        return saved

    async def all_off(self, ips=None):
        await self._each(lambda d: d.turn_off(), ips)

    async def restore_all(self, saved, ms=0, ips=None):
        await self._each(lambda d: self._restore(d, (saved or {}).get(d.host), ms), ips)

    def glow_ips(self):
        """The lights that do the game glow: the ones in glow_lights (all of them when it's empty)."""
        g = [ip for ip in self.cfg['bulbs'] if ip in (self.cfg.get('glow_lights') or [])]
        return g or list(self.cfg['bulbs'])

    def bar_ips(self):
        """The lights that aren't glow lights (the bar lights): [] when every light glows."""
        g = self.glow_ips()
        return [ip for ip in self.cfg['bulbs'] if ip not in g]

    def ordered(self, ips):
        """The lights in the order they hang (light_order, set with `python fancave_lights.py order`), else the list's order.
        Dec 23 (Jamie): Stanford's red and white came out white-red-red; across three lights the middle one should be the odd one."""
        pos = self.cfg.get('light_order') or {}
        base = list(self.cfg.get('bulbs') or [])
        return sorted(ips, key=lambda ip: (pos.get(ip, 99), base.index(ip) if ip in base else 99))

    async def split(self, ips, cols, bri, ms=3000):
        """The lights in ips split between two colors (one, the other, one...: left to right, as they hang), steady."""
        from kasa import Module
        order = self.ordered(list(ips))

        async def paint(d):
            if Module.Light not in d.modules:
                return
            c = (cols[order.index(d.host) % 2] if d.host in order else cols[0]) or 'ffffff'
            hh, s = led_hsv(c)
            if not d.is_on:
                await d.turn_on()
            await d.modules[Module.Light].set_hsv(hh, s, white_bri(c, max(1, min(100, int(bri * soft(self.cfg)))), self.cfg), transition=int(ms))

        await self._each(paint, order)

    async def glow(self, c, bri, ms=1500, ips=None):
        """The glow lights (or the lights in ips) to one color at a brightness, fading over ms milliseconds."""
        from kasa import Module
        hh, s = led_hsv(c)

        async def paint(d):
            if Module.Light not in d.modules:
                return
            if not d.is_on:
                await d.turn_on()
            await d.modules[Module.Light].set_hsv(hh, s, white_bri(c, max(1, min(100, int(bri * soft(self.cfg)))), self.cfg), transition=int(ms))

        await self._each(paint, ips if ips is not None else self.glow_ips())

    async def play(self, steps, label='', beat=False):
        self.busy = True
        try:
            await self._play(steps, label, beat)
        finally:
            self.busy = False

    async def _play(self, steps, label='', beat=False):
        from kasa import Module
        start = time.time()                                         # beat: every step on its own clock from here, so it keeps time with a video
        self.failed = set()
        saved = await self.snapshot()
        if self.failed:                                             # one didn't answer: ask it again, or it can't be put back after
            again, self.failed = list(self.failed), set()
            await asyncio.sleep(1)
            saved.update(await self.snapshot(again))
        log('show', label, '(%d changes)' % len(steps))
        order = list(self.cfg['bulbs'])
        top = int(self.cfg['brightness']) * soft(self.cfg)
        due = start + float(self.cfg.get('clip_lights_ms', 0)) / 1000.0
        for st in steps:
            # a step: (color, seconds) for every bulb alike, or a dance step: ([a color per bulb...], seconds, brightness %, fade ms)
            c, step = st[0], st[1]
            bri = st[2] if len(st) > 2 and st[2] else 100
            ms = st[3] if len(st) > 3 else 0
            t0 = time.time()

            async def paint(d, c=c, bri=bri, ms=ms):
                if Module.Light not in d.modules:
                    return
                L = d.modules[Module.Light]
                cc = c
                if isinstance(c, (list, tuple)):                    # each bulb its own color, by its place in the list
                    i = order.index(d.host) if d.host in order else 0
                    cc = c[i % len(c)]
                if cc == '000000':                                  # dark for a moment (as dark as a bulb that's on goes)
                    await L.set_hsv(0, 0, 1, transition=int(ms))
                elif cc:
                    hh, s = led_hsv(cc)
                    if not d.is_on:
                        await d.turn_on()
                    await L.set_hsv(hh, s, white_bri(cc, max(1, int(top * bri / 100)), self.cfg), transition=int(ms))
                else:
                    await self._restore(d, saved.get(d.host))

            if beat and due + step < time.time():                    # behind (the bulbs were slow): skip a step to catch up
                due += step
                continue
            await self._each(paint)
            if beat:
                due += step
                await asyncio.sleep(max(0.02, due - time.time()))
            else:
                await asyncio.sleep(max(0.1, step - (time.time() - t0)))
        await self._each(lambda d: self._restore(d, saved.get(d.host)))
        for tries in range(3):                                      # a bulb that dropped out during the show: put it back too, or it stays
            back = [ip for ip in self.failed if ip in saved and self.cool.get(ip, 0) <= time.time()]   # stuck on a show color (Bills blue, Dec 6); not one that's resting
            if not back:
                break
            self.failed = set()
            await asyncio.sleep(2 + 2 * tries)
            log('show over: putting back', ', '.join(back), '(it dropped out during the show)')
            await self._each(lambda d: self._restore(d, saved.get(d.host)), back)
        if [ip for ip in self.failed if self.cool.get(ip, 0) <= time.time()]:
            log('show over: could not put back', ', '.join(sorted(self.failed)), '- it may be stuck on a show color until the next show or glow change')

    async def _restore(self, d, s, ms=0):
        from kasa import Module
        if not s or Module.Light not in d.modules:
            return
        on, hsv, ct, br = s
        L = d.modules[Module.Light]
        if not on:
            if ms:                                                  # fade down, then off
                try:
                    await L.set_brightness(1, transition=int(ms))
                    await asyncio.sleep(ms / 1000.0)
                except Exception:
                    pass
            await d.turn_off()
            return
        if not d.is_on:
            await d.turn_on()                                       # (a light that was turned off since: back on)
        if ct:
            await L.set_color_temp(ct, brightness=br, transition=int(ms))
        elif hsv:
            await L.set_hsv(hsv[0], hsv[1], hsv[2], transition=int(ms))


# ---------------------------------------------------------------- the hub
# The lights tablet as the room's own message line and web server, on your home Wi-Fi only:
#  - the ticker's pages: every page and picture is fetched from the GitHub site and kept on the tablet, so the TVs
#    load http://<tablet>:8080/index.html (and keep working from the copy if the internet blips; pages are
#    re-checked every minute, data every 20 seconds, pictures once a week)
#  - the remote's messages: the phone remote, the TVs and the lights talk through the tablet instead of ntfy.sh,
#    so no outside service can limit them. The same calls as ntfy.sh (POST /hub/<channel>, GET /hub/<channels>/sse,
#    GET /hub/<channels>/json), so the pages only swap the address. It serves its copies of the public site, plus your own
#    celebration videos from media/ on the tablet (Dec 16: uploaded from the phone remote, never put in the public repo).
SITE = 'https://justright21-ace.github.io/sports-ticker/'
CACHE = os.path.join(HOME, 'site')
KEEP = 60                                   # recent messages kept (a screen that reconnects doesn't need older ones)


class Line:
    """The message line: every channel's recent messages, and everyone waiting for new ones."""
    def __init__(self):
        self.cond = threading.Condition()
        self.msgs = []                      # (seq, dict)
        self.seq = 0
        self.status = {}                    # channel: {screen|name: its last "here" note, with the time} (the remote's check-in list)

    def post(self, topic, text):
        m = {'id': ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(12)), 'time': int(time.time()),
             'event': 'message', 'topic': topic, 'message': text}
        try:
            j = json.loads(text)
            if isinstance(j, dict) and j.get('cmd') == 'here':
                j['at'] = int(time.time() * 1000)
                st = self.status.setdefault(topic, {})
                st['%s|%s' % (j.get('screen', ''), j.get('name', ''))] = j
                for k in [k for k, v in st.items() if time.time() * 1000 - v['at'] > 7 * 86400000]:
                    st.pop(k, None)
        except (ValueError, TypeError):
            pass
        with self.cond:
            self.seq += 1
            self.msgs.append((self.seq, m))
            self.msgs = self.msgs[-KEEP:]
            self.cond.notify_all()
        return m

    def wait(self, after, topics, timeout):
        with self.cond:
            self.cond.wait_for(lambda: self.seq > after, timeout=timeout)
            return self.seq, [m for s, m in self.msgs if s > after and m['topic'] in topics]


LINE = Line()


def fresh_for(path):
    p = path.lower()
    if p.startswith('data/') or p.endswith('.json'):
        return 20
    if p.endswith(('.html', '.js', '.css', '.webmanifest', '/')) or p == '':
        return 60
    return 7 * 86400                        # pictures, sounds, fonts


class Site:
    """The GitHub site, with a copy of each file on the tablet."""
    def __init__(self):
        self.mem, self.lock = {}, threading.Lock()
        os.makedirs(CACHE, exist_ok=True)

    def _file(self, path):
        return os.path.join(CACHE, hashlib.sha1(path.encode('utf-8')).hexdigest())

    def get(self, path):
        now = time.time()
        hit = self.mem.get(path)
        if hit is None:
            try:
                with open(self._file(path) + '.json') as f:
                    meta = json.load(f)
                with open(self._file(path), 'rb') as f:
                    hit = (f.read(), meta['ct'], meta['t'], meta.get('code', 200))
                self.mem[path] = hit
            except Exception:
                hit = None
        if hit and now - hit[2] < fresh_for(path):
            return hit
        try:
            r = urllib.request.urlopen(urllib.request.Request(SITE + path, headers={'User-Agent': 'fancave-hub'}), timeout=15)
            body, code = r.read(), r.status
            ct = r.headers.get('Content-Type') or mimetypes.guess_type(path)[0] or 'application/octet-stream'
        except urllib.error.HTTPError as e:
            if e.code == 404:
                body, code, ct = b'not found', 404, 'text/plain'
            elif hit:
                return hit
            else:
                return (b'the site is unreachable right now', 'text/plain', now, 502)
        except Exception:
            if hit:
                return hit                  # the internet blipped: serve the copy
            return (b'the site is unreachable right now', 'text/plain', now, 502)
        hit = (body, ct, now, code)
        with self.lock:
            self.mem[path] = hit
            if len(self.mem) > 400:
                self.mem.pop(next(iter(self.mem)))
        if code == 200:
            try:
                with open(self._file(path), 'wb') as f:
                    f.write(body)
                with open(self._file(path) + '.json', 'w') as f:
                    json.dump({'ct': ct, 't': now, 'code': code, 'path': path}, f)
            except Exception:
                pass
        return hit


SITE_COPY = Site()


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def handle(self):                       # a TV that stops a download halfway (it moved on): nothing to report (Dec 14: these filled the log)
        try:
            BaseHTTPRequestHandler.handle(self)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, TimeoutError):
            pass

    def log_message(self, *a):              # quiet: the lights log is for the lights
        pass

    def _send(self, code, body, ct, extra=None):
        self.send_response(code)
        self.send_header('Content-Type', ct)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-cache')
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.send_header('Content-Length', '0')
        self.end_headers()

    def _path(self):
        p = self.path
        if p.startswith('http://') or p.startswith('https://'):       # asked through a proxy: just the path
            p = '/' + p.split('://', 1)[1].split('/', 1)[-1] if '/' in p.split('://', 1)[1] else '/'
        return p.split('?')[0]

    def do_POST(self):
        path = self._path()
        if path.startswith('/hub/upload/'):
            return self._upload(path[len('/hub/upload/'):])
        if path == '/hub/bar':                                          # the bar menu (Dec 20): the remote's changes
            q = urllib.parse.parse_qs(self.path.split('?', 1)[1]) if '?' in self.path else {}
            n = int(self.headers.get('Content-Length') or 0)
            body = self.rfile.read(min(n, 65536)) if n else b''
            if n > 65536:
                self.close_connection = True
            if not HUB_CODE[0] or (q.get('code') or [''])[0].lower() != HUB_CODE[0]:
                return self._send(403, b'wrong remote code', 'text/plain')
            try:
                d = bar_change(json.loads(body.decode('utf-8', 'replace')))
            except (ValueError, TypeError, AttributeError, OSError) as e:
                return self._send(400, ('bad change: %s' % type(e).__name__).encode(), 'text/plain')
            if d is None:
                return self._send(400, b'unknown change', 'text/plain')
            LINE.post('fancave-remote-' + HUB_CODE[0], json.dumps({'cmd': 'bar', 'at': d['at']}))   # the bar screen (and other remotes): look again
            return self._send(200, json.dumps(d).encode(), 'application/json')
        if not path.startswith('/hub/'):
            return self._send(404, b'not found', 'text/plain')
        topic = path[5:].strip('/')
        n = int(self.headers.get('Content-Length') or 0)
        text = self.rfile.read(min(n, 8192)).decode('utf-8', 'replace') if n else ''
        if not topic or '/' in topic or ',' in topic:
            return self._send(400, b'bad channel', 'text/plain')
        m = LINE.post(topic, text)
        self._send(200, json.dumps(m).encode(), 'application/json')

    do_PUT = do_POST

    def _upload(self, name):
        """A celebration video from the phone remote, into media/ on the tablet (the remote code has to match)."""
        q = urllib.parse.parse_qs(self.path.split('?', 1)[1]) if '?' in self.path else {}
        n = int(self.headers.get('Content-Length') or 0)
        bad = (403, b'wrong remote code') if not HUB_CODE[0] or (q.get('code') or [''])[0].lower() != HUB_CODE[0] else \
              ((400, b'not a team video or picture (or too big)') if not MEDIA_NAME.match(name) or n < (10000 if name.endswith('.mp4') else 500) or n > (MEDIA_MAX if name.endswith('.mp4') else MEDIA_PIC_MAX) else None)
        if bad:
            if n <= MEDIA_MAX:                                       # (read it all first, so the phone gets the answer, not a dropped line)
                left = n
                while left > 0:
                    got = self.rfile.read(min(1 << 20, left))
                    if not got:
                        break
                    left -= len(got)
            else:
                self.close_connection = True
            return self._send(bad[0], bad[1], 'text/plain')
        os.makedirs(MEDIA, exist_ok=True)
        tmp = os.path.join(MEDIA, '.' + name + '.part')
        got = 0
        with open(tmp, 'wb') as f:
            while got < n:
                b = self.rfile.read(min(1 << 20, n - got))
                if not b:
                    break
                f.write(b)
                got += len(b)
        if got != n:
            os.remove(tmp)
            return self._send(400, b'upload cut off', 'text/plain')
        if not name.endswith('.mp4'):                               # (Dec 29) one picture per team: a new one replaces the old (any type, either way it faces)
            pre = name.split('-td')[0] + '-td'
            for f in os.listdir(MEDIA):
                if f != name and not f.endswith('.mp4') and MEDIA_NAME.match(f) and f.startswith(pre):
                    os.remove(os.path.join(MEDIA, f))
        os.replace(tmp, os.path.join(MEDIA, name))
        log('media: %s saved (%.1f MB)' % (name, n / 1048576.0))
        return self._send(200, json.dumps({'ok': True, 'name': name, 'size': n}).encode(), 'application/json')

    def _media(self, name):
        """A celebration video, with byte ranges (TV browsers ask for a video in pieces)."""
        pth = os.path.join(MEDIA, name)
        if not MEDIA_NAME.match(name) or not os.path.exists(pth):
            return self._send(404, b'not found', 'text/plain')
        size = os.path.getsize(pth)
        a, b = 0, size - 1
        rg = re.match(r'bytes=(\d*)-(\d*)', self.headers.get('Range') or '')
        if rg and (rg.group(1) or rg.group(2)):
            if rg.group(1):
                a = int(rg.group(1))
                b = min(int(rg.group(2)), size - 1) if rg.group(2) else size - 1
            else:
                a = max(0, size - int(rg.group(2)))
            if a > b:
                self.send_response(416)
                self.send_header('Content-Range', 'bytes */%d' % size)
                self.send_header('Content-Length', '0')
                self.end_headers()
                return
        self.send_response(206 if rg and (rg.group(1) or rg.group(2)) else 200)
        self.send_header('Content-Type', {'png': 'image/png', 'jpg': 'image/jpeg', 'webp': 'image/webp'}.get(name.rsplit('.', 1)[-1], 'video/mp4'))
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Content-Length', str(b - a + 1))
        if rg and (rg.group(1) or rg.group(2)):
            self.send_header('Content-Range', 'bytes %d-%d/%d' % (a, b, size))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'max-age=600')
        self.end_headers()
        if self.command == 'HEAD':
            return
        with open(pth, 'rb') as f:
            f.seek(a)
            left = b - a + 1
            while left > 0:
                chunk = f.read(min(1 << 18, left))
                if not chunk:
                    break
                self.wfile.write(chunk)
                left -= len(chunk)

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        path = self._path()
        if path.startswith('/hub/'):
            parts = path[5:].strip('/').split('/')
            if len(parts) == 2 and parts[1] in ('sse', 'json'):
                q = urllib.parse.parse_qs(self.path.split('?', 1)[1]) if '?' in self.path else {}
                try:
                    since = int((q.get('since') or ['0'])[0])
                except ValueError:
                    since = 0
                return self._stream(parts[0].split(','), parts[1], since)
            if parts == ['health']:
                return self._send(200, b'ok', 'text/plain')
            if parts == ['clock']:                                      # (Dec 30: the main TV a second behind on the midnight test) the tablet's time to the
                return self._send(200, json.dumps({'ms': int(time.time() * 1000)}).encode(), 'application/json')   # millisecond: the TVs set their count by it
            if parts == ['media']:                                      # the celebration videos on the tablet: {name: size}
                L = {}
                try:
                    L = {f: os.path.getsize(os.path.join(MEDIA, f)) for f in os.listdir(MEDIA) if MEDIA_NAME.match(f)}
                except OSError:
                    pass
                return self._send(200, json.dumps(L).encode(), 'application/json')
            if parts == ['rehearsal']:                                  # (Dec 26) the dress rehearsal's made-up game, for the TVs
                return self._send(200, json.dumps({'on': bool(REH[0]), 'event': REH[0]}).encode(), 'application/json')
            if parts == ['bar']:                                        # the bar menu (Dec 20)
                return self._send(200, json.dumps(bar_read()).encode(), 'application/json')
            if len(parts) == 2 and parts[0] == 'report':                # the health check (Dec 14)
                try:
                    code = parts[1][len('fancave-remote-'):] if parts[1].startswith('fancave-remote-') else ''
                    rep = HEALTH[0](code) if HEALTH[0] else {'level': 'yellow', 'game': {'soon': False}, 'items': [{'name': 'Tablet', 'level': 'yellow', 'why': 'starting'}]}
                    return self._send(200, json.dumps(rep).encode(), 'application/json')
                except Exception as e:
                    return self._send(500, ('report failed: %s' % type(e).__name__).encode(), 'text/plain')
            if len(parts) == 2 and parts[0] == 'status':                # every screen's last check-in on a channel
                return self._send(200, json.dumps(list(LINE.status.get(parts[1], {}).values())).encode(), 'application/json')
            return self._send(404, b'not found', 'text/plain')
        if path.startswith('/media/'):
            return self._media(path[len('/media/'):])
        rel = path.lstrip('/')
        if rel == '' or rel.endswith('/'):
            rel += 'index.html'
        if '..' in rel or rel.startswith(('tools/', '.')):
            return self._send(404, b'not found', 'text/plain')
        body, ct, _, code = SITE_COPY.get(rel)
        self._send(code, body, ct)

    def _stream(self, topics, kind, since=0):
        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream' if kind == 'sse' else 'application/x-ndjson')
        self.send_header('Cache-Control', 'no-cache')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Connection', 'close')
        self.end_headers()
        self.close_connection = True
        after = LINE.seq

        def out(obj):
            line = json.dumps(obj)
            self.wfile.write((('data: ' + line + '\n\n') if kind == 'sse' else (line + '\n')).encode())
            self.wfile.flush()

        try:
            if kind == 'sse':
                self.wfile.write(b': open\n\n')
                self.wfile.flush()
            else:
                out({'event': 'open', 'time': int(time.time())})
            if since:                       # a screen coming back after its line stalled: what it missed (2 minutes at most)
                since = max(since, int(time.time()) - 120)
                with LINE.cond:
                    missed = [m for _, m in LINE.msgs if m['topic'] in topics and m['time'] >= since]
                for m in missed:
                    out(m)
            while True:
                after, got = LINE.wait(after, topics, 25)
                for m in got:
                    out(m)
                if not got:                 # nothing for a while: a keepalive the page can see (like ntfy.sh's), so a screen whose
                    out({'event': 'keepalive', 'time': int(time.time())})   # line has quietly died (Wi-Fi blip) notices and reconnects
        except Exception:
            return


def hub_serve(port=8080):
    srv = ThreadingHTTPServer(('0.0.0.0', port), Handler)
    srv.daemon_threads = True
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv


NTFY = ['https://ntfy.sh/']                     # where the messages go: the tablet's own hub once it's running
HEALTH = [None]                                 # the health check's report (the lights program fills it in)
HUB_CODE = ['']                                 # the remote code: an upload to the tablet needs it
MEDIA = os.path.join(HOME, 'media')             # your own celebration videos (Dec 16): kept on the tablet only, never in the public repo
MEDIA_MAX = 120 * 1024 * 1024
MEDIA_NAME = re.compile(r'^(nfl|ncaaf)-[A-Z0-9]{2,5}-td(\.mp4|(-l)?\.(png|jpg|webp))$')   # (Dec 29) or a picture of yours for the run (-l: it faces left)
MEDIA_PIC_MAX = 6 * 1024 * 1024
BAR = os.path.join(HOME, 'bar.json')             # the bar screen's drink menu (Dec 20): kept on the tablet only, changed from the remote
BAR_LOCK = threading.Lock()


# ======================= POWER: OPEN / CLOSE THE BAR (Dec 21, Jamie) =======================
# The remote's Open the bar / Close the bar. Each screen in lights.json "screens" (python fancave_lights.py screens add ...):
#   main, stats, bar: a Chromecast with Google TV (on the left Vizio, the right Vizio, the bar monitor), run over the network
#     with adb (Termux: pkg install android-tools; on the Chromecast: Developer options > USB debugging, then "Always allow"
#     this tablet the first time). Open: wake it (it turns its TV on over HDMI-CEC) and open the page in BrowseHere.
#     Close: put it to sleep (it turns its TV off).
#   matchup: the Samsung (pip install samsungtvws; "Power On with Mobile" on, accept "Allow" on the TV the first time).
#     Open: wake it over the network (Wake-on-LAN) and start its browser (its start page is the matchup link). Close: power off.
# Nothing here is secret: the pairing keys (adb's, Samsung's token) stay in this folder on the tablet.
SCREEN_PAGE = {'main': 'index.html', 'stats': 'stats.html', 'bar': 'bar.html', 'matchup': 'matchup.html'}
SCREEN_NAME = {'main': 'Main ticker (left Vizio)', 'stats': 'Matchup Stats (right Vizio)', 'bar': 'Bar screen', 'matchup': 'Matchup screen (Samsung)'}
BROWSER_PKG = 'com.tcl.browser'                                       # BrowseHere


def my_ip():
    import socket
    try:
        s_ = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s_.connect(('8.8.8.8', 80))
        ip = s_.getsockname()[0]
        s_.close()
        return ip
    except Exception:
        return '192.168.1.100'


def screen_url(cfg, key):
    return 'http://%s:%s/%s?remote=%s' % (cfg.get('hub_address') or my_ip(), int(cfg.get('hub_port', 8080)), SCREEN_PAGE[key], str(cfg.get('remote_code') or '').lower())


def _adb(args, timeout=15):
    import subprocess
    try:
        r = subprocess.run(['adb'] + args, capture_output=True, text=True, timeout=timeout)
        return (r.stdout + r.stderr).strip()
    except FileNotFoundError:
        return 'NO_ADB'
    except Exception as e:
        return 'ERR %s' % e


def adb_ports(ip, lo=30000, hi=50000, wait=0.35):
    """(Dec 27) Termux's adb has no mDNS ("mdns is not supported by this version of adb"), so find the Chromecast's
    wireless-debugging port the plain way: knock on every port it could be (Android picks one between about 30000 and
    50000) and list the ones that answer. Only this one Chromecast on the home network, a few seconds, and only when its
    5555 is closed (at most every 10 minutes)."""
    async def knock(port, sem, found):
        async with sem:
            try:
                r, w = await asyncio.wait_for(asyncio.open_connection(ip, port), wait)
                found.append(port)
                w.close()
            except Exception:
                pass
    async def scan():
        sem, found = asyncio.Semaphore(300), []
        await asyncio.gather(*[knock(p, sem, found) for p in range(lo, hi)])
        return sorted(found)
    def run():
        return asyncio.run(scan())
    try:
        asyncio.get_running_loop()
        with concurrent.futures.ThreadPoolExecutor(1) as ex:             # (called from the hub's own loop: scan in a thread)
            return ex.submit(run).result()
    except RuntimeError:
        return run()


def adb_reopen(host):
    """(Dec 26) A Chromecast that restarted closes port 5555 until it's opened again by hand (Wireless debugging > the port it
    shows > adb connect > adb tcpip 5555). Its Wireless debugging also announces that port on the network (mDNS), so the
    tablet can find it, connect and reopen 5555 by itself. Needs Wireless debugging left on and the tablet paired (both
    already true here). Returns (ok, words)."""
    ip = host.split(':')[0]
    out = _adb(['mdns', 'services'], 10)
    if out == 'NO_ADB':
        return False, 'adb missing'
    ports = re.findall(r'_adb-tls-connect\._tcp\.?\s+' + re.escape(ip) + r':(\d+)', out)
    if not ports:                                                      # no mDNS in Termux's adb (Dec 27): knock on the ports instead
        t0 = time.time()
        open_ = [p for p in adb_ports(ip) if p != 5555]
        log('  %s: open ports %s (%.0f s)' % (ip, open_ or 'none', time.time() - t0))
        for p in open_:
            c = _adb(['connect', '%s:%d' % (ip, p)], 8)
            if 'connected' in c and 'failed' not in c and 'unable' not in c:
                ports = [str(p)]
                break
            _adb(['disconnect', '%s:%d' % (ip, p)], 5)
        if not ports:
            return False, ("no wireless-debugging port answering (is Wireless debugging still on? it can turn off after a restart)" if not open_ else
                           'ports %s answer but adb won\'t connect (paired? Wireless debugging > Paired devices should list the tablet)' % open_)
    dev = '%s:%s' % (ip, ports[-1])
    c = _adb(['connect', dev], 10)
    if 'authenticate' in c or 'unauthorized' in c:
        return False, 'the tablet is no longer paired with it: pair again (Wireless debugging > Pair device with pairing code)'
    if 'connected' not in c or 'failed' in c or 'unable' in c:
        return False, 'found port %s but it refused (%s)' % (ports[-1], c[:60])
    _adb(['-s', dev, 'tcpip', '5555'], 10)
    time.sleep(3)
    c2 = _adb(['connect', ip + ':5555'], 10)
    if 'connected' in c2 and 'failed' not in c2 and 'unable' not in c2:
        return True, 'reopened port 5555 (found it on %s)' % ports[-1]
    return False, 'connected on %s but 5555 still closed (%s)' % (ports[-1], c2[:60])


# ======================= WHAT EACH CHROMECAST IS ON (Dec 26, Jamie) =======================
# Some days the Vizios play games (YouTube TV) and only the matchup screen runs the ticker. Every 30 s the hub asks each
# Chromecast in "screens" (main, stats, bar) which app is in front, over the same adb as Open the bar: BrowseHere = its
# ticker page; another app = watching (YouTube TV, ESPN...); asleep = off. The remote shows it, can override it, and
# Open the bar leaves a TV that's playing something alone.
TV_APPS = {'com.google.android.youtube.tvunplugged': 'YouTube TV', 'com.google.android.youtube.tv': 'YouTube', 'com.espn.gtv': 'ESPN',
           'com.espn.score_center': 'ESPN', 'com.espn.androidtv': 'ESPN', 'com.netflix.ninja': 'Netflix', 'com.amazon.amazonvideo.livingroom': 'Prime Video',
           'com.peacocktv.peacockandroid': 'Peacock', 'com.cbs.ott': 'Paramount+', 'com.hulu.livingroomplus': 'Hulu', 'com.disney.disneyplus': 'Disney+',
           'com.wbd.stream': 'Max', 'com.hbo.hbonow': 'Max', 'com.gotv.nflgamecenter.us.lite': 'NFL', 'com.nfl.gamepass': 'NFL+', 'com.foxsports.android.foxsportsgo': 'FOX Sports',
           'com.fox.foxone': 'FOX One', 'com.foxsports.videogo': 'FOX Sports', 'com.nbaimd.gametime.nba2011': 'NBA', 'com.bamnetworks.mobile.android.gameday.atbat': 'MLB',
           'com.google.android.apps.youtube.music': 'YouTube Music', 'com.spotify.tv.android': 'Spotify', 'com.plexapp.android': 'Plex', 'com.sling': 'Sling TV',
           'com.fubo.firetv.screen': 'Fubo', 'tv.fubo.mobile': 'Fubo', 'com.apple.atve.androidtv.appletv': 'Apple TV'}
TV_IDLE = ('com.google.android.apps.tv.launcherx', 'com.google.android.tvlauncher', 'com.google.android.leanbacklauncher', 'com.google.android.backdrop',
           'com.google.android.apps.tv.dreamx')


def tv_front(host):
    """(use, app) for a Chromecast: ('ticker', ''), ('watching', 'YouTube TV'), ('idle', 'Home screen'), ('asleep', ''), or ('?', why)."""
    dev = host if ':' in host else host + ':5555'
    out = _adb(['connect', dev], 10)
    if out == 'NO_ADB':
        return '?', 'adb missing'
    if 'connected' not in out or 'unable' in out or 'failed' in out:
        return '?', 'not reachable'
    if 'offline' in _adb(['-s', dev, 'get-state'], 8):
        return '?', 'not reachable'
    pw = _adb(['-s', dev, 'shell', 'dumpsys power | grep -m1 mWakefulness='], 10)
    if re.search(r'mWakefulness=(Asleep|Dozing)', pw or ''):
        return 'asleep', ''
    t = _adb(['-s', dev, 'shell', 'dumpsys activity activities | grep -m1 -E "topResumedActivity|mResumedActivity"'], 12)
    m = re.search(r' u0 ([\w.]+)/', t or '')
    if not m:
        return '?', 'no answer'
    pkg = m.group(1)
    if pkg == BROWSER_PKG:
        return 'ticker', ''
    if pkg in TV_IDLE or re.search(r'Dreaming', pw or ''):
        return 'idle', 'Home screen' if pkg != 'com.google.android.backdrop' else 'Screensaver'
    return 'watching', TV_APPS.get(pkg) or pkg.split('.')[-1].replace('_', ' ').title()


# ======================= DRESS REHEARSAL (Dec 26, Jamie: before the playoffs) =======================
# The remote's gear menu > Dress rehearsal plays a scripted, made-up Packers at Bears Wild Card game for about 5 minutes.
# It goes into the tablet's own NFL scores (so the lights run their real code: glow, red zone, touchdowns, the win) and the
# tablet serves it at /hub/rehearsal (so the TVs run theirs: the kickoff alert, the red zone, the touchdown package, a score
# taken back, halftime with who gets the ball, the final, a CLINCHED-style banner). Every screen shows DRESS REHEARSAL.
REH = [None]                                                           # the made-up game right now (an ESPN-style event), or None
REH_ID = '990077'
REH_SCRIPT = [   # (seconds in, state, period, clock s, CHI, GB, ball 'CHI'/'GB'/'', down text, red zone, last play, extra)
    (0, 'pre', 0, 900, 0, 0, '', '', False, '', None),
    (30, 'in', 1, 900, 0, 0, 'CHI', '1st & 10 at CHI 25', False, 'J.Ramirez kicks 65 yards from GB 35 to end zone, Touchback.', None),
    (55, 'in', 1, 700, 0, 0, 'CHI', '2nd & 4 at GB 34', False, 'C.Williams pass short right to R.Odunze for 6 yards.', None),
    (75, 'in', 1, 545, 0, 0, 'CHI', '1st & Goal at GB 8', True, "D.Swift up the middle to GB 8 for 11 yards.", None),
    (95, 'in', 1, 501, 7, 0, '', '', False, 'C.Williams pass short left to R.Odunze for 8 yards, TOUCHDOWN.', None),
    (115, 'in', 2, 370, 7, 0, 'GB', '1st & 10 at CHI 40', False, 'J.Jacobs left end to CHI 40 for 9 yards.', None),
    (130, 'in', 2, 242, 7, 6, '', '', False, 'J.Love pass deep right to C.Watson for 40 yards, TOUCHDOWN.', None),
    (150, 'in', 2, 242, 7, 0, 'GB', '2nd & 10 at CHI 40', False, 'REVERSED: after review, the pass is incomplete.', None),
    (165, 'in', 2, 185, 7, 0, 'GB', '3rd & 10 at CHI 40', False, 'J.Love sacked at CHI 46 for -6 yards (M.Sweat).', None),
    (175, 'half', 2, 0, 7, 0, '', '', False, 'End of 2nd half.', None),
    (205, 'in', 3, 900, 7, 0, '', '', False, '', None),
    (220, 'in', 4, 118, 7, 0, 'CHI', '1st & 10 at GB 14', True, 'C.Williams scrambles right to GB 14 for 12 yards.', None),
    (235, 'in', 4, 72, 14, 0, '', '', False, 'D.Swift right tackle for 14 yards, TOUCHDOWN.', None),
    (255, 'post', 4, 0, 14, 0, '', '', False, '', None),
    (265, 'post', 4, 0, 14, 0, '', '', False, '', 'clinch'),
    (300, 'end', 0, 0, 0, 0, '', '', False, '', None),
]


def reh_event(t0, row):
    _, st, per, clk, chi, gb, ball, dd, rz, lp, _x = row
    team = lambda i, ab, loc, nm, c, a: {'id': i, 'uid': 's:20~l:28~t:' + i, 'abbreviation': ab, 'location': loc, 'name': nm, 'displayName': loc + ' ' + nm,
                                          'shortDisplayName': nm, 'color': c, 'alternateColor': a, 'logo': 'https://a.espncdn.com/i/teamlogos/nfl/500/%s.png' % ab.lower()}
    kick = t0 + (240 if st == 'pre' else -30 - 900)
    det = {'pre': 'Kickoff in 4 min', 'in': '%d:%02d - %s Quarter' % (clk // 60, clk % 60, ['', '1st', '2nd', '3rd', '4th'][per] if per else ''),
           'half': 'Halftime', 'post': 'Final'}.get(st, '')
    sit = None
    if ball:
        sit = {'possession': '3' if ball == 'CHI' else '9', 'downDistanceText': dd, 'shortDownDistanceText': dd.split(' at ')[0], 'possessionText': dd.split(' at ')[-1],
               'isRedZone': bool(rz), 'down': 1, 'distance': 10, 'yardLine': 85 if rz else 50, 'homeTimeouts': 3, 'awayTimeouts': 3}
    if lp:
        sit = sit or {}
        sit['lastPlay'] = {'text': lp, 'type': {'text': 'Passing Touchdown' if 'TOUCHDOWN' in lp else 'Rush'}, 'team': {'id': '3' if (chi and 'Odunze' in lp or 'Swift' in lp) else '9'}}
    state = 'pre' if st == 'pre' else ('post' if st == 'post' else 'in')
    return {'id': REH_ID, 'uid': 's:20~l:28~e:' + REH_ID, 'date': time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime(kick)), 'name': 'Green Bay Packers at Chicago Bears',
            'shortName': 'GB @ CHI', 'season': {'year': 2026, 'type': 3, 'slug': 'post-season'}, 'week': {'number': 1},
            'status': {'clock': clk, 'displayClock': '%d:%02d' % (clk // 60, clk % 60), 'period': per,
                       'type': {'state': state, 'completed': st == 'post', 'name': {'pre': 'STATUS_SCHEDULED', 'half': 'STATUS_HALFTIME', 'post': 'STATUS_FINAL'}.get(st, 'STATUS_IN_PROGRESS'),
                                'detail': det, 'shortDetail': det, 'description': 'Halftime' if st == 'half' else det}},
            'competitions': [{'id': REH_ID, 'date': time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime(kick)), 'neutralSite': False, 'conferenceCompetition': True,
                              'venue': {'fullName': 'Soldier Field', 'address': {'city': 'Chicago', 'state': 'IL'}, 'indoor': False},
                              'competitors': [{'id': '3', 'homeAway': 'home', 'score': str(chi), 'team': team('3', 'CHI', 'Chicago', 'Bears', '0b162a', 'c83803'), 'records': [{'summary': '12-5'}]},
                                              {'id': '9', 'homeAway': 'away', 'score': str(gb), 'team': team('9', 'GB', 'Green Bay', 'Packers', '204e32', 'ffb612'), 'records': [{'summary': '10-7'}]}],
                              'notes': [{'type': 'event', 'headline': 'NFC Wild Card Playoffs - DRESS REHEARSAL'}],
                              'broadcasts': [{'market': 'national', 'names': ['FOX']}], 'situation': sit or {},
                              'status': {'clock': clk, 'displayClock': '%d:%02d' % (clk // 60, clk % 60), 'period': per, 'type': {'state': state, 'completed': st == 'post', 'detail': det}}}]}


def gtv(host, act, url=''):
    """A Chromecast with Google TV: 'open' (wake + the page in BrowseHere) or 'close' (sleep). Returns (ok, words)."""
    dev = host if ':' in host else host + ':5555'
    out = _adb(['connect', dev])
    if out == 'NO_ADB':
        return False, 'adb is missing on the tablet: pkg install android-tools'
    if 'connected' not in out or 'unable' in out or 'failed' in out:
        # (Dec 27: Jamie's test showed a restarted Chromecast turns Wireless debugging off, so there's no port to find; the
        # automatic search only cost a minute. It's off unless "auto_reopen": true in lights.json.)
        why = 'restarted? turn on Wireless debugging on it, then: python fancave_lights.py screens fix <name> <port it shows>'
        if load_cfg().get('auto_reopen'):
            ok, why = adb_reopen(host)
            log('  %s: 5555 closed; %s' % (host, why))
            if ok:
                why = ''
        if why:
            return False, 'not reachable (%s): %s' % (out[:60], why)
    st = _adb(['-s', dev, 'get-state'])
    if 'unauthorized' in st:
        return False, 'waiting for "Allow USB debugging" on the TV: pick Always allow, then try again'
    if act == 'close':
        _adb(['-s', dev, 'shell', 'input', 'keyevent', 'KEYCODE_SLEEP'])
        return True, 'asleep (its TV goes off)'
    _adb(['-s', dev, 'shell', 'input', 'keyevent', 'KEYCODE_WAKEUP'])
    _adb(['-s', dev, 'shell', 'cmd', 'hdmi_control', 'onetouchplay'])   # tells its TV (over CEC) to turn on and switch to it
    time.sleep(4)
    o = _adb(['-s', dev, 'shell', 'am', 'start', '-a', 'android.intent.action.VIEW', '-d', url, BROWSER_PKG], 20)
    if 'Error' in o or 'not found' in o.lower():                      # (BrowseHere didn't take the link: just open it, it keeps its page)
        _adb(['-s', dev, 'shell', 'monkey', '-p', BROWSER_PKG, '-c', 'android.intent.category.LAUNCHER', '1'], 20)
        return True, 'awake, BrowseHere opened (it didn\'t take the link: %s)' % o[:60]
    # Dec 23: the bar's Chromecast said "page open" but its screen was black, and later Google TV's home screen was in front.
    # So it checks what's actually in front a few seconds later, opens the page once more if BrowseHere isn't, and says
    # what it found (so the log shows which it was).
    def front():
        t = _adb(['-s', dev, 'shell', 'dumpsys', 'activity', 'activities'], 20)
        m = re.search(r'(?:topResumedActivity|mResumedActivity)[^\n]*? u0 ([\w.]+)/', t or '')
        return m.group(1) if m else '?'
    time.sleep(6)
    f = front()
    if f == BROWSER_PKG:
        return True, 'awake, page open (checked)'
    _adb(['-s', dev, 'shell', 'input', 'keyevent', 'KEYCODE_WAKEUP'])
    _adb(['-s', dev, 'shell', 'am', 'start', '-a', 'android.intent.action.VIEW', '-d', url, BROWSER_PKG], 20)
    time.sleep(5)
    f2 = front()
    if f2 == BROWSER_PKG:
        return True, 'awake, page open (on the second try: %s was in front)' % f
    return True, 'awake, but %s is in front, not BrowseHere' % f2


def samsung_info(host):
    try:
        with urllib.request.urlopen('http://%s:8001/api/v2/' % host, timeout=4) as r:
            return (json.loads(r.read().decode()) or {}).get('device') or {}
    except Exception:
        return None


def wol(mac):
    import socket
    m = re.sub(r'[^0-9a-fA-F]', '', mac or '')
    if len(m) != 12:
        return False
    pkt = bytes.fromhex('ff' * 6 + m * 16)
    s_ = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s_.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    for _ in range(3):
        for dst in ('255.255.255.255', '.'.join(my_ip().split('.')[:3] + ['255'])):
            try:
                s_.sendto(pkt, (dst, 9))
            except Exception:
                pass
        time.sleep(0.3)
    s_.close()
    return True


SAMSUNG_TOKEN = os.path.join(HOME, 'samsung-token.txt')             # its pairing key: on the tablet only


def samsung_key(host, key, timeout=30):
    """Press a key on the Samsung over its remote API. The first time it asks "Allow" on the screen; the key it hands back
    is kept in samsung-token.txt so it never asks again. Tries the secure port (8002) first, then the plain one (8001)."""
    try:
        from samsungtvws import SamsungTVWS
    except ImportError:
        return False, 'samsungtvws is missing on the tablet: pip install samsungtvws'
    err = ''
    for port in (8002, 8001):
        try:
            tv = SamsungTVWS(host=host, port=port, token_file=SAMSUNG_TOKEN, name='FanCave', timeout=timeout)
            tv.open()
            if key:
                tv.send_key(key)
            try: tv.close()
            except Exception: pass
            return True, 'ok (port %d%s)' % (port, ', paired' if os.path.exists(SAMSUNG_TOKEN) else '')
        except Exception as e:
            err += ' %d: %s %s' % (port, type(e).__name__, str(e)[:60])
    return False, 'didn\'t answer:%s' % err


def samsung_tv(host, timeout=15):
    """A connection to the Samsung's remote API with the kept pairing key (the secure port, then the plain one)."""
    from samsungtvws import SamsungTVWS
    last = None
    for port in (8002, 8001):
        try:
            tv = SamsungTVWS(host=host, port=port, token_file=SAMSUNG_TOKEN, name='FanCave', timeout=timeout)
            tv.open()
            return tv
        except Exception as e:
            last = e
    raise last


def _app_list(tv, secs=12):
    """The Samsung's installed apps, or [] if it doesn't answer in secs (Dec 21: on the M5 monitor the request can hang)."""
    import threading
    box = []
    t = threading.Thread(target=lambda: box.append(tv.app_list() or []), daemon=True)
    t.start()
    t.join(secs)
    return box[0] if box else []


def samsung_apps(host):
    tv = samsung_tv(host)
    try:
        return [(a.get('name') or '', a.get('appId') or '') for a in _app_list(tv)]
    finally:
        try: tv.close()
        except Exception: pass


# Its web browser: the built-in one (org.tizen.browser), and Samsung Internet on 2020-and-later models. Dec 21: the list had
# 3201907018807 in it, which is NETFLIX, not the browser: that's what kept opening on the Samsung.
SAMSUNG_BROWSERS = ('org.tizen.browser', '3202010022079')
NOT_BROWSER = {'3201907018807', '11101200001'}                      # Netflix (newer, older)


def samsung_browser(cfg, host, url):
    """Its web browser, on the matchup page (Dec 21: on Jamie's M5 monitor the old launch call did nothing, and it woke up
    on Netflix). Finds the browser in its own app list (kept as samsung_browser), opens it with the link; the plain
    launch calls after, in case that one isn't taken."""
    try:
        from samsungtvws import SamsungTVWS  # noqa
    except ImportError:
        return False, 'samsungtvws is missing on the tablet: pip install samsungtvws'
    try:
        import urllib3
        urllib3.disable_warnings()                                     # (its own certificate: the warning is just noise)
    except Exception:
        pass
    try:
        tv = samsung_tv(host)
    except Exception as e:
        return False, 'its remote API didn\'t answer (%s): run screens pair matchup' % type(e).__name__
    try:
        bid = cfg.get('samsung_browser')
        if bid in NOT_BROWSER:                                           # (a wrong one kept on Dec 21: Netflix)
            bid = None
            save_key('samsung_browser', '')
            cfg['samsung_browser'] = ''
        if not bid:
            try:
                for a in _app_list(tv):
                    nm = (a.get('name') or '').lower()
                    if ('internet' in nm or 'browser' in nm) and a.get('appId') not in NOT_BROWSER:
                        bid = a.get('appId')
                        break
            except Exception:
                pass
            if bid:
                save_key('samsung_browser', bid)
                cfg['samsung_browser'] = bid
        tried = [bid] if bid else []
        for app in tried + [x for x in SAMSUNG_BROWSERS if x != bid]:
            try:
                tv.rest_app_run(app)                                     # opens it (an error if it isn't there)
                time.sleep(2)
                tv.run_app(app, 'NATIVE_LAUNCH' if app == 'org.tizen.browser' else 'DEEP_LINK', url)   # and the page
                if cfg.get('samsung_browser') != app:
                    save_key('samsung_browser', app)                     # (the one it took: no app list next time)
                    cfg['samsung_browser'] = app
                return True, 'browser open (%s)' % app
            except Exception:
                continue
        app = bid or 'org.tizen.browser'
        tv.run_app(app, 'NATIVE_LAUNCH' if app == 'org.tizen.browser' else 'DEEP_LINK', url)
        return True, 'browser asked to open (%s); if it didn\'t, run: python fancave_lights.py screens apps matchup' % app
    except Exception as e:
        return False, 'the browser didn\'t open (%s)' % type(e).__name__
    finally:
        try: tv.close()
        except Exception: pass


def samsung_moved(cfg, host):
    """(Dec 28) The Samsung isn't answering at host: look for it by its hardware address (samsung_mac). Saves and returns its
    new address, or None (not found: off, or really gone)."""
    nh = find_samsung(cfg.get('samsung_mac'))
    if not nh or nh == host:
        return None
    sc = dict(cfg.get('screens') or {})
    sc['matchup'] = nh
    cfg['screens'] = sc
    save_key('screens', sc)
    log('Samsung: moved from %s to %s: using the new address (an address reservation in the Orbi keeps it put)' % (host, nh))
    return nh


def samsung(cfg, host, act):
    """The Samsung: 'open' (wake + browser) or 'close' (off). Returns (ok, words)."""
    info = samsung_info(host)
    if not info and cfg.get('samsung_mac'):                           # (Dec 28) on, but at a new address? (off: a few seconds' look, then on as before)
        nh = samsung_moved(cfg, host)
        if nh:
            host, info = nh, samsung_info(nh)
    if info and info.get('wifiMac') and cfg.get('samsung_mac') != info.get('wifiMac'):
        save_key('samsung_mac', info.get('wifiMac'))                  # (learned while it's on, for waking it later)
        cfg['samsung_mac'] = info.get('wifiMac')
    on = bool(info) and str(info.get('PowerState') or 'on').lower() == 'on'
    if act == 'close':
        if not on:
            return True, 'already off'
        try:
            from samsungtvws import SamsungTVWS
        except ImportError:
            return False, 'samsungtvws is missing on the tablet: pip install samsungtvws'
        ok, words = samsung_key(host, 'KEY_POWER', 30)
        return (True, 'off') if ok else (False, words)
    if not on:
        if not wol(cfg.get('samsung_mac')):
            return False, 'off, and its network address isn\'t known yet: turn it on once by hand while the tablet runs'
        for k in range(20):
            time.sleep(1.5)
            info = samsung_info(host)
            if not info and k == 8:                                   # (Dec 28) woke up (it wakes by hardware address) but somewhere else?
                nh = samsung_moved(cfg, host)
                if nh:
                    host, info = nh, samsung_info(nh)
            if info and str(info.get('PowerState') or 'on').lower() == 'on':
                break
        else:
            return False, 'didn\'t wake: check Power On with Mobile in its settings'
        time.sleep(3)
    ok, words = samsung_browser(cfg, host, screen_url(cfg, 'matchup'))
    if ok and not on and cfg.get('samsung_browser') and cfg['samsung_browser'] not in NOT_BROWSER:
        # Dec 21: just after waking, the M5 monitor starts its own app (Netflix) about 20 seconds in, over the browser.
        # So the browser is brought back to the front a few times in the first minute (no new page, just to the front).
        for wait in (25, 20, 20):
            time.sleep(wait)
            try:
                samsung_tv(host).rest_app_run(cfg['samsung_browser'])
            except Exception:
                pass
        words += ', kept in front'
    return True, ('on, ' + words) if ok else 'on, but ' + words


def power_screen(cfg, key, act):
    host = (cfg.get('screens') or {}).get(key)
    if not host:
        return None, 'not set up'
    if key == 'matchup':
        return samsung(cfg, host, act)
    return gtv(host, act, screen_url(cfg, key))



def bar_read():
    try:
        with open(BAR) as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def bar_clean(menu):
    """A menu from the phone: sections of drink names (a name, or {n, note}), checked and trimmed."""
    out = []
    for sec in (menu.get('sections') or [])[:16]:
        if not isinstance(sec, dict) or not str(sec.get('name') or '').strip():
            continue
        items = []
        for it in (sec.get('items') or [])[:40]:
            if isinstance(it, dict):
                n, note = str(it.get('n') or '').strip()[:48], str(it.get('note') or '').strip()[:48]
            else:
                n, note = str(it or '').strip()[:48], ''
            if n and n not in [x['n'] for x in items]:
                items.append({'n': n, 'note': note} if note else {'n': n})
        out.append({'name': str(sec['name']).strip()[:32], 'items': items, 'strip': bool(sec.get('strip')), 'note': str(sec.get('note') or '').strip()[:48]})
    return out


def bar_mark(mk):
    """The bar's mark from the remote ({vb, paths: [{d, fill, rule, stroke, w}]}): only path drawing commands get through."""
    if not isinstance(mk, dict) or not isinstance(mk.get('paths'), list):
        return None
    vb = str(mk.get('vb') or '')
    if not re.match(r'^-?[0-9.]+ -?[0-9.]+ [0-9.]+ [0-9.]+$', vb):
        return None
    out = []
    for x in mk['paths'][:8]:
        if not isinstance(x, dict):
            continue
        dd = str(x.get('d') or '')
        if not dd or len(dd) > 20000 or not re.match(r'^[MCLQSZmclqsz0-9 .,\-]+$', dd):
            return None
        q = {'d': dd, 'stroke': x.get('stroke', True) is not False}
        try:
            if x.get('fill') is not None:
                q['fill'] = max(0.0, min(1.0, float(x['fill'])))
            if x.get('w') is not None:
                q['w'] = max(0.5, min(12.0, float(x['w'])))
        except (TypeError, ValueError):
            return None
        if x.get('rule') == 'evenodd':
            q['rule'] = 'evenodd'
        out.append(q)
    if not out:
        return None
    try:
        sw = max(0.5, min(12.0, float(mk.get('sw') or 3)))
    except (TypeError, ValueError):
        sw = 3.0
    res = {'vb': vb, 'paths': out, 'sw': sw, 'name': str(mk.get('name') or '')[:40]}
    sp = mk.get('split')                                              # (Jan 1 2027) where the hand ends and the lips begin, for the shh animation
    if isinstance(sp, dict):                                          # on the bar screen: two outlines, numbers only
        ok = {}
        for k in ('hand', 'shadow'):
            v = str(sp.get(k) or '')
            if v and len(v) <= 2000 and re.match(r'^[0-9 .,\-]+$', v):
                ok[k] = v
        if 'hand' in ok:
            res['split'] = ok
    return res


def bar_change(m):
    """One change from the remote: load a whole menu, the special, the drink of the day, a drink out / back, add or remove one."""
    with BAR_LOCK:
        d = bar_read()
        d.setdefault('sections', [])
        d.setdefault('out', [])
        act = m.get('act')
        names = lambda: [it['n'] for sec in d['sections'] for it in sec['items']]
        if act == 'load' and isinstance(m.get('menu'), dict):
            d['sections'] = bar_clean(m['menu'])
            d['zero'] = bool(m['menu'].get('zero'))
            d['out'] = [n for n in d['out'] if n in names()]
        elif act == 'mark':                                           # the bar's mark (Dec 21): a drawing kept on the tablet only (it can be personal)
            mk = bar_mark(m.get('mark'))
            if mk:
                d['mark'] = mk
            else:
                d.pop('mark', None)                                   # back to the top hat
        elif act == 'name':                                           # the bar's name (Dec 20)
            d['name'] = str(m.get('text') or '').strip()[:40]
        elif act == 'special':
            d['special'] = str(m.get('text') or '').strip()[:80]
        elif act == 'dotd':
            d['dotd'] = str(m.get('name') or '').strip()[:48]
        elif act == 'out':
            n = str(m.get('name') or '')
            d['out'] = [x for x in d['out'] if x != n] + ([n] if m.get('on') and n in names() else [])
        elif act == 'add':
            n, sn = str(m.get('name') or '').strip()[:48], str(m.get('section') or '').strip()[:32]
            if n and sn and n not in names():
                sec = next((x for x in d['sections'] if x['name'].lower() == sn.lower()), None)
                if not sec:
                    sec = {'name': sn, 'items': [], 'strip': bool(m.get('strip')), 'note': ''}
                    d['sections'].append(sec)
                sec['items'].append({'n': n})
        elif act == 'remove':
            n = str(m.get('name') or '')
            for sec in d['sections']:
                sec['items'] = [it for it in sec['items'] if it['n'] != n]
            d['sections'] = [sec for sec in d['sections'] if sec['items']]
            d['out'] = [x for x in d['out'] if x != n]
            if d.get('dotd') == n:
                d['dotd'] = ''
        else:
            return None
        d['at'] = int(time.time() * 1000)
        tmp = BAR + '.part'
        with open(tmp, 'w') as f:
            json.dump(d, f, indent=1)
        os.replace(tmp, BAR)
        return d


def clip_file(lg, ab):
    """Your celebration video for this team's touchdowns, if one is on the tablet (media/nfl-CHI-td.mp4), else ''."""
    nm = '%s-%s-td.mp4' % (lg, str(ab).upper())
    pth = os.path.join(MEDIA, nm)
    return nm if MEDIA_NAME.match(nm) and os.path.exists(pth) and os.path.getsize(pth) > 10000 else ''


CLIP_HITS = {                                   # the lights on the song's sung beats (Dec 16: the song Jamie put over the Bears video), seconds from the start
    'nfl-CHI-td': {'len': 7.7, 'accent': [3.15, 4.9, 5.36, 6.65],
                   'hits': [0.32, 0.52, 0.7, 0.89, 1.22, 1.41, 1.69, 1.88, 2.16, 2.32, 2.72, 2.97, 3.15, 3.47, 3.63, 3.88, 4.05, 4.5, 4.71, 4.9,
                            5.13, 5.36, 5.59, 5.78, 6.04, 6.22, 6.45, 6.65, 6.97, 7.3]},
}


def hits_show(h, dark, lite):
    """A color swap on every sung beat (a white flash on the big ones), timed from the clip's start."""
    T = sorted(float(x) for x in h.get('hits') or [] if 0 <= float(x) < float(h.get('len') or 60))
    acc = [float(x) for x in h.get('accent') or []]
    end = float(h.get('len') or (T[-1] + 0.4 if T else 1))
    out = []
    if T and T[0] > 0.05:
        out.append(([dark], T[0], 100, 0))
    for i, t in enumerate(T):
        nxt = T[i + 1] if i + 1 < len(T) else end
        if any(abs(t - a) < 0.05 for a in acc):
            out.append((['ffffff'], min(0.12, nxt - t), 100, 0))   # a big beat: white for a blink, then the color
            out.append(([lite if i % 2 == 0 else dark], max(0.02, nxt - t - 0.12), 100, 0))
        else:
            out.append(([lite if i % 2 == 0 else dark], nxt - t, 100, 0))
    return out


def clip_show(c1, c2, nm=''):
    """The lights to the video's beat. The Bears clip (Dec 16): TOUCHDOWN holds for about half a second, then flickers 5 times,
    every 1.453 s, 5 times over, then one last hold (7.7 s). The hold is the team's dark color, each flicker swaps colors.
    A media/<name>.json next to a video can give its own: {"period": 1.453, "cycles": 5, "hold": 0.53, "flicks": 5, "flick": 0.2, "end": 0.43}"""
    r = {'period': 1.4533, 'cycles': 5, 'hold': 0.533, 'flicks': 5, 'flick': 0.2, 'end': 0.43}
    side = {}
    try:
        with open(os.path.join(MEDIA, nm.replace('.mp4', '.json'))) as f:
            side = json.load(f)
        r.update({k: float(v) for k, v in side.items() if k in r})
    except Exception:
        pass
    a, b = c1 or 'ffffff', c2 or 'ffffff'
    hh, ss = hsv_of(a)
    dark, lite = (b, a) if (ss > 50 and 10 <= hh <= 45) else (a, b)    # an orange first color (the Bears): the hold in the blue
    h = side if side.get('hits') else CLIP_HITS.get(nm.replace('.mp4', ''))
    if h:                                                             # a song over it: its sung beats, not the video's flashes
        return hits_show(h, dark, lite) + [([lite, dark, lite, dark], 1.2, 90, 400), ([dark, lite, dark, lite], 1.2, 90, 400)]
    out = []
    n = int(r['flicks'])
    for _ in range(int(r['cycles'])):                                 # each change lands on the video's: the hold, then a swap on every flicker
        out.append(([dark], r['hold'], 100, 0))
        for j in range(n):
            last = r['period'] - r['hold'] - (n - 1) * r['flick']       # (the last flicker runs up to the next hold)
            out.append(([lite if j % 2 == 0 else dark], r['flick'] if j < n - 1 else max(0.1, last), 100, 0))
    out.append(([dark], r['end'], 100, 0))
    return out + [([lite, dark, lite, dark], 1.2, 90, 400), ([dark, lite, dark, lite], 1.2, 90, 400)]


# ---------------------------------------------------------------- games
def get_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 fancave-lights'})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)


def tell_screens(cfg, info):
    """The TVs: this show is for this game (a note on ntfy.sh that the ticker listens for). Never holds up the lights."""
    code = str(cfg.get('remote_code') or '').lower()
    ch = ('fancave-lights-' + code) if re.match(r'^[a-z0-9]{6,24}$', code) else cfg.get('screen_channel')   # private when there's a remote code
    if not info or not cfg.get('screen_follow') or not ch:
        return
    try:
        req = urllib.request.Request(NTFY[0] + ch, data=json.dumps(info).encode(),
                                     headers={'User-Agent': 'fancave-lights'}, method='POST')
        urllib.request.urlopen(req, timeout=8).read()
        log('screens told:', info.get('lg'), info.get('away'), '@', info.get('home'))
    except Exception as e:
        log('screens not told:', type(e).__name__, e)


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


def clock_secs(comp):
    try:
        m, _, sec = str(comp['status'].get('displayClock', '')).partition(':')
        return int(m) * 60 + int(float(sec or 0))
    except (ValueError, KeyError, TypeError):
        return -1


def at_break(comp):
    """Halftime or between quarters: nobody is driving, whatever the last play left in ESPN's situation (Dec 16: South Alabama's
    red zone at the end of the half kept the bar lights in its colors all through halftime)."""
    st = (comp.get('status') or {}).get('type') or {}
    return str(st.get('name') or '') in ('STATUS_HALFTIME', 'STATUS_END_PERIOD') or 'half' in str(st.get('description') or '').lower()


def knock_port(ip, port, timeout=2.0):
    import socket
    try:
        with socket.create_connection((ip, port), timeout):
            return True
    except Exception:
        return False


def phone_post(topic, title, body, tags='', prio='default'):
    """(Dec 30) a note to Jamie's phone: the ntfy app, subscribed to a private channel whose name lives only in lights.json."""
    if not topic:
        return False, 'no channel'
    try:
        rq = urllib.request.Request('https://ntfy.sh/' + topic, data=body.encode('utf-8'), method='POST',
                                    headers={'Title': title.encode('ascii', 'replace').decode(), 'Tags': tags, 'Priority': prio})
        with urllib.request.urlopen(rq, timeout=15) as r:
            return r.status == 200, 'sent'
    except Exception as e:
        return False, type(e).__name__


def long_break(lg, comp):
    """(Dec 30, Jamie) halftime, or a hockey intermission: time to refill (not the short breaks between quarters)."""
    st = (comp.get('status') or {}).get('type') or {}
    nm = str(st.get('name') or '')
    if nm == 'STATUS_HALFTIME' or 'halftime' in str(st.get('description') or '').lower():
        return True
    per = int((comp.get('status') or {}).get('period') or 0)
    return lg == 'nhl' and nm == 'STATUS_END_PERIOD' and per in (1, 2)


def crunch_level(lg, per, secs, margin):
    """(Dec 30, Jamie) how tight a game is late: 0 calm (early, or a blowout), 1 tight, 2 tighter, 3 the last moments.
    The TV lights breathe in your team's color, slow at 1, faster at 2, the fast pulse at 3."""
    reg = {'nfl': 4, 'ncaaf': 4, 'nba': 4, 'wnba': 4, 'ncaab': 2, 'nhl': 3, 'mlb': 9}.get(lg, 0)
    if lg == 'mlb':                                                   # baseball: the 8th on, within two runs
        return 0 if per < 8 or margin > 2 else (3 if per > 9 or (per == 9 and margin <= 1) else (2 if per == 9 or margin <= 1 else 1))
    if not reg or per < reg:
        return 0
    if per > reg:                                                     # overtime: as tight as it gets
        return 3 if margin <= {'nhl': 1}.get(lg, 8) else 0
    if secs < 0:
        return 0
    if lg in ('nfl', 'ncaaf'):                                        # one score
        if margin > 8:
            return 0
        return 3 if secs <= 120 else (2 if secs <= 480 else 1)
    if lg == 'nhl':
        if margin > 2 or (margin == 2 and secs > 300):
            return 0
        return 3 if secs <= 120 and margin <= 1 else (2 if secs <= 300 else 1)
    if margin > 10:                                                   # basketball (the last 6 minutes; college: the second half's)
        return 0
    if secs <= 60 and margin <= 5:
        return 3
    if secs <= 180 and margin <= 8:
        return 2
    return 1 if secs <= 360 else 0


def rank(c):
    r = (c.get('curatedRank') or {}).get('current') or 99
    return r if 0 < r <= 25 else 0


def notes(ev, comp):
    return ' '.join(str(n.get('headline', '')) for n in (comp.get('notes') or []) + (ev.get('notes') or []))


def national_tv(comp):
    for b in comp.get('geoBroadcasts') or []:
        if ((b.get('market') or {}).get('type') or '').lower() == 'national':
            return True
    return False


def nfl_fav(comp):
    """The NFL favorite by the spread: (side, points), e.g. ('home', 7.5)."""
    try:
        o = (comp.get('odds') or [{}])[0]
        det = str(o.get('details', ''))
        ab, pts = det.split()[0], abs(float(det.split()[-1]))
        for c in comp['competitors']:
            if str(c['team'].get('abbreviation', '')).upper() == ab.upper():
                return c['homeAway'], pts
    except (ValueError, IndexError, KeyError, TypeError):
        pass
    return None, 0


def football_season(d=None):
    """Aug 20 to Feb 15: the screens hold hockey and basketball back for football then, and so do the lights for college hoops."""
    d = d or datetime.date.today()
    return (d.month, d.day) >= (8, 20) or (d.month, d.day) <= (2, 15)


def big_game(lg, ev, comp, side, per, live, fin):
    """The ticker's big screens: NFL prime time, bowls / CFP, title series, March Madness, and close or upset finishes."""
    nt, a, h = notes(ev, comp), side['away'], side['home']
    try:
        sa, sh = int(a.get('score') or 0), int(h.get('score') or 0)
    except ValueError:
        return ''
    season = (ev.get('season') or {}).get('type')
    if lg == 'nfl' and season == 3:                                 # the playoffs, whatever time they kick off (Dec 14)
        return 'Super Bowl' if re_search(r'Super Bowl', nt) else 'NFL playoffs'
    if lg == 'nfl' and primetime(ev, CFG_TZ[0]):
        return 'prime time'
    if lg == 'ncaaf' and (season == 3 or re_search(r'\bBowl\b|CFP|College Football Playoff|National Championship', nt)):
        return 'bowl / CFP'
    if lg == 'ncaaf' and re_search(r'Championship', nt):
        return 'conference title'                                   # championship weekend: every conference title game
    if lg == 'ncaaf' and CFG_TOP10[0] and rank(a) and rank(h) and rank(a) <= 10 and rank(h) <= 10:
        return 'top-10 matchup'
    if re_search(r'World Series|NBA Finals|Stanley Cup Final', nt):
        return 'title series'
    if lg == 'ncaab' and re_search(r"Men's Basketball Championship|NCAA Tournament|First Four", nt):
        return 'March Madness'
    if lg == 'nhl' and season == 3:
        return 'hockey playoffs'                                    # every NHL playoff game: goal lamps (the Final is 'title series')
    if lg == 'nhl' and live and national_tv(comp):
        return 'hockey national'                                    # a national-TV NHL game (TNT, ESPN, ABC): goal lamps
    if not (live or fin):
        return ''
    margin, cs = abs(sa - sh), clock_secs(comp)
    if lg in ('nfl', 'ncaaf') and per >= 4 and margin <= 8 and (lg == 'nfl' or rank(a) or rank(h)):
        return 'close'                                              # (college: a Top 25 team in it, so a busy Saturday stays watchable)
    if lg in ('nba', 'ncaab') and per >= 4 and (per > 4 or 0 <= cs <= 300) and margin <= 5 and (lg != 'nba' or national_tv(comp)):
        return 'close'
    if lg == 'ncaaf' and per >= 3 and sa != sh:                     # a Top 25 team losing to a lower-ranked / unranked team
        lo, wi = (a, h) if sa < sh else (h, a)
        if rank(lo) and not (rank(wi) and rank(wi) < rank(lo)):
            return 'upset'
    if lg == 'nfl' and per >= 3 and sa != sh:
        fs, pts = nfl_fav(comp)
        if fs and pts > 2.5 and (sa < sh if fs == 'away' else sh < sa):
            return 'upset'
    return ''


PREMIER = ('your pick', 'closest finish', 'Super Bowl', 'NFL playoffs', 'prime time', 'bowl / CFP', 'conference title', 'title series', 'game of the day', 'FCS playoffs')   # the game glow's premier games, most important first
NFL_DIVS = {'NFC North': ('CHI', 'GB', 'DET', 'MIN'), 'NFC East': ('PHI', 'DAL', 'NYG', 'WSH'), 'NFC South': ('ATL', 'CAR', 'NO', 'TB'),
            'NFC West': ('ARI', 'LAR', 'SF', 'SEA'), 'AFC North': ('BAL', 'CIN', 'CLE', 'PIT'), 'AFC East': ('BUF', 'MIA', 'NE', 'NYJ'),
            'AFC South': ('HOU', 'IND', 'JAX', 'TEN'), 'AFC West': ('DEN', 'KC', 'LAC', 'LV')}
NFL_DIV_OF = {ab: d for d, L in NFL_DIVS.items() for ab in L}
NFL_NICK = {'CHI': 'Bears', 'PHI': 'Eagles'}


FCS_BIG = re.compile(r'SWAC Championship|MEAC Championship|Celebration Bowl|FCS Championship\W+(National )?Championship|FCS Championship Game', re.I)


def fcs_big(focus_id=''):
    """The FCS games the lights look at: the SWAC title game, the Celebration Bowl (any non-playoff FCS game in December is one of
    those two) and the FCS title game, as big games; the earlier playoff rounds for the premier glow only (marked _fcs: no shows,
    unless you hold one with the remote); and any FCS game you hold with the remote."""
    try:
        data = get_json(ESPN + 'football/college-football/scoreboard?groups=81&limit=200')
    except Exception:
        return []
    out = []
    for ev in data.get('events', []):
        try:
            nt = notes(ev, ev['competitions'][0])
            dec = local_time(ev['date'], CFG_TZ[0]).month == 12
        except (KeyError, IndexError, TypeError, ValueError):
            continue
        if FCS_BIG.search(nt) or (dec and not re.search(r'FCS Championship', nt, re.I)):
            out.append(ev)
        elif re.search(r'FCS Championship', nt, re.I) or str(ev.get('id')) == str(focus_id):
            ev['_fcs'] = True
            out.append(ev)
    return out


def re_search(pat, txt):
    import re
    return re.search(pat, txt or '', re.I) is not None


CFG_TOP10 = [True]
CFG_TZ = ['America/Chicago']
SHOWS = {                             # name: what it looks like
    'td': 'touchdown: the team colors back and forth, 8 changes, 0.8 s apart',
    'quick': 'field goal / goal / home run: 4 quick changes',
    'goal': 'hockey goal: the goal lamp (red strobe, a red light spinning around the room, then the team colors)',
    'win': 'your team wins: a white strobe, then the team colors 12 times',
    'gw': 'a game-winner in the last seconds / overtime: a fast white strobe, then the team colors 14 times',
    'turnover': 'interception / fumble recovery / pick-six: 6 fast changes',
    'kick': 'kickoff / tip-off / first pitch: a slow pulse, one team then the other',
    'record': 'a record broken: gold and white, 8 changes',
    'wemby': "a Wembanyama milestone (10 blocks, a triple-double, a round-number career mark): white swats, ten strikes, a silver chase",
    'bearsrec': 'a Bears franchise single-season record: gold, the colors trading, an orange sweep, gold and white',
    'cr7k': "Ronaldo's 1,000th goal: the once-ever 60-second show",
    'fight': "an NFL or college touchdown: the team's fight song (its opening line, its tempo and feel), about 12 seconds",
    'fg': 'a field goal: a gold sweep across the bulbs (the kick going through), then 3 team-color flashes',
    'safety': 'a safety: a hard white-and-red hit, then 2 team-color flashes',
    'dance': "a touchdown: the bulbs dance (a white pop, a chase, colors trading, big fades, a bounce), about 14 seconds",
}


# ---- fight songs: each team's touchdown beat ----
# (beats a minute, feel, opening line). The opening line is the rhythm of the song's first line, as (accent, beats):
# D = the big hit (every bulb, full), d = a softer hit, u = a light note (the other color, moving bulb to bulb), K = a rest (dark).
# Songs published in 1930 or before are public domain: those get their opening line. Newer songs get their tempo and feel only.
# Fan chants (E-A-G-L-E-S, J-E-T-S, Who dey, the Skol clap) are chants, not songs. Tempos are estimates of how the bands play them.
FIGHT_LINES = {
    'victors': 'D1 u.5 u.5 D1 u.5 u.5 d1 K1 D1 u.5 u.5 D1 u.5 u.5 d.5 d.5 K1',          # Michigan: Hail! to the victors valiant (1898)
    'nd': 'D1 D1 u.5 u.5 D1 u.5 d1.5 u.5 u.5 u.5 D1 u.5 u.5 u.5 d1 K1',                   # Notre Dame: Cheer, cheer for old Notre Dame (1908)
    'onwis': 'D1.5 u.5 u.5 D1.5 K1 D1.5 u.5 u.5 D1.5 K1 d.5 d.5 u.5 u.5 D2',              # Wisconsin: On, Wisconsin! On, Wisconsin! Plunge right through that line (1909)
    'fighton': 'D1 D1 u.5 u.5 d1 D1 u.5 u.5 D1 D1 u.5 d.5 u.5 D1 K1',                     # USC: Fight on for ol' SC, our men fight on to victory (1922)
    'msu': 'u.5 u.5 D1 u.5 u.5 D1 d.5 u.5 D1 K.5 u.5 u.5 D1 u.5 u.5 D1 u.5 d1.5 K1',      # Michigan State: On the banks of the Red Cedar (1915)
    'osu': 'D1 u.5 d1 u.5 D1 u.5 d1.5 K.5 D1 u.5 u.5 D.5 u.5 u.5 d1.5 K1',                # Ohio State: Fight the team across the field (1915)
    'rouser': 'D.5 u.5 u.5 u.5 D1 d.5 u.5 D2 K1',                                         # Minnesota: Minnesota, hats off to thee (1909)
    'purdue': 'u.5 u.5 D1 u.5 u.5 D1 u.5 u.5 d1 K.5',                                     # Purdue: To your call once more we rally (1912)
    'boomer': 'D.75 u.25 D.75 u.25 D.75 u.25 D.75 u.25 D.75 u.25 D.75 u.25 D1 K1',        # Oklahoma: Boomer Sooner (1905)
    'anchors': 'D1.5 u.5 u1 D2 u.5 u.5 D2 K1',                                            # Navy: Anchors Aweigh (1906)
    'army': 'u.5 D1 u.5 D1 u.5 D1 u.5 D1.5 K.5',                                          # Army: On, Brave Old Army Team (1911)
    'aggie': 'u.5 u.5 u.5 D1 d.5 D1 d.5 D1 K1',                                           # Texas A&M: Hullabaloo, Caneck! Caneck! (1920s)
    'ramblin': 'u.5 u.5 D.5 u.5 D1 u.5 u.5 D.5 u.5 D1 K.5',                               # Georgia Tech: I'm a Ramblin' Wreck from Georgia Tech (1900s)
    'glory': 'D1.5 u.5 D1.5 u.5 u.5 u.5 D1 u.5 d1.5 K1',                                  # Georgia: Glory, glory to old Georgia (the Battle Hymn)
    'yea': 'D2 u.5 u.5 u.5 D1.5 K.5 D1 d1 D2',                                            # Alabama: Yea, Alabama! Drown 'em, Tide! (1926)
    'tigerrag': 'D1 d1 u.5 D1.5 K1 D1 d1 u.5 D1.5 K1',                                    # LSU, Clemson, Memphis: Tiger Rag, "Hold that tiger!" (1917)
    'txfight': 'D.5 u.5 D1 D.5 u.5 D1 K.5 u.5 u.5 u.5 d.5 u.5 D1.5',                      # Texas: Texas fight! Texas fight! (1928)
    'oskee': 'D.5 u.5 D.5 D.5 u.5 u.5 D1 K1',                                             # Illinois: Oskee wow-wow, Illinois (1910)
    'gou': 'D1 d.5 D.5 u.5 u.5 d.5 d.5 u.5 u.5 D2',                                       # Northwestern: Go U Northwestern, break right through that line (1912)
    'indiana': 'D.5 u.5 u.5 u.5 d1 D.5 u.5 u.5 u.5 D2',                                   # Indiana: Indiana, our Indiana (1912)
    'neb': 'u.5 u.5 D1 d1 u.5 D1 u.5 D1 K1',                                              # Nebraska: There is no place like Nebraska (1924)
    'bowdown': 'D1 D1 u.5 D.5 u.5 d1.5 D1 D1 u.5 D.5 u.5 d1.5',                           # Washington: Bow down to Washington (1915)
    'fightcal': 'D1 u.5 D.5 u.5 u.5 d1 K.5 D1 u.5 D.5 u.5 u.5 d1 K.5',                    # California: Fight for California (1909)
    'saints': 'u.5 u.5 u.5 D2 K.5 u.5 u.5 u.5 D2 K.5',                                    # Saints: When the Saints Go Marching In (traditional)
    # fan chants
    'eagles': 'u.5 u.5 u.5 u.5 u.5 u.5 D1.5 K.5',                                         # E-A-G-L-E-S, EAGLES!
    'jets': 'D1 d1 D1 d1 K.5 D2',                                                         # J-E-T-S, JETS JETS JETS
    'whodey': 'D.5 d.5 K.5 D.5 d.5 K.5 D.5 d.5 K.5',                                      # Who dey, who dey, who dey
    'beardown': 'D1.5 K.5 D1.5 K.5',                                                      # Bear down (two heavy hits)
    'hog': 'u2 D1 K.5 u2 D1 K.5 u2 D1 K.5 D.5 d.5 D1',                                    # Arkansas: the Hog Call, Wooooo pig sooie (three times, then Razorbacks)
}
FIGHT_NFL = {        # team: (beats a minute, feel, opening line or '')
    'ARI': (124, 'march', ''), 'ATL': (120, 'rock', ''), 'BAL': (132, 'march', ''), 'BUF': (128, 'rock', ''),       # Bills: Shout
    'CAR': (126, 'march', ''), 'CHI': (120, 'march', 'beardown'), 'CIN': (120, 'rock', 'whodey'), 'CLE': (126, 'march', ''),
    'DAL': (124, 'march', ''), 'DEN': (132, 'march', ''), 'DET': (128, 'march', ''), 'GB': (136, 'march', ''),
    'HOU': (120, 'rock', ''), 'IND': (130, 'march', ''), 'JAX': (126, 'march', ''), 'KC': (112, 'drum', ''),
    'LV': (120, 'rock', ''), 'LAC': (124, 'rock', ''), 'LAR': (118, 'rock', ''), 'MIA': (132, 'march', ''),
    'MIN': (80, 'skol', ''), 'NE': (128, 'march', ''), 'NO': (120, 'swing', 'saints'), 'NYG': (124, 'march', ''),
    'NYJ': (126, 'march', 'jets'), 'PHI': (132, 'march', 'eagles'), 'PIT': (126, 'march', ''), 'SF': (128, 'march', ''),
    'SEA': (122, 'rock', ''), 'TB': (124, 'rock', ''), 'TEN': (126, 'march', ''), 'WSH': (128, 'march', ''), 'WAS': (128, 'march', ''),
}
FIGHT_NCAAF = {      # school (ESPN's location name, lower case): (beats a minute, feel, opening line or '')
    # SEC
    'alabama': (128, 'march', 'yea'), 'auburn': (132, 'march', ''), 'arkansas': (120, 'chant', 'hog'), 'florida': (132, 'waltz', ''),
    'georgia': (126, 'march', 'glory'), 'kentucky': (130, 'march', ''), 'lsu': (168, 'swing', 'tigerrag'), 'ole miss': (132, 'march', ''),
    'mississippi state': (132, 'march', ''), 'missouri': (132, 'march', ''), 'oklahoma': (140, 'march', 'boomer'), 'south carolina': (120, 'rock', ''),
    'tennessee': (150, 'hoedown', ''), 'texas': (140, 'march', 'txfight'), 'texas a&m': (120, 'march', 'aggie'), 'vanderbilt': (130, 'march', ''),
    # Big Ten
    'illinois': (132, 'march', 'oskee'), 'indiana': (128, 'march', 'indiana'), 'iowa': (136, 'march', ''), 'maryland': (132, 'march', ''),
    'michigan': (144, 'march', 'victors'), 'michigan state': (132, 'march', 'msu'), 'minnesota': (136, 'march', 'rouser'), 'nebraska': (128, 'march', 'neb'),
    'northwestern': (132, 'march', 'gou'), 'ohio state': (128, 'march', 'osu'), 'oregon': (136, 'march', ''), 'penn state': (128, 'march', ''),
    'purdue': (128, 'march', 'purdue'), 'rutgers': (130, 'march', ''), 'ucla': (134, 'march', ''), 'usc': (132, 'march', 'fighton'),
    'washington': (136, 'march', 'bowdown'), 'wisconsin': (132, 'march', 'onwis'),
    # ACC
    'boston college': (130, 'march', ''), 'california': (132, 'march', 'fightcal'), 'clemson': (168, 'swing', 'tigerrag'), 'duke': (136, 'march', ''),
    'florida state': (128, 'march', ''), 'georgia tech': (140, 'hoedown', 'ramblin'), 'louisville': (132, 'march', ''), 'miami': (136, 'march', ''),
    'nc state': (132, 'march', ''), 'north carolina': (132, 'march', ''), 'pittsburgh': (132, 'march', ''), 'smu': (140, 'swing', ''),
    'stanford': (116, 'rock', ''), 'syracuse': (130, 'march', ''), 'virginia': (130, 'march', ''), 'virginia tech': (132, 'march', ''),
    'wake forest': (132, 'march', ''),
    # Big 12
    'arizona': (132, 'march', ''), 'arizona state': (132, 'march', ''), 'baylor': (132, 'march', ''), 'byu': (132, 'march', ''),
    'cincinnati': (132, 'march', ''), 'colorado': (132, 'march', ''), 'houston': (132, 'march', ''), 'iowa state': (132, 'march', ''),
    'kansas': (128, 'march', ''), 'kansas state': (132, 'march', ''), 'oklahoma state': (132, 'march', ''), 'tcu': (132, 'march', ''),
    'texas tech': (136, 'march', ''), 'ucf': (132, 'march', ''), 'utah': (132, 'march', ''), 'west virginia': (128, 'march', ''),
    # independents and others
    'notre dame': (132, 'march', 'nd'), 'army': (120, 'march', 'army'), 'navy': (120, 'march', 'anchors'), 'memphis': (160, 'swing', 'tigerrag'),
    'boise state': (132, 'march', ''), 'tulane': (132, 'swing', ''),
    # HBCU (the SWAC title game, the Celebration Bowl): the bands' up-tempo swing
    'jackson state': (144, 'hbcu', ''), 'southern': (144, 'hbcu', ''), 'grambling': (144, 'hbcu', ''), 'grambling state': (144, 'hbcu', ''),
    'florida a&m': (144, 'hbcu', ''), 'prairie view a&m': (144, 'hbcu', ''), 'prairie view': (144, 'hbcu', ''), 'alabama a&m': (144, 'hbcu', ''),
    'alabama state': (144, 'hbcu', ''), 'south carolina state': (144, 'hbcu', ''), 'north carolina a&t': (144, 'hbcu', ''), 'howard': (144, 'hbcu', ''),
    'texas southern': (144, 'hbcu', ''), 'bethune-cookman': (144, 'hbcu', ''), 'tennessee state': (144, 'hbcu', ''), 'morgan state': (144, 'hbcu', ''),
    'norfolk state': (144, 'hbcu', ''), 'delaware state': (144, 'hbcu', ''), 'alcorn state': (144, 'hbcu', ''), 'mississippi valley state': (144, 'hbcu', ''),
    'arkansas-pine bluff': (144, 'hbcu', ''), 'north carolina central': (144, 'hbcu', ''),
}
FIGHT_DEFAULT = (132, 'march', '')    # a school not listed: a standard fight-song march
FEELS = {             # one bar of each feel, as (accent, beats)
    'march': [('D', 1), ('u', 1)], 'hoedown': [('D', .5), ('u', .5), ('d', .5), ('u', .5)],
    'waltz': [('D', 1), ('u', 1), ('u', 1)], 'swing': [('d', 2 / 3.), ('u', 1 / 3.), ('D', 2 / 3.), ('u', 1 / 3.)],
    'rock': [('d', 1), ('D', 1), ('d', 1), ('D', 1)], 'drum': [('D', 1), ('d', .5), ('d', .5)],
    'chant': [('D', 1), ('K', 1)], 'hbcu': [('D', .5), ('u', .25), ('u', .25), ('d', .5), ('u', .5)],
}


def fight_of(lg, team):
    """The team's fight-song beat: (beats a minute, feel, opening line), or None outside the NFL and college football."""
    if lg == 'nfl':
        return FIGHT_NFL.get(str(team.get('abbreviation', '')).upper(), FIGHT_DEFAULT)
    if lg == 'ncaaf':
        for k in ('location', 'shortDisplayName', 'name', 'displayName'):
            v = str(team.get(k) or '').strip().lower()
            if v in FIGHT_NCAAF:
                return FIGHT_NCAAF[v]
        return FIGHT_DEFAULT
    return None


def fight_show(spec, c1, c2):
    """A touchdown to the team's fight song: the opening line, then its beat, then the finish (about 12 seconds)."""
    bpm, feel, line = spec
    b, W, K = 60.0 / bpm, 'ffffff', '000000'
    d, pos = [], [0]

    def hit(acc, beats):
        sec = max(0.12, beats * b)
        if acc == 'D':
            d.append(([c1], sec, 100, 0))
        elif acc == 'd':
            d.append(([c1], sec, 60, 0))
        elif acc == 'u':                                              # the other color, one bulb at a time, moving along
            d.append(([c2 if j == pos[0] % 3 else c1 for j in range(3)], sec, 80, 0))
            pos[0] += 1
        else:
            d.append(([K], sec, 100, 0))
    if feel == 'skol':                                                # the Skol clap: the gaps get shorter and shorter, then the roar
        for g in (3, 3, 2, 2, 1.5, 1.5, 1, 1, .75, .75, .5, .5, .5, .5):
            d.append(([c1], 0.2, 100, 0))
            d.append(([K], max(0.12, g * b - 0.2), 100, 0))
    else:
        if line in FIGHT_LINES:
            for tok in FIGHT_LINES[line].split():
                hit(tok[0], float(tok[1:]))
        else:                                                         # no line of its own: two pops on the beat to start
            for acc in ('D', 'u', 'D', 'u'):
                hit(acc, 1)
        bar = FEELS.get(feel, FEELS['march'])
        per = sum(x[1] for x in bar)
        for i in range(max(2, int(round((4.5 if line in FIGHT_LINES else 6.0) / (per * b))))):   # the beat, 4 to 6 seconds of it
            for acc, beats in bar:
                hit(acc, beats)
    for i in range(4):                                                # the finish: the colors trading, a white pop, the team color
        d.append(([c1, c2] if i % 2 == 0 else [c2, c1], max(0.12, b / 2), 100, 0))
    d += [([W], max(0.12, b / 2), 100, 0), ([c1, c2], 1.0, 100, 300), ([c1], 1.2, 100, 500)]
    return d


# ---------------------------------------------------------------- sound (framework: off until "sound on")
# Everything is made here: drum hits, a horn chord, a crowd roar, synthesized as WAV files (no recordings are copied), and spoken calls
# through Android's text-to-speech. Played through Termux:API (termux-media-player, termux-tts-speak, termux-volume) to the Bluetooth
# speaker paired with this tablet. The drums follow the light show's own steps, so they land on the pulses.
SOUNDS = os.path.join(HOME, 'sounds')
SR = 22050


def _env_noise(n, tau, amp=1.0, hp=False):
    out, prev = [], 0.0
    for i in range(n):
        v = random.uniform(-1, 1)
        if hp:
            v, prev = v - prev, v                                     # a rough high-pass: brighter noise (hats, cymbals)
        out.append(amp * v * math.exp(-i / (tau * SR)))
    return out


def _kick():
    n, ph, out = int(0.32 * SR), 0.0, []
    for i in range(n):
        t = i / SR
        ph += 2 * math.pi * (48 + 110 * math.exp(-t / 0.045)) / SR    # the pitch drops fast: a thump
        out.append(math.sin(ph) * math.exp(-t / 0.13))
    return out


def _snare(amp=0.7):
    n = int(0.24 * SR)
    nz = _env_noise(n, 0.055, amp)
    return [nz[i] + 0.35 * amp * math.sin(2 * math.pi * 185 * i / SR) * math.exp(-i / (0.045 * SR)) for i in range(n)]


def _horn(dur=1.5, root=233.08):
    """A brass-like chord (root, major third, fifth, octave), a few harmonics each, a quick swell and a fade."""
    n, out = int(dur * SR), []
    notes = [root, root * 1.26, root * 1.5, root * 2]
    for i in range(n):
        t = i / SR
        env = min(1.0, t / 0.06) * (1.0 if t < dur - 0.35 else max(0.0, (dur - t) / 0.35))
        vib = 1 + 0.004 * math.sin(2 * math.pi * 5.5 * t)
        v = 0.0
        for f in notes:
            for h in range(1, 6):
                v += math.sin(2 * math.pi * f * h * vib * t) / (h * 1.6)
        out.append(0.16 * env * v)
    return out


def _roar(dur=2.6):
    n, out, lp = int(dur * SR), [], 0.0
    for i in range(n):
        t = i / SR
        lp += 0.12 * (random.uniform(-1, 1) - lp)                     # low-passed noise: a crowd, not static
        env = min(1.0, t / 0.5) * (1.0 if t < dur - 1.0 else max(0.0, (dur - t) / 1.0))
        out.append(1.8 * lp * env * (1 + 0.15 * math.sin(2 * math.pi * 0.7 * t)))
    return out


_KIT = {}


def _kit():
    if not _KIT:
        _KIT.update({'kick': _kick(), 'snare': _snare(0.75), 'soft': _snare(0.35), 'hat': _env_noise(int(0.06 * SR), 0.018, 0.35, hp=True),
                     'crash': _env_noise(int(1.3 * SR), 0.45, 0.45, hp=True), 'horn': _horn(), 'roar': _roar()})
    return _KIT


def _write_wav(path, buf):
    import array
    import wave
    peak = max(0.001, max(abs(x) for x in buf)) if buf else 1
    k = min(1.0, 0.9 / peak)
    a = array.array('h', (int(max(-1.0, min(1.0, x * k)) * 32767) for x in buf))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(a.tobytes())


def drum_track(steps, roar=True):
    """The show's drums, from its own steps: the big hit (every light in the team color, full) = kick + snare; a softer one = a light snare;
    the other color moving bulb to bulb = a hat; quick color trades = a snare roll; the white pop = a crash with the horn; fades and dark = nothing.
    Returns the samples, the same length as the show."""
    kit, t, hits = _kit(), 0.0, []
    for st in steps:
        cols, sec = st[0], st[1]
        bri = st[2] if len(st) > 2 and st[2] else 100
        ms = st[3] if len(st) > 3 else 0
        if isinstance(cols, (list, tuple)):
            if len(cols) == 1 and cols[0] == 'ffffff':
                hits += [(t, 'crash', 1.0), (t, 'kick', 1.0), (t, 'horn', 1.0)]
            elif len(cols) == 1 and cols[0] != '000000' and not ms:
                hits += [(t, 'kick', 1.0), (t, 'snare', 0.9)] if bri >= 90 else [(t, 'soft', 1.0)]
            elif len(cols) == 3 and not ms:
                hits.append((t, 'hat', 1.0))
            elif len(cols) == 2 and sec < 0.45 and not ms:
                hits.append((t, 'snare', 0.7))
        t += sec
    if roar:
        hits.append((max(0.0, t - 2.6), 'roar', 0.8))
    buf = [0.0] * int((t + 1.5) * SR)
    for at, k, g in hits:
        smp, o = kit[k], int(at * SR)
        for i in range(min(len(smp), len(buf) - o)):
            buf[o + i] += g * smp[i]
    return buf


def _say_num(x):
    return str(int(x)) if str(x).lstrip('-').isdigit() else str(x)


class Sound:
    """The speaker: on only when lights.json says "sound": true, and only with a Bluetooth speaker connected (unless sound_require_bt is false)."""
    def __init__(self, cfg):
        self.cfg, self.vol, self.warned, self.busy_until = cfg, None, set(), 0

    def tools(self):
        import shutil
        return bool(shutil.which('termux-media-player') and shutil.which('termux-tts-speak'))

    def on(self, movie=0):
        return bool(self.cfg.get('sound')) and self.cfg.get('sound_mode', 'all') != 'off' and not (movie and time.time() < movie)

    def _once(self, key, *msg):
        if key not in self.warned:
            self.warned.add(key)
            log(*msg)

    async def _run(self, *args, wait=True):
        try:
            p = await asyncio.create_subprocess_exec(*args, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL)
            if not wait:
                return ''
            out, _ = await asyncio.wait_for(p.communicate(), timeout=20)
            return out.decode('utf-8', 'replace')
        except Exception as e:
            self._once('run:' + args[0], 'sound:', args[0], 'failed:', type(e).__name__, e, '(is Termux:API installed? pkg install termux-api)')
            return None

    async def ready(self):
        """Tools there, and (if asked) a Bluetooth speaker connected. termux-audio-info's answer differs by version: anything in it that
        says Bluetooth is on counts; if it can't tell, play anyway (and say so once in the log)."""
        if not self.tools():
            self._once('tools', 'sound: the Termux:API tools are missing (install the Termux:API app, then: pkg install termux-api)')
            return False
        if not self.cfg.get('sound_require_bt', True):
            return True
        out = await self._run('termux-audio-info')
        if not out:
            self._once('bt?', "sound: can't tell whether the Bluetooth speaker is connected (termux-audio-info); playing anyway")
            return True
        try:
            info = json.loads(out)
        except ValueError:
            return True
        txt = json.dumps(info).lower()
        if 'bluetooth' not in txt:
            self._once('bt?', "sound: termux-audio-info doesn't mention Bluetooth; playing anyway")
            return True
        for k, v in info.items():
            if 'bluetooth' in str(k).lower() and v in (True, 'true', 'on', 1, 'connected'):
                return True
            if isinstance(v, str) and 'bluetooth' in v.lower():
                return True
        self._once('nobt', 'sound: no Bluetooth speaker connected: staying quiet (sound_require_bt)')
        return False

    async def volume(self):
        v = int(self.cfg.get('sound_quiet_volume', 4) if quiet_now(self.cfg) else self.cfg.get('sound_volume', 9))
        v = max(0, min(15, v))
        if v != self.vol:
            if await self._run('termux-volume', 'music', str(v)) is not None:
                self.vol = v

    async def speak(self, text):
        if not text:
            return
        log('sound: "%s"' % text)
        await self._run('termux-tts-speak', '-r', '1.05', '-s', 'MUSIC', text, wait=False)

    async def play(self, path):
        await self._run('termux-media-player', 'play', path, wait=False)

    def wav_for(self, steps, roar=True):
        key = hashlib.sha1(repr((steps, roar)).encode()).hexdigest()[:16]
        path = os.path.join(SOUNDS, 'show-%s.wav' % key)
        if not os.path.exists(path):
            _write_wav(path, drum_track(steps, roar))
        return path

    async def show(self, steps, kind, call):
        """With a light show: the drums (mode "all") and the call. Returns once the sound has been started."""
        if not await self.ready():
            return False
        await self.volume()
        if self.cfg.get('sound_mode', 'all') == 'all' and kind in ('fight', 'dance', 'win', 'gw', 'wemby', 'bearsrec', 'cr7k'):
            path = await asyncio.to_thread(self.wav_for, steps, kind in ('fight', 'dance', 'win', 'gw', 'cr7k'))
            await self.play(path)
        await self.speak(call)
        return True

    async def call(self, text):
        if await self.ready():
            await self.volume()
            await self.speak(text)

    async def keepalive(self):
        """A second of very faint noise (not pure silence: some speakers only count real sound as "in use")."""
        path = os.path.join(SOUNDS, 'keepalive.wav')
        if not os.path.exists(path):
            import array
            import wave
            os.makedirs(SOUNDS, exist_ok=True)
            with wave.open(path, 'wb') as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(SR)
                w.writeframes(array.array('h', (int(random.uniform(-1, 1) * 40) for _ in range(SR))).tobytes())
        if await self.ready():
            await self.play(path)


def team_word(t):
    """How a call names a team: the nickname for pro teams (Bears), the school for college (Wisconsin)."""
    return str(t.get('shortDisplayName') or t.get('location') or t.get('name') or t.get('abbreviation') or '').strip()


def verb_s(name, base):
    """Bears lead / Wisconsin leads."""
    return base if name.lower().endswith('s') and not name.lower().endswith(('ss', 'us')) else base + 's'


def dance(c1, c2):
    """Your team's touchdown: the bulbs dance instead of flashing together, each its own part (about 14 seconds).
    Steps: ([a color per bulb], seconds, brightness %, fade ms); the list repeats across however many bulbs there are."""
    W = 'ffffff'
    d = []
    d += [([W], 0.3, 100, 0), ([c1], 0.3, 100, 0), ([W], 0.3, 100, 0), ([c1], 0.5, 100, 0)]               # the hit: a white pop
    for r in range(2):                                                                                  # the chase: one color runs bulb to bulb
        for k in range(3):
            d.append(([c1 if j == k else c2 for j in range(3)], 0.35, 100, 150))
    for r in range(3):                                                                                  # the swap: neighbors trade colors
        d.append(([c1, c2], 0.45, 100, 0))
        d.append(([c2, c1], 0.45, 100, 0))
    d += [([c1], 0.8, 100, 600), ([c1], 0.8, 15, 600), ([c2], 0.8, 100, 600), ([c2], 0.8, 15, 600)]     # the breath: big fades
    for r in range(2):                                                                                  # the bounce: back and forth, faster
        for k in (0, 1, 2, 1):
            d.append(([c1 if j == k else c2 for j in range(3)], 0.3, 100, 100))
    d += [([W], 0.25, 100, 0), ([c1], 0.25, 100, 0), ([W], 0.25, 100, 0), ([c2], 0.25, 100, 0)]        # the finish
    d += [([c1, c2], 1.0, 100, 300), ([c1], 1.2, 100, 500)]
    return d


def nye_show():
    """(Dec 29, Jamie) New Year's Eve, with the screens' countdown: ten gold beats getting brighter (11:59:50 to midnight), then at
    midnight a white pop and a gold, white and lavender sparkle, and a long gold glow (about 25 seconds in all)."""
    G, W, L = 'f5c542', 'ffffff', 'b48cff'
    d = []
    for i in range(10):                                               # 10 ... 1: one beat a second
        d += [([G], 0.45, 30 + i * 7, 0), ([G], 0.55, 6, 350)]
    d += [([W], 0.2, 100, 0), ([G], 0.2, 100, 0), ([W], 0.2, 100, 0), ([L], 0.2, 100, 0), ([W], 0.3, 100, 0)]   # midnight: the pop
    rnd = random.Random(2027)
    cs = [G, W, L]
    for i in range(24):                                               # the sparkle: every bulb its own color, a new one each beat
        row = []
        for j in range(4):
            c = rnd.choice(cs)
            while row and c == row[-1]:
                c = rnd.choice(cs)
            row.append(c)
        d.append((row, 0.4, 100, 120))
    d += [([G, L], 2.0, 100, 600), ([G], 2.4, 100, 800)]             # and the glow
    return d


def milestone_show(kind):
    """The milestone shows (see the storyboard): Wembanyama, a Bears franchise record, Ronaldo's 1,000th goal."""
    W, K, G = 'ffffff', '000000', 'ffb400'
    d = []
    if kind == 'wemby':                                               # Spurs silver and white, about 12 seconds
        S = 'b0c4d0'
        d += [([W, K, K], 0.3, 100, 0), ([K, W, K], 0.3, 100, 0), ([K, K, W], 0.3, 100, 0)]           # the swat
        for i in range(10):                                           # ten strikes, one per block
            d += [([W], 0.15, 100, 0), ([S], 0.15, 100, 0)]
        for r in range(2):                                            # the silver chase
            for k in range(3):
                d.append(([W if j == k else S for j in range(3)], 0.35, 100, 120))
        d += [([W], 1.2, 100, 800), ([W], 1.2, 20, 800), ([W], 1.2, 100, 600)]                         # the big fade
    elif kind == 'bearsrec':                                          # Bears orange and blue with gold, about 15 seconds
        O, B = 'ff4a00', '1a3cff'
        d += [([G], 1.0, 100, 0)]
        for r in range(2):
            d += [([O, B, O], 1.0, 100, 200), ([B, O, B], 1.0, 100, 200)]
        for r in range(2):                                            # the sweep: orange runs across the blue
            for k in range(3):
                d.append(([O if j == k else B for j in range(3)], 0.4, 100, 150))
        for r in range(2):
            d += [([G, W, G], 0.6, 100, 0), ([W, G, W], 0.6, 100, 0)]
        d += [([O, B], 1.5, 100, 600), ([O], 1.5, 100, 600)]
    elif kind == 'cr7k':                                              # Ronaldo's 1,000th goal: the once-ever show, about 60 seconds
        Y, BL, R, GR = 'ffd400', '1a4dff', 'ff0018', '00a050'
        for i in range(10):                                           # the build: ten gold pulses
            d += [([G], 0.5, 100, 250), ([G], 0.5, 15, 250)]
        for i in range(13):                                           # SIUUU: a white strobe
            d += [([W], 0.15, 100, 0), ([K], 0.15, 100, 0)]
        for r in range(4):                                            # Al Nassr yellow and blue
            for k in range(3):
                d.append(([Y if j == k else BL for j in range(3)], 0.4, 100, 120))
            d += [([Y, BL], 0.5, 100, 0), ([BL, Y], 0.5, 100, 0)]
        for r in range(6):                                            # the Portugal wave
            d += [([R, GR, R], 0.5, 100, 300), ([GR, R, GR], 0.5, 100, 300)]
        for r in range(6):                                            # gold rain
            d += [([G, W, G], 0.3, 100, 0), ([W, G, W], 0.3, 100, 0)]
        d += [([G], 27.0, 100, 1500)]                                 # 1,000: a long gold glow
    return d


def pattern(kind, cols, cfg, cols2=None):
    """The show as (color, seconds) steps; '' = the bulb's normal light."""
    c1, c2, st = cols[0], cols[1], float(cfg['step_sec'])
    alt = lambda n, sec: [((c1, c2)[i % 2] or '', sec) for i in range(n)]
    strobe = lambda n, sec: [('ffffff' if i % 2 == 0 else '', sec) for i in range(n)]
    if kind == 'td':
        hh, ss = hsv_of(c1) if c1 else (0, 0)
        if c2 and ss > 50 and 10 <= hh <= 45:                         # an orange first color (the Bears): start on the blue, like the video
            c1, c2 = c2, c1
        return alt(int(cfg['td_flashes']), float(cfg.get('td_step_sec', st)))
    if kind == 'win':
        return strobe(4, 0.35) + alt(12, st)
    if kind == 'gw':
        return strobe(6, 0.25) + alt(14, st * 0.8)
    if kind == 'turnover':
        return alt(6, 0.6)
    if kind == 'mutd':                                                # a touchdown on the matchup screen in a game the lights aren't on (Dec 20):
        a, b = c1 or 'ffffff', c2 or 'ffffff'                         # a short, softer flash in the scoring team's colors, then back
        return [([a], 0.45, 70, 0), ('', 0.3), ([b], 0.45, 70, 0), ('', 0.3), ([a], 0.6, 70, 0)]
    if kind == 'soon':                                                # game mode: a game is 5 minutes out (Dec 24): one soft pulse in its team's color, then back
        return [([c1 or 'ffffff'], 1.6, 55, 500)]
    if kind == 'welcome':                                             # (Dec 30, Jamie: Guests are here) the team's two colors walking slowly
        W = [([c1 if (j + i) % 2 == 0 else c2 for j in range(4)], 1.2, 85, 900) for i in range(4)]   # across the lights, then the room settles
        return W + [(c1, 2.5)]                                        # in its main color (and back to how it was)
    if kind == 'kick':
        o = cols2 or [c2, c1]
        return [(c1, 2.0), ('', 1.0), (o[0], 2.0), ('', 1.0), (c1, 2.0), (o[0], 2.0)]
    if kind == 'record':
        return [(('ffb400', 'ffffff')[i % 2], 0.8) for i in range(8)]
    if kind == 'goal':                                                # hockey: the goal lamp. A red strobe, the red light spinning
        r = 'ff0000'                                                  # around the room over the team's color, then the team's colors
        base = c1 or 'ffffff'
        hh, ss = hsv_of(base)
        if ss > 50 and (hh <= 18 or hh >= 340):                       # a red team (the Blackhawks): the red spins over its other color
            base = c2 or 'ffffff'
        spin = [([r if (j - i) % 4 == 0 else base for j in range(4)], 0.32, 100, 0) for i in range(10)]
        return [(r, 0.22), ('', 0.14)] * 3 + spin + alt(6, 0.5)
    if kind == 'fg':                                                  # field goal: a gold sweep across the bulbs, like the kick going
        g, a, b = 'ffc000', c1 or 'ffffff', c2 or 'ffffff'           # through, a white-gold flash, then 3 team-color flashes (3 points)
        sweep = [([g if j <= i else '' for j in range(4)], 0.14, 100, 0) for i in range(4)]
        return sweep + [('fff2b0', 0.35), ('', 0.25), (a, 0.5), ('', 0.3), (b, 0.5), ('', 0.3), (a, 0.5), ('', 0.2), ([a, b, a, a], 1.6, 80, 600)]
    if kind == 'safety':                                              # safety: a hard hit (white and red strobe), then 2 team-color
        a, b = c1 or 'ffffff', c2 or 'ffffff'                         # flashes (2 points)
        return [('ffffff', 0.12), ('ff0000', 0.12)] * 3 + [('', 0.3), (a, 0.6), ('', 0.3), (b, 0.6), ('', 0.2), ([a, b, a, a], 1.6, 80, 600)]
    if kind == 'dance':
        return dance(c1 or 'ffffff', c2 or 'ffffff')
    if kind == 'clip':                                                # your celebration video's beat (cols2: its file name)
        return clip_show(c1, c2, cols2 or '')
    if kind == 'fight':                                               # cols2 here is the team's fight-song beat
        return fight_show(cols2 or FIGHT_DEFAULT, c1 or 'ffffff', c2 or 'ffffff')
    if kind in ('wemby', 'bearsrec', 'cr7k'):
        return milestone_show(kind)
    if kind == 'nye':
        return nye_show()
    if kind == 'boo':                                                 # (Jan 1) a team we root against scored: the room deflates. A cold gray-blue
        g = '6f86b3'                                                  # that sinks, brr, then back (no party in their colors)
        return [([g] * 4, 0.6, 70, 200), ([g] * 4, 0.7, 45, 500), ([g] * 4, 0.8, 22, 700), ([g] * 4, 1.2, 8, 900), ('', 0.4)]
    if kind == 'rivalloss':                                           # (Jan 1) and they lost: a party. Strobe, confetti colors spinning round the room,
        a, b = c1 or 'ffd24a', c2 or 'ffffff'                         # then whoever beat them, in their colors
        conf = ['ffd24a', 'ff3b3b', 'ffffff', '3f7bff', '20d3c2']
        spin = [([conf[(j + i) % 5] for j in range(4)], 0.3, 100, 0) for i in range(16)]
        return strobe(6, 0.22) + spin + [(('ffffff', '')[i % 2], 0.18) for i in range(4)] + [((a, b)[i % 2], st) for i in range(10)]
    return alt(int(cfg['quick_flashes']), st)


class Watcher:
    def __init__(self, cfg, bulbs):
        self.cfg, self.bulbs = cfg, bulbs
        self.seen, self.last, self.next_at, self.plays = {}, {}, {}, {}
        self.queue, self.seq = asyncio.PriorityQueue(), 0
        self.games, self.tasks = {}, set()                            # game id: (away, home), for telling the screens
        self.focus, self.max_t = None, 0                              # the phone remote's held game: {lg, id, away, home, until}
        f0 = cfg.get('focus')                                         # (Dec 25: kept, so a restart mid-game still holds it)
        if isinstance(f0, dict) and f0.get('until', 0) > time.time():
            self.focus = f0
        self.il = {}                                                  # Illinois schools ranked right now: {lg: {abbreviations}}
        self.amb, self.amb_on = {}, bool(cfg.get('game_glow', True))  # game glow: your live games' situations
        self.trk, self.livegames, self.mbase = {}, {}, {}             # star trackers (data/trackers.json), your live games, numbers as of each game's start
        self.done = self._load_done()                                 # milestones already celebrated (kept in milestones-done.json)
        self.post = []                                                # postgame: your team's final, for the glow loop (win: ease back; loss: a slow fade)
        self.movie = 0                                                # movie night: no shows or glow until this time (0: off)
        self.game = None                                              # game mode (Dec 23): movie night's quiet, the lights in a vibe {vibe, name, cols}
        self.mode_lit = False                                         # (Dec 31) party / TV mode has the lights (the beat may pulse them)
        self.game_rev = 0
        self.glow_said = ''                                          # the glow's last logged state
        self.mygames = {}                                             # your teams' games seen on the scoreboards (the home colors)
        self.home_on = bool(cfg.get('home_colors', True))             # the remote's Home colors switch
        self.hold = float(cfg.get('hold_until') or 0)                 # the remote's Hold lights: nothing changes the lights until this time (kept over a restart)
        self.off = bool(cfg.get('lights_off'))
        self.closed = bool(cfg.get('bar_closed', False))                # the bar closed (Open / Close the bar), kept across restarts (Dec 23)
        self.beat = {}                                                  # (Dec 26) heartbeats of the long-running jobs
        self.reh = None                                                 # (Dec 26) the dress rehearsal: {'t0', 'step'} while it plays
        self.job_err = {}                                               # (Dec 26) job name -> {'at', 'err', 'n'}: crashed and restarted
        self.jflip = {k: v for k, v in (cfg.get('jflip') or {}).items() if time.time() - float(v) < 12 * 3600}   # (Dec 26) games whose jerseys are flipped (remote)
        self.tvs = {}                                                   # (Dec 26) each Chromecast: {'use', 'app', 'at'} from tv_front
        self.tv_set = dict(cfg.get('tv_set') or {})                     # the remote's override per screen: 'ticker' / 'watching' ('auto': none)
        self.ontv = {k: v for k, v in (cfg.get('ontv') or {}).items() if isinstance(v, dict) and time.time() - float(v.get('at', 0)) < 8 * 3600}   # games marked on a TV
        self.loop = None                        # the remote's Lights off: every light off, and nothing turns them on until you tap it again
        self.home_bar = self.home_tv = ''                             # what the home colors last put on the bar / TV lights ('' = not applied)
        self.home_said = ''
        self.sound, self.names, self.edges = Sound(cfg), {}, {}       # sound (off unless "sound": true), team names for the calls, what's been called
        self.started, self.espn_ok, self.espn_bad, self.upd = time.time(), {}, {}, {'at': 0, 'res': ''}   # the health check (Dec 14)
        self.hc_at, self.pre_done = 0, set()
        self.hints, self.hinted, self.posted, self.hint_play = {}, {}, {}, {}             # one trigger (Dec 14): scores a TV saw first; games they came for; scores sent
        self.to_hints, self.to_done = {}, {}                          # turnovers a TV saw first (Dec 17); a turnover just shown per game
        self.sun, self.sun_pick, self.sun_root, self.sun_said, self.nfl_tab = None, {}, {}, '', {}   # Sunday picks (Dec 20)
        HEALTH[0] = self.report
        self.sc, self.tryspot = {}, {}                               # each glowing game's last score; a score's try / kickoff wait (no red zone glow)
        CFG_TZ[0] = cfg['timezone']
        CFG_TOP10[0] = bool(cfg.get('top10_matchups', True))

    def rival(self, lg, ab):                                          # (Jan 1) a team we always root against
        return str(ab or '').upper() in [str(x).upper() for x in (self.cfg.get('root_against') or {}).get(lg, [])]

    def mine(self, lg, ab):
        return str(ab).upper() in [x.upper() for x in self.cfg['teams'].get(lg, [])] or str(ab).upper() in self.il.get(lg, ())

    async def nfl_table(self):
        """The NFL standings every 3 hours (each team's conference, win percentage, seed, eliminated), for the Sunday picks."""
        while True:
            if self.cfg.get('sunday_picks', True):
                try:
                    data = await asyncio.to_thread(get_json, 'https://site.api.espn.com/apis/v2/sports/football/nfl/standings?_=%d' % int(time.time() // 3600))
                    tab = {}
                    for ch in data.get('children') or []:
                        conf = 'NFC' if 'NFC' in str(ch.get('abbreviation') or ch.get('name') or '') or 'National' in str(ch.get('name') or '') else 'AFC'
                        for e in (ch.get('standings') or {}).get('entries') or []:
                            st = {x.get('name'): x for x in e.get('stats') or []}
                            val = lambda k: (st.get(k) or {}).get('value')
                            ab = str((e.get('team') or {}).get('abbreviation') or '').upper()
                            if ab:
                                tab[ab] = {'conf': conf, 'wp': float(val('winPercent') or 0), 'seed': int(val('playoffSeed') or 99),
                                           'elim': str((st.get('clincher') or {}).get('displayValue') or '') == 'e'}
                    if tab:
                        self.nfl_tab = tab
                except Exception as e:
                    log('NFL standings not read:', type(e).__name__, e)
            await asyncio.sleep(3 * 3600)

    def threat(self, ab):
        """How much a team's losing helps your NFL teams: 3 a division rival, 2 a team in your conference's playoff race (within
        .150 of you, or in the top 10), 0 none. Your teams that are out of it don't count."""
        best, why = 0, ''
        t = self.nfl_tab.get(ab) or {}
        for me in [x.upper() for x in self.cfg['teams'].get('nfl', [])]:
            m = self.nfl_tab.get(me) or {}
            if m.get('elim'):
                continue
            if NFL_DIV_OF.get(ab) and NFL_DIV_OF.get(ab) == NFL_DIV_OF.get(me):
                if best < 3:
                    best, why = 3, me
            elif t and m and t.get('conf') == m.get('conf') and not t.get('elim') and (abs(t['wp'] - m['wp']) <= 0.15 or t['seed'] <= 10):
                if best < 2:
                    best, why = 2, me
        return best, why

    def sunday(self, data, my_days):
        """A Sunday the Bears and Eagles don't play (Dec 20, Jamie): the lights pick one afternoon game at a time.
        1. A rooting game: a division rival, or a team in the playoff race, against someone: the lights take the side your
           teams need to win (its colors, brighter ahead, its scores' shows, a win show if it wins).
        2. Else the game of the day: the best matchup on the field (both teams' records).
        The pick holds until its game ends (a rooting game takes over from a game of the day right away).
        3. Late (the last 5:00 of the 4th or overtime, within 8): the glow goes to the closest of those finishes if the pick isn't one."""
        self.sun = None
        if not self.cfg.get('sunday_picks', True):
            return
        now = local_time(datetime.datetime.now(datetime.timezone.utc).isoformat(), self.cfg['timezone'])
        if now.weekday() != 6 or now.date() in my_days:
            return
        G = []
        for ev in data.get('events', []):
            try:
                comp = ev['competitions'][0]
                side = {c['homeAway']: c for c in comp['competitors']}
                kt = local_time(ev['date'], self.cfg['timezone'])
                stt = comp.get('status') or ev.get('status') or {}
                state = stt['type']['state']
                if kt.date() != now.date() or kt.hour >= 18:
                    continue                                          # (Sunday night is prime time: its own glow)
                ab = {x: str(side[x]['team'].get('abbreviation') or '').upper() for x in ('away', 'home')}
                sc = {x: int(side[x].get('score') or 0) for x in ('away', 'home')}
                G.append({'id': str(ev.get('id')), 'ab': ab, 'state': state, 'per': int(stt.get('period') or 0), 'secs': clock_secs({'status': stt}),
                          'margin': abs(sc['away'] - sc['home']), 't': kt.timestamp()})
            except (KeyError, IndexError, TypeError, ValueError):
                continue
        if not G:
            return
        day = now.date().isoformat()
        if self.sun_pick.get('day') != day:
            self.sun_pick, self.sun_root = {'day': day}, {}
        live = [g for g in G if g['state'] == 'in']
        def root_of(g):
            ta, wa = self.threat(g['ab']['away'])
            th, wh = self.threat(g['ab']['home'])
            if not ta and not th:
                return None
            against = 'away' if (ta, (self.nfl_tab.get(g['ab']['away']) or {}).get('wp', 0)) >= (th, (self.nfl_tab.get(g['ab']['home']) or {}).get('wp', 0)) else 'home'
            return {'side': 'home' if against == 'away' else 'away', 'against': g['ab'][against], 'level': max(ta, th), 'for': wa if against == 'away' else wh}
        def worth(g):
            wp = lambda x: (self.nfl_tab.get(g['ab'][x]) or {}).get('wp', 0.5)
            return wp('away') + wp('home') - abs(wp('away') - wp('home')) * 0.5
        cur = next((g for g in G if g['id'] == self.sun_pick.get('id')), None)
        roots = [(g, root_of(g)) for g in live]
        roots = [x for x in roots if x[1]]
        if cur is None or cur['state'] == 'post' or (not self.sun_pick.get('root') and roots):
            pick = None
            if roots:
                g, r = max(roots, key=lambda x: (x[1]['level'], -x[0]['margin']))
                pick = {'day': day, 'id': g['id'], 'root': r['side'], 'why': '%s for the %s: against %s' % (g['ab'][r['side']], NFL_NICK.get(r['for'], r['for']), r['against']),
                        'label': 'Rooting: %s vs %s (for the %s)' % (g['ab'][r['side']], r['against'], NFL_NICK.get(r['for'], r['for']))}
                self.sun_root[g['id']] = r['side']
            elif live:
                g = max(live, key=worth)
                pick = {'day': day, 'id': g['id'], 'root': '', 'why': 'game of the day: %s @ %s' % (g['ab']['away'], g['ab']['home']),
                        'label': 'Game of the day: %s @ %s' % (g['ab']['away'], g['ab']['home'])}
            if pick and pick['id'] != self.sun_pick.get('id'):
                if self.sun_pick.get('id'):
                    self.amb.pop(self.sun_pick['id'], None)
                log('Sunday pick:', pick['why'])
            if pick:
                self.sun_pick = pick
            elif cur is not None and cur['state'] == 'post':
                self.sun_pick = {'day': day}
        cur = next((g for g in G if g['id'] == self.sun_pick.get('id')), None)
        crunch = lambda g: g['state'] == 'in' and g['margin'] <= 8 and (g['per'] > 4 or (g['per'] == 4 and 0 <= g['secs'] <= 300))
        close = ''
        if not (cur and crunch(cur)):
            cl = [g for g in live if crunch(g)]
            if cl:
                g = min(cl, key=lambda g: (g['margin'], -g['per'], g['secs']))
                close = g['id']
        old = getattr(self, 'sun_close', '')
        if close != old:
            if old and old != self.sun_pick.get('id'):
                self.amb.pop(old, None)
            if close:
                g = next(g for g in G if g['id'] == close)
                log('Sunday pick: closest finish, %s @ %s (%d points)' % (g['ab']['away'], g['ab']['home'], g['margin']))
            self.sun_close = close
        self.sun = {'pick': self.sun_pick.get('id', ''), 'root': self.sun_pick.get('root', ''), 'close': close, 'label': self.sun_pick.get('label', '')}

    async def illinois(self):
        """Illinois schools in the college football / basketball Top 25 (any poll) count as your teams while ranked."""
        if not self.cfg.get('illinois_ranked', True):
            return
        while True:
            for lg, pth in (('ncaaf', 'football/college-football'), ('ncaab', 'basketball/mens-college-basketball')):
                try:
                    data = await asyncio.to_thread(get_json, ESPN + pth + '/rankings')
                except Exception:
                    continue
                got = set()
                for r in data.get('rankings', []):
                    for x in r.get('ranks', [])[:25]:
                        t = x.get('team') or {}
                        if str(t.get('id')) in IL_IDS or IL_NAMES.match(t.get('location') or ''):
                            got.add(str(t.get('abbreviation') or '').upper())
                got.discard('')
                if got != self.il.get(lg, set()):
                    log('Illinois in the Top 25 (%s): %s' % (lg.upper(), ', '.join(sorted(got)) or 'none'))
                self.il[lg] = got
            await asyncio.sleep(3 * 3600)

    def check(self, lg, data, first=False):
        """One scoreboard: what happened since the last look. Returns True if a game it watches is live."""
        live_any, M = False, self.cfg['moments']
        my_days = set()                                               # the days your NFL teams play (this week's games)
        if lg == 'nfl':
            for ev in data.get('events', []):
                try:
                    if any(self.mine('nfl', c['team'].get('abbreviation')) for c in ev['competitions'][0]['competitors']):
                        my_days.add(local_time(ev['date'], self.cfg['timezone']).date())
                except (KeyError, IndexError, TypeError, ValueError):
                    pass
            self.sunday(data, my_days)
        sun = self.sun if lg == 'nfl' else None
        for ev in data.get('events', []):
            try:
                comp = ev['competitions'][0]
                side = {c['homeAway']: c for c in comp['competitors']}
                a, h = side['away'], side['home']
                stt = comp.get('status') or ev.get('status') or {}
                state, per = stt['type']['state'], int(stt.get('period') or 0)
                comp.setdefault('status', stt)
            except (KeyError, IndexError, TypeError, ValueError):
                continue
            try:
                sa, sh = int(a.get('score') or 0), int(h.get('score') or 0)
            except ValueError:
                continue
            live, fin = state == 'in', state == 'post'
            ours = [x for x in ('away', 'home') if self.mine(lg, side[x]['team'].get('abbreviation'))]
            for x in ours:                                            # (the home colors: whose day it is)
                try:
                    kt = local_time(ev['date'], self.cfg['timezone'])
                    self.mygames['%s:%s:%s' % (lg, str(side[x]['team'].get('abbreviation') or '').upper(), ev.get('id'))] = {
                        'lg': lg, 'ab': str(side[x]['team'].get('abbreviation') or '').upper(), 't': kt.timestamp(), 'day': kt.date(), 'state': state,
                        'post': (ev.get('season') or {}).get('type') == 3, 'seen': time.time()}
                except (KeyError, ValueError, TypeError):
                    pass
            if lg == 'ncaaf' and ((ev.get('season') or {}).get('type') == 3 or re_search(r'\bBowl\b|CFP|College Football Playoff', notes(ev, comp))):
                ours += [x for x in ('away', 'home') if x not in ours and str(side[x]['team'].get('id')) in BOWL_TEAMS]   # Illinois / Northwestern in a bowl: yours
            gid0, rooting = str(ev.get('id')), ''
            if sun and not ours and gid0 in self.sun_root and (live or fin) and (gid0 == sun['pick'] or fin):
                rooting = self.sun_root[gid0]                         # a Sunday rooting game (Dec 20): the side your teams need, like one of yours
                ours = [rooting]
            rv = [x for x in ('away', 'home') if self.rival(lg, side[x]['team'].get('abbreviation'))]
            boo = rv[0] if len(rv) == 1 and rv[0] not in ours else ''   # (Jan 1) Dallas, Green Bay, Notre Dame: whoever plays them is ours for the day
            boo_root = bool(boo and not ours and (live or fin))
            if boo_root:
                rooting = 'home' if boo == 'away' else 'away'
                ours = [rooting]
            big = big_game(lg, ev, comp, side, per, live, fin) if self.cfg['big_games'] else ''
            if sun and not ours and gid0 == sun['close']:
                big = 'closest finish'
            elif sun and not ours and gid0 == sun['pick'] and live:
                big = 'game of the day'
            if big == 'hockey national' and any(v['lg'] in ('nfl', 'ncaaf') for v in self.amb.values()):
                big = ''                                              # football's on: a national-TV hockey game waits (football first)
            if ev.get('_fcs'):
                big = 'FCS playoffs'                                  # an earlier FCS playoff round: the glow when nothing bigger is on, no shows
            if lg == 'nfl' and not self.cfg['primetime_nfl'] and big == 'prime time':
                big = ''
            if lg == 'nfl' and not big and not ours and self.cfg.get('nfl_late_window') and not sun:   # (a Sunday pick day: one game, not all of them)
                try:
                    kt = local_time(ev['date'], self.cfg['timezone'])
                    if kt.hour >= 15 and kt.date() not in my_days:
                        big = 'late game'                             # no Bears / Eagles today: the 3 PM games and later count
                except (KeyError, ValueError, TypeError):
                    pass
            if not ours and not big and self.is_focus(lg, ev.get('id'), a['team'].get('abbreviation'), h['team'].get('abbreviation')):
                big = 'your pick'                                     # the game you're holding with the remote: watched, both teams
            if not ours and not big:
                if str(ev.get('id')) in self.seen:                      # keep its score current (it may turn into a close game)
                    self.seen[str(ev.get('id'))].update({'a': sa, 'h': sh, 'fin': fin, 'state': state})
                else:
                    self.seen[str(ev.get('id'))] = {'a': sa, 'h': sh, 'fin': fin, 'state': state, 'per': per}
                continue
            gid = str(ev.get('id'))
            self.games[gid] = (str(a['team'].get('abbreviation') or ''), str(h['team'].get('abbreviation') or ''))
            if lg == 'ncaab' and football_season() and self.cfg.get('cbb_wait_for_football', True) and not self.is_focus(lg, gid, *self.games[gid]):
                continue                                              # college hoops during football season (Dec 19, Jamie): only a game you hold
            self.names[gid] = (team_word(a['team']), team_word(h['team']))
            if fin and self.focus and self.focus.get('end') == 'final' and self.is_focus(lg, gid, *self.games[gid]):
                self.focus['until'] = min(self.focus['until'], time.time() + 900)   # held until the final: done 15 minutes after it
            if ours and live:
                self.glow_note(lg, gid, comp, side, ours, sa, sh, per)
                if rooting:
                    self.amb[gid]['rooting'] = True
            elif not ours and live and self.cfg.get('glow_big_games', True) and \
                    (big in PREMIER or self.is_focus(lg, gid, *self.games[gid])):   # (the game you hold, whatever else it is: a close one, an upset)
                self.glow_lead(lg, gid, comp, side, sa, sh, per, big if big in PREMIER else 'your pick')    # the leader's colors
            elif ours and state == 'pre' and self.cfg.get('pregame', True) and not rooting:
                try:
                    t0 = datetime.datetime.fromisoformat(str(ev.get('date')).replace('Z', '+00:00')).timestamp()
                except (ValueError, TypeError):
                    t0 = 0
                if 0 < t0 - time.time() <= 30 * 60:                   # pregame: the bulbs fade into your team's colors
                    self.glow_note(lg, gid, comp, side, ours, 0, 0, 0)
                    self.amb[gid]['pre'] = True
                    self.amb[gid]['t0'] = t0                          # (Dec 30: brighter as kickoff gets closer)
                    if self.sound.on(self.movie) and self.edge(gid + ':pre', True):
                        nm = team_word(side[ours[0]]['team'])
                        tv = ''
                        for b in comp.get('broadcasts') or []:
                            tv = tv or ', '.join(b.get('names') or [])
                        self.call_later('%s %s off in about 30 minutes%s.' % (nm, 'kick' if lg in ('nfl', 'ncaaf') else 'start', ' on ' + tv if tv else ''), 'pregame')
                else:
                    self.amb.pop(gid, None)
            elif not ours and state == 'pre' and self.cfg.get('glow_big_games', True) and self.is_focus(lg, gid, *self.games[gid]):
                self.glow_pick_pre(lg, gid, side)                     # a game you picked that hasn't started: both teams' colors, softly
            else:
                self.amb.pop(gid, None)
            if live:
                live_any = True
                if ours and not rooting:
                    self.livegames[gid] = (lg, self.games[gid][0], self.games[gid][1], time.time())
            else:
                self.livegames.pop(gid, None)
            p = self.seen.get(gid)
            try:                                                      # game seconds gone by on this copy (to tell a lagging copy from a score taken back)
                ck = float((ev.get('status') or comp.get('status') or {}).get('clock'))
                clk = int(per) * 900 + (900 - ck) if per else None
            except (TypeError, ValueError):
                clk = None
            low = None
            if p and not first and state == 'in' and (sa < p['a'] or sh < p['h']):
                # an older copy of ESPN's scoreboard than the last look (or than a TV's score): a score doesn't go back
                # down, so keep the higher one; when the copy catches up it's nothing new (Dec 15: a show came
                # minutes after the score, when a lagging copy went back down and then up again).
                # (Dec 26, the dress rehearsal: but a score taken back on replay stayed forever and came back with the next score.)
                # Lower AND newer (the clock 45+ game seconds past where it was at that score), or lower for 4 minutes: taken back.
                low = p.get('low') or time.time()
                if (p.get('clk') is not None and clk is not None and clk - p['clk'] >= 45) or time.time() - low >= 240:
                    log('score taken back: %s %s %d-%d (was %d-%d)' % (lg.upper(), gid, sa, sh, p['a'], p['h']))
                    low = None
                else:
                    sa, sh = max(sa, p['a']), max(sh, p['h'])
            up = not p or sa + sh != p['a'] + p['h']
            self.seen[gid] = {'a': sa, 'h': sh, 'fin': fin, 'state': state, 'per': per, 'low': low,
                              'clk': clk if up or not p or p.get('clk') is None else p.get('clk')}
            sit = comp.get('situation') or {}
            lp = sit.get('lastPlay') or {}
            prev_play = self.plays.get(gid)
            self.plays[gid] = str(lp.get('id') or lp.get('text') or '')
            if first or p is None:                                    # first look at this game: its score is the starting point
                continue
            if ev.get('_fcs') and not self.is_focus(lg, gid, *self.games[gid]):
                continue                                              # (glow only: its touchdowns don't get shows unless you hold the game)
            if lg in ('nfl', 'ncaaf') and sa + sh > p['a'] + p['h'] and sa >= p['a'] and sh >= p['h'] and (live or fin):
                self.post_score(lg, gid, a, h, sa, sh, lp)                # the TVs: right now (one trigger, Dec 14)
            prio = 0 if ours and not rooting else 1
            sides = ours if ours and not self.cfg['opponents'] else ['away', 'home']
            tag = (' (' + big + ')') if big and not ours else (' (rooting)' if rooting else '')
            if boo:
                sides = [x for x in sides if x != boo]                # (never a show for them)
                if boo_root:
                    tag = ' (rooting against %s)' % str(side[boo]['team'].get('abbreviation') or '')
            # kickoff / tip-off
            if M.get('kickoff') and p['state'] == 'pre' and live and (ours or big in ('Super Bowl', 'NFL playoffs', 'prime time', 'bowl / CFP', 'conference title', 'top-10 matchup', 'title series', 'your pick')):
                t1 = side[ours[0]]['team'] if ours else a['team']
                t2 = (h if (not ours or ours[0] == 'away') else a)['team']
                self.add(lg, gid + ':kick', t1, 'kickoff' + tag, 'kick', prio, cols2=team_colors(lg, t2))
            basket = lg in ('nba', 'ncaab', 'wnba')
            if basket or not (live or fin):
                self.final(lg, gid, side, sa, sh, fin, p, ours, sides, basket, tag, prio, boo if boo_root else '')
                continue
            # turnovers a TV saw first (its play-by-play is ahead of the scoreboard): the show now, not when the scoreboard catches up
            th = self.take_to_hint(lg, gid, side) if lg in ('nfl', 'ncaaf') and M.get('turnovers') and live else None
            if th:
                for x in ('away', 'home'):
                    if str(side[x]['team'].get('abbreviation') or '') == th['team'] and x in sides:
                        log('turnover from the %s first: %s' % (th['screen'] or 'TV', th['team']))
                        self.add(lg, gid + ':to:hint%d' % int(th['at']), side[x]['team'], 'turnover' + tag, 'turnover', prio, gap=0)
                        self.to_done[gid] = time.time()
            # turnovers (football): an interception or fumble recovery, from the last play
            if lg in ('nfl', 'ncaaf') and M.get('turnovers') and self.plays[gid] and self.plays[gid] != prev_play and \
                    time.time() - self.to_done.get(gid, 0) > 180 and \
                    not (str(prev_play or '').startswith('hint') and str(lp.get('text', '')) == self.hint_play.get(gid)):   # (the same play a TV sent first)
                txt = (str(lp.get('text', '')) + ' ' + str((lp.get('type') or {}).get('text', ''))).lower()
                six = 'touchdown' in txt or sa - p['a'] >= 6 or sh - p['h'] >= 6   # a pick-six / fumble return TD: just the touchdown show (Dec 15)
                if any(k in txt for k in ('intercept', 'fumble recovery', 'recovered by', 'fumble return', 'pick six', 'pick-six')) and 'no play' not in txt and not six:
                    took = str((sit.get('possession') or (lp.get('end') or {}).get('team', {}).get('id') or ''))
                    for x in ('away', 'home'):
                        if str(side[x]['team'].get('id')) == took and x in sides:
                            self.add(lg, gid + ':to:' + self.plays[gid], side[x]['team'], 'turnover' + tag, 'turnover', prio, gap=0)
                            self.to_done[gid] = time.time()
            # scores
            for x, d in (('away', sa - p['a']), ('home', sh - p['h'])):
                if boo and x == boo and d >= 6 and lg in ('nfl', 'ncaaf') and self.cfg['moments'].get('touchdowns', True):
                    self.add(lg, gid + ':boo:' + x, side[x]['team'], 'touchdown (ugh)', 'boo', 1)   # (Jan 1) their touchdown: the room deflates
                    continue
                if d <= 0 or x not in sides:
                    continue
                kind, what = ('td' if lg in ('epl', 'ucl') else ('goal' if lg == 'nhl' else 'quick')), 'goal'
                if lg in ('nfl', 'ncaaf'):
                    if d < 2:
                        continue                                      # the extra point: part of the touchdown
                    tdk = self.__dict__.setdefault('td_seen', {})
                    if d >= 6:
                        kind, what = 'td', 'touchdown'
                        tdk[gid + ':' + x] = time.time()              # (Dec 31: the try that may follow belongs to this touchdown)
                    elif d == 3:
                        kind, what = 'fg', 'field goal'                # its own show: the kick through, then 3 flashes (Dec 14)
                    else:
                        txt2 = (str(lp.get('text', '')) + ' ' + str((lp.get('type') or {}).get('text', ''))).lower()
                        conv = any(k in txt2 for k in ('conversion', 'two-point', '2-point', '2pt'))
                        if not conv and ('safety' in txt2 or 'free kick' in txt2 or time.time() - tdk.get(gid + ':' + x, 0) > 6 * 60):
                            kind, what = 'safety', 'safety'            # the hit, then 2 flashes (Dec 14). (Dec 31, Jamie: Nebraska's safety: the last play
                        else:                                          # is often the free kick by now, and only a touchdown just before makes it a try)
                            what = 'two points'
                elif lg == 'mlb':
                    txt = str(lp.get('text', '')) + ' ' + str((lp.get('type') or {}).get('text', ''))
                    if not any(k in txt.lower() for k in ('home run', 'homer', 'grand slam')):
                        continue                                      # baseball: home runs only
                    what = 'home run'
                # a game-winner: takes the lead (or wins it) in the last 10 seconds, overtime, or a walk-off
                mine_now, theirs_now = (sa, sh) if x == 'away' else (sh, sa)
                mine_was, theirs_was = (p['a'], p['h']) if x == 'away' else (p['h'], p['a'])
                late = fin or (per >= 4 and 0 <= clock_secs(comp) <= 10) or (lg in ('nfl', 'ncaaf') and per > 4)
                if lg == 'mlb':
                    late = fin and x == 'home'
                if M.get('game_winners') and late and mine_now > theirs_now and mine_was <= theirs_was:
                    kind, what = 'gw', 'GAME-WINNING ' + what
                self.add(lg, gid + ':' + x, side[x]['team'], what + tag, kind, prio)
            self.final(lg, gid, side, sa, sh, fin, p, ours, sides, basket, tag, prio, boo if boo_root else '')   # (after the winning score's own show)
        return live_any

    # ---------------- milestones (Wembanyama, Bears records, Ronaldo's 1,000th)
    def _load_done(self):
        try:
            with open(os.path.join(HOME, 'milestones-done.json')) as f:
                return set(json.load(f))
        except Exception:
            return set()

    def mark(self, key):
        self.done.add(key)
        try:
            with open(os.path.join(HOME, 'milestones-done.json'), 'w') as f:
                json.dump(sorted(self.done), f)
        except Exception:
            pass

    def cr7_total(self, keys):
        """Ronaldo's career total: the trackers job's count, plus goals it hasn't counted yet (by match)."""
        c = self.trk.get('cr7') or {}
        if not c.get('total'):
            return 0
        per = {}
        for k in keys:
            e = k.split(':')[0]
            per[e] = per.get(e, 0) + 1
        ev = c.get('events') or {}
        return int(c['total']) + sum(max(0, n - int(ev.get(e, 0))) for e, n in per.items())

    async def trackers(self):
        """data/trackers.json, from the hub's copy of the site (or GitHub): every 20 minutes."""
        while True:
            for url in ((NTFY[0].replace('/hub/', '/') + 'data/trackers.json') if NTFY[0].startswith('http://127.') else '', RAW.replace('/tools/lights', '') + '/data/trackers.json'):
                if not url:
                    continue
                try:
                    self.trk = await asyncio.to_thread(get_json, url)
                    break
                except Exception:
                    continue
            await asyncio.sleep(1200)

    def drift_sec(self):
        """How often game / party mode's colors move on: party drift every 4 seconds, party beat never here (its own loop), TV mode never."""
        v, g = self.mode_vibe(), self.game or {}
        if v == 'party':
            return 4 if g.get('style') != 'beat' else 10 ** 9
        return 10 ** 9 if v == 'tv' else 30

    async def party_beat(self):
        """(Dec 31, Jamie) party mode's Beat: a gentle pulse at party tempo (party_bpm, 120), new colors every 8 beats. It waits for
        a show (your team's touchdown) and for the lights to be off or on hold."""
        from kasa import Module
        n = 0
        while True:
            g = self.game or {}
            if self.mode_vibe() != 'party' or g.get('style') != 'beat' or not getattr(self, 'mode_lit', False) or self.off or self.held() or self.bulbs.busy:
                await asyncio.sleep(1)
                continue
            beat = 60.0 / max(60, min(180, float(self.cfg.get('party_bpm', 120))))
            t0 = time.time()
            ips = list(self.cfg['bulbs'])
            order = {ip: i for i, ip in enumerate(self.bulbs.ordered(ips))}
            pb = max(5, min(100, int(self.cfg.get('party_brightness', 70))))
            up, ph = n % 2 == 0, n // 8

            async def pulse(d):
                if Module.Light not in d.modules:
                    return
                hh, sat = led_hsv(PARTY_COLS[(order.get(d.host, 0) * 2 + ph) % len(PARTY_COLS)])
                await d.modules[Module.Light].set_hsv(hh, sat, pb if up else max(3, pb // 3), transition=80 if up else int(beat * 700))

            try:
                await asyncio.wait_for(self.bulbs._each(pulse, ips), timeout=beat * 2)
            except Exception:
                pass
            n += 1
            await asyncio.sleep(max(0.05, beat - (time.time() - t0)))

    def mode_vibe(self):
        """'party' or 'tv' while one of those modes is on, else ''."""
        g = self.game or {}
        return g.get('vibe') if self.movie and time.time() < self.movie and g.get('vibe') in MODE_VIBES else ''

    def nye_go(self, at, label):
        if self.movie and time.time() < self.movie and not self.mode_vibe():   # (party and TV mode count down too)
            log('skipped (movie night / game mode):', label)
            return
        self.seq += 1
        self.enqueue((0, self.seq, at, time.time(), 'nye', ['f5c542', 'b48cff'], None, label, None))
        log('New Year: the lights count down at %s' % time.strftime('%H:%M:%S', time.localtime(at)))

    async def nye(self):
        """(Dec 29, Jamie) 11:59:50 PM on New Year's Eve: the lights count down with the screens and sparkle at midnight (once a
        year; skipped like any show when the lights are off or on hold, and in movie night or game mode). nye_lights: false turns it off."""
        while True:
            now = datetime.datetime.now()
            go = datetime.datetime(now.year + 1, 1, 1) - datetime.timedelta(seconds=10)
            wait = (go - now).total_seconds()
            if wait > 90:
                await asyncio.sleep(min(wait - 60, 3600))
                continue
            await asyncio.sleep(max(0, wait - 3))
            if self.cfg.get('nye_lights', True):
                self.nye_go(time.time() + max(0, (go - datetime.datetime.now()).total_seconds()), 'NEW YEAR countdown')
            await asyncio.sleep(120)

    async def milestones(self):
        """Every 30 seconds while the Spurs or the Bears are on: the box score, for Wembanyama's line and a Bears record."""
        if not self.cfg.get('milestones', True):
            return
        while True:
            await asyncio.sleep(30)
            for gid, (lg, aw, hm, t0) in list(self.livegames.items()):
                if time.time() - t0 > 600:
                    continue                                          # not seen for 10 minutes: over
                try:
                    if lg == 'nba' and 'SA' in (aw, hm):
                        await self.wemby_check(gid)
                    elif lg == 'nfl' and 'CHI' in (aw, hm):
                        await self.bears_check(gid)
                except Exception as e:
                    log('milestones:', type(e).__name__, e)

    def _box(self, data, team_ab):
        out = {}
        for tp in (data.get('boxscore') or {}).get('players', []):
            if str((tp.get('team') or {}).get('abbreviation', '')).upper() != team_ab:
                continue
            for c in tp.get('statistics', []):
                lab = c.get('labels') or []
                for a in c.get('athletes', []):
                    nm = (a.get('athlete') or {}).get('displayName', '')
                    out.setdefault(nm, {})[c.get('name', '')] = dict(zip(lab, a.get('stats') or []))
        return out

    async def wemby_check(self, gid):
        w = self.trk.get('wemby') or {}
        data = await asyncio.to_thread(get_json, ESPN + 'basketball/nba/summary?event=' + gid)
        box = self._box(data, 'SA')
        me = next((v for k, v in box.items() if 'Wembanyama' in k), None)
        if not me:
            return
        st = next(iter(me.values()))
        def n(k):
            try:
                return float(str(st.get(k, '0')).replace(',', ''))
            except ValueError:
                return 0.0
        line = {k: n(k) for k in ('PTS', 'REB', 'AST', 'BLK', 'STL')}
        base = self.mbase.setdefault('wem:' + gid, {x['stat']: x['now'] for x in (w.get('next') or [])})   # career numbers as of tip-off
        hits = []
        if line['BLK'] >= 10:
            hits.append(('wem:%s:blk10' % gid, '10 BLOCKS'))
        if sum(1 for k in line if line[k] >= 10) >= 3:
            hits.append(('wem:%s:td' % gid, 'TRIPLE-DOUBLE'))
        for x in (w.get('next') or []):
            if base.get(x['stat'], 0) + line.get(x['stat'], 0) >= x['at']:
                hits.append(('wem:%s:%s' % (x['stat'], x['at']), '%d %s' % (x['at'], x['label'].upper())))
        new = [(k, w2) for k, w2 in hits if k not in self.done]
        for k, w2 in new:
            self.mark(k)
        if new:                                                       # two at once (10 blocks and a triple-double): one show
            self.add('nba', 'mile:' + new[0][0], {'abbreviation': 'SA'}, 'WEMBANYAMA ' + ' + '.join(w2 for k, w2 in new), 'wemby', 0, gap=0)

    async def bears_check(self, gid):
        rows = (self.trk.get('bears') or {}).get('records') or []
        if not rows:
            return
        data = await asyncio.to_thread(get_json, ESPN + 'football/nfl/summary?event=' + gid)
        box = self._box(data, 'CHI')
        cat = {'passingYards': ('passing', 'YDS'), 'rushingYards': ('rushing', 'YDS'), 'receivingYards': ('receiving', 'YDS'), 'sacks': ('defensive', 'SACKS')}
        season = datetime.date.today().year if datetime.date.today().month >= 6 else datetime.date.today().year - 1
        for r in rows:
            key = 'bears:%d:%s' % (season, r['cat'])
            if key in self.done or r['cat'] not in cat or not r.get('player'):
                continue
            base = self.mbase.setdefault('%s:%s' % (gid, r['cat']), float(r.get('now') or 0))   # his season total as of kickoff
            if base > r['record']:
                self.mark(key)                                        # already past it before this game: no show
                continue
            group, col = cat[r['cat']]
            st = (box.get(r['player']) or {}).get(group) or {}
            try:
                tonight = float(str(st.get(col, '0')).replace(',', '') or 0)
            except ValueError:
                tonight = 0
            if base + tonight > r['record']:
                self.mark(key)
                self.add('nfl', 'mile:' + key, {'abbreviation': 'CHI'}, 'BEARS RECORD: %s, %s' % (r['player'], r['label']), 'bearsrec', 0, gap=0)

    def after_score(self, gid, sa, sh, pos, yds):
        """True between a score and the next kickoff: the feed keeps the scoring team's ball at the try spot (the 15 or the 2)
        through the extra point, the commercial and the kickoff, which reads like the red zone. Over when the ball changes
        hands (the kickoff), it's out past the 20 (an onside kick they kept), or after 15 minutes. Both red zone glows wait
        (your team's colors, and the amber for the other team near your end zone). Not before the score's light show has played:
        the red zone carries on until then (delay_sec, the queue), so the lights never give the score away early."""
        old, self.sc[gid] = self.sc.get(gid), (sa, sh)
        if old is not None and old != (sa, sh) and sa + sh > sum(old):
            was = self.tryspot.get(gid) or {}                         # (the extra point after a touchdown: the same wait, already shown)
            self.tryspot[gid] = {'pos': pos, 'at': time.time(), 'shown': was.get('shown', False)}
        t = self.tryspot.get(gid)
        if not t:
            return False
        if (pos and t['pos'] and pos != t['pos']) or 20 < yds < 99 or time.time() - t['at'] > 900:   # (99: no ball spot in the feed, e.g. at a break)
            self.tryspot.pop(gid, None)
            return False
        if not t['pos']:
            t['pos'] = pos
        if not t.get('shown'):                                        # the red zone keeps going until the score's light show has played
            if time.time() < t['at'] + float(self.cfg['delay_sec']) + 3 or self.bulbs.busy or not self.queue.empty():
                return False                                          # (no early tell before the TV shows it; the show takes every light)
            t['shown'] = True
        return True

    def glow_note(self, lg, gid, comp, side, ours, sa, sh, per):
        """Game glow: where your team's live game stands (ahead / behind, red zones, a close finish)."""
        ab = lambda x: str(side[x]['team'].get('abbreviation') or '').upper()
        me = ours[0]
        if len(ours) > 1:                                             # both teams yours: the one listed first in your teams
            order = [t.upper() for t in self.cfg['teams'].get(lg, [])]
            me = min(ours, key=lambda x: order.index(ab(x)) if ab(x) in order else 99)
        op = 'home' if me == 'away' else 'away'
        my, th = (sa, sh) if me == 'away' else (sh, sa)
        sit = comp.get('situation') or {}
        rz = opp = False
        pcols = None
        if lg in ('nfl', 'ncaaf'):
            pos = str(sit.get('possession') or '')
            try:
                yds = int(sit.get('yardsToEndzone') or 99)
            except (TypeError, ValueError):
                yds = 99
            held = self.after_score(gid, sa, sh, pos, yds)          # (every update, so it sees each score)
            if pos and (sit.get('isRedZone') or 0 < yds <= 20) and not held and not at_break(comp):
                rz = pos == str(side[me]['team'].get('id'))
                opp = pos == str(side[op]['team'].get('id'))
            if pos and not at_break(comp):                            # the team with the ball (the bar lights, Dec 21)
                pw = me if pos == str(side[me]['team'].get('id')) else (op if pos == str(side[op]['team'].get('id')) else '')   # (Dec 25: as the jersey it's wearing)
                pcols = jersey_cols(lg, side[pw]['team'], jersey_of(lg, side, pw, self.cfg, gid in self.jflip), self.cfg) if pw else None
        reg = {'nfl': 4, 'ncaaf': 4, 'nba': 4, 'wnba': 4, 'ncaab': 2, 'nhl': 3, 'mlb': 9}.get(lg, 2)
        close = {'nfl': 8, 'ncaaf': 8, 'nba': 6, 'wnba': 6, 'ncaab': 6, 'nhl': 1, 'mlb': 2}.get(lg, 1)
        secs = clock_secs(comp)
        tense = abs(my - th) <= close and (per > reg or (per == reg and (lg == 'mlb' or 0 <= secs <= 120)))
        if self.sound.on(self.movie):
            nm = team_word(side[me]['team'])
            if self.edge(gid + ':rz', rz):
                dd = str(sit.get('downDistanceText') or '').replace('&', 'and')
                self.call_later('%s in the red zone%s.' % (nm, ', ' + dd if dd else ''), 'redzone')
            if self.edge(gid + ':tense', tense):
                self.call_later('Close finish. ' + self.score_words(gid), 'close')
        self.amb[gid] = {'lg': lg, 'ab': ab(me), 'cols': team_colors(lg, side[me]['team']), 'ocols': team_colors(lg, side[op]['team']), 'oab': ab(op),
                         'lead': (my > th) - (my < th), 'pcols': pcols, 'prz': bool(rz or opp),
                         'rz': rz, 'opp': opp, 'tense': tense, 'at': time.time(), 'focus': self.is_focus(lg, gid, ab('away'), ab('home')), 'pre': False,
                         'crunch': max(3 if tense else 0, crunch_level(lg, per, secs, abs(my - th))) if per else 0, 'half': long_break(lg, comp)}   # (Dec 30)

    def glow_lead(self, lg, gid, comp, side, sa, sh, per, big):
        """Game glow for a premier game none of your teams is in: the team in the lead, its colors (tied: both teams, trading slowly)."""
        ab = lambda x: str(side[x]['team'].get('abbreviation') or '').upper()
        cols = lambda x: team_colors(lg, side[x]['team'])
        lead = 'away' if sa > sh else ('home' if sh > sa else '')
        sit = comp.get('situation') or {}
        rz = ''
        pside = ''
        if lg in ('nfl', 'ncaaf'):
            pos = str(sit.get('possession') or '')
            try:
                yds = int(sit.get('yardsToEndzone') or 99)
            except (TypeError, ValueError):
                yds = 99
            held = self.after_score(gid, sa, sh, pos, yds)          # (every update, so it sees each score)
            if pos and (sit.get('isRedZone') or 0 < yds <= 20) and not held and not at_break(comp):
                rz = next((x for x in ('away', 'home') if str(side[x]['team'].get('id')) == pos), '')
            if pos and not at_break(comp):                            # the team with the ball (the bar lights, Dec 21)
                pside = next((x for x in ('away', 'home') if str(side[x]['team'].get('id')) == pos), '')
        reg = {'nfl': 4, 'ncaaf': 4, 'nba': 4, 'wnba': 4, 'ncaab': 2, 'nhl': 3, 'mlb': 9}.get(lg, 2)
        close = {'nfl': 8, 'ncaaf': 8, 'nba': 6, 'wnba': 6, 'ncaab': 6, 'nhl': 1, 'mlb': 2}.get(lg, 1)
        secs = clock_secs(comp)
        tense = abs(sa - sh) <= close and (per > reg or (per == reg and (lg == 'mlb' or 0 <= secs <= 120)))
        old = self.amb.get(gid) or {}
        who = ab(lead) if lead else 'tied'
        if old.get('neutral') and old.get('ab') != who:
            log('game glow:', '%s %s-%s %s:' % (ab('away'), sa, sh, ab('home')), (who + ' takes the lead') if lead else 'tied up')
            if lead:
                nm = team_word(side[lead]['team'])
                self.call_later('%s %s the lead, %d to %d.' % (nm, verb_s(nm, 'take'), max(sa, sh), min(sa, sh)), 'leads')
            else:
                self.call_later('Tied up at %d.' % sa, 'leads')
        if self.sound.on(self.movie) and self.edge(gid + ':tense', tense):
            self.call_later('Close finish. ' + self.score_words(gid), 'close')
        split = self.rz_split()                                       # split (Dec 21, Jamie): the TV lights follow the leader, the bar lights the ball
        self.amb[gid] = {'lg': lg, 'ab': who, 'neutral': True, 'big': big, 'margin': abs(sa - sh),
                         'pcols': jersey_cols(lg, side[pside]['team'], jersey_of(lg, side, pside, self.cfg, gid in self.jflip), self.cfg) if pside else None, 'prz': bool(rz),
                         'cols': cols(rz) if (rz and not split) else (cols(lead) if lead else cols('away')),
                         'tie2': '' if lead else (cols('home')[0] or 'ffffff'), 'lead': 1 if lead else 0,
                         'rz': bool(rz), 'opp': False, 'tense': tense, 'at': time.time(),
                         'focus': self.is_focus(lg, gid, ab('away'), ab('home')), 'pre': False, 'close': big == 'closest finish',
                         'crunch': max(3 if tense else 0, crunch_level(lg, per, secs, abs(sa - sh))), 'half': long_break(lg, comp)}   # (Dec 30)

    def glow_pick_pre(self, lg, gid, side):
        """A game picked with the remote before kickoff: the two teams' colors trading slowly, soft, so you can see the pick took.
        At kickoff it becomes the leader glow."""
        if gid not in self.amb:
            log('game glow: your pick, before kickoff:', '%s at %s' % self.names.get(gid, self.games.get(gid, ('', ''))))
        self.amb[gid] = {'lg': lg, 'ab': 'pregame', 'neutral': True, 'pick_pre': True, 'big': 'your pick', 'margin': 0,
                         'cols': team_colors(lg, side['away']['team']), 'tie2': team_colors(lg, side['home']['team'])[0] or 'ffffff',
                         'lead': 0, 'rz': False, 'opp': False, 'tense': False, 'at': time.time(), 'focus': True, 'pre': False}

    def glow_frame(self, v, tick):
        """(color, brightness, fade ms), and whether it pulses."""
        c1 = v['cols'][0] or 'ffffff'
        c2 = v['cols'][1] or c1
        top = max(5, min(100, int(self.cfg.get('glow_brightness', 60))))
        if v.get('pre'):                                              # pregame: a slow fade in (20 seconds) to a soft glow, then (Dec 30, Jamie) a
            left = max(0.0, min(30.0, (float(v.get('t0') or 0) - time.time()) / 60.0)) if v.get('t0') else 30.0   # little brighter every minute,
            k = 0.45 + 0.55 * (1 - left / 30.0) ** 1.5                 # the most in the last ten, to full at kickoff
            return (c1, max(3, int(top * k)), 20000 if left > 29 else 50000), False
        if v.get('neutral'):                                          # a premier game, none of your teams: the leader's colors
            t2 = v.get('tie2') or c2
            if v.get('pick_pre'):                                     # your pick, before kickoff: the two teams, slowly, soft
                return (c1 if tick % 6 < 3 else t2, max(3, int(top * 0.4)), 4000), True
            if v['rz'] and not self.rz_split():                       # a team in the red zone, every light: its colors, back and forth
                return (c1 if tick % 2 else c2, top, 1500), True        # (split, Dec 21: the TV lights stay on the leader; the bar lights have the ball)
            if v['rz'] and self.cfg.get('rz_watch_pulse', True):      # (Dec 27, Jamie: "if I'm watching a game and that team is in the red zone") the TV
                P = v.get('pcols') or v['cols']                       # lights pulse in the colors (jerseys) of the team inside the 20, then back to the leader
                p1 = P[0] or c1
                return (p1 if tick % 2 else (P[1] or p1), top, 1200), True
            if not v['lead']:                                         # tied: both teams' colors trading (faster at a close finish)
                if v.get('crunch', 0) >= 3 or v['tense']:
                    return (c1 if tick % 2 else t2, top, 900), True
                if v.get('crunch', 0) == 2:
                    return (c1 if tick % 2 else t2, top, 1800), True
                return (c1 if tick % 4 < 2 else t2, max(3, int(top * 0.5)), 3000), True
            cr = self.crunch_frame(c1, top, tick, v)
            if cr:                                                    # crunch time (Dec 30): the leader's color, breathing faster as it tightens
                return cr
            return (c1, max(3, int(top * 0.7)), 3000), False
        if v['rz']:                                                   # your team in the red zone: its colors, back and forth
            if self.rz_split():                                       # (split: the glow lights pulse red, the bar lights get the colors)
                return ('ff0000', self.rz_faint(top, tick), 1900), True
            return (c1 if tick % 2 else c2, top, 1500), True
        if v['opp'] and self.rz_split() and self.cfg.get('opp_pulse', True):   # (Dec 27, Jamie) the other team inside your 20: the TV lights a soft
            return ('ffb400', self.rz_faint(top, tick), 1900), True     # amber pulse (the bar lights already wear their colors); your glow again when it's over
        if v['opp'] and not self.rz_split():                          # the other team in your red zone, every light glowing: their colors
            o = v.get('ocols') or ['ffb400', 'ffffff']                  # back and forth (split: the bar lights show it; the TV lights stay calm)
            return ((o[0] or 'ffffff') if tick % 2 else (o[1] or o[0] or 'ffffff'), top, 1500), True
        cr = self.crunch_frame(c1, top, tick, v)
        if cr:                                                        # crunch time (Dec 30, Jamie): your color, breathing faster as it tightens
            return cr
        return (c1, max(3, int(top * {1: 0.7, 0: 0.4, -1: 0.15}[v['lead']])), 3000), False

    def crunch_frame(self, c1, top, tick, v):
        """(Dec 30, Jamie) a tight game late: 1 a slow breath (8 s), 2 faster (4 s), 3 the fast pulse (the old close-finish one).
        lights.json crunch: false = only the last-two-minutes pulse, as before."""
        lv = v.get('crunch', 0) if self.cfg.get('crunch', True) else (3 if v.get('tense') else 0)
        if v.get('tense'):
            lv = 3
        if lv >= 3:
            return (c1, top if tick % 2 else max(3, top // 5), 900), True
        if lv == 2:
            return (c1, top if tick % 2 else max(3, top // 4), 1800), True
        if lv == 1:
            return (c1, top if tick % 4 < 2 else max(3, top // 3), 3600), True
        return None

    HOME_NAME = {'nfl:CHI': 'Bears', 'ncaaf:USC': 'USC', 'ncaaf:WIS': 'Wisconsin', 'mlb:CHW': 'White Sox', 'nba:CHI': 'Bulls', 'nba:SA': 'Spurs', 'nhl:CHI': 'Blackhawks'}

    def home_team(self):
        """Whose colors the room rests in today: (key like 'nfl:CHI', why).
        The Bears on a Bears game day; the White Sox in the playoffs (but not over a Bears game); on a college day USC and
        Wisconsin by the clock (the one playing now, else the next one up; both done: on to the default); otherwise the season's:
        the Bears from September to the Super Bowl, then the Bulls (a Spurs or Blackhawks game day without the Bulls: them),
        the White Sox from late March through August."""
        now, today = time.time(), datetime.date.today()
        G = [g for g in self.mygames.values() if now - g['seen'] < 6 * 3600]
        def on(lg, ab, day=today):
            return [g for g in G if g['lg'] == lg and g['ab'] == ab and g['day'] == day]
        if on('nfl', 'CHI'):
            return 'nfl:CHI', 'Bears game day'
        sox = [g for g in G if g['lg'] == 'mlb' and g['ab'] in ('CHW', 'CWS') and g['post'] and abs((g['day'] - today).days) <= 2]
        if sox:
            return 'mlb:CHW', 'White Sox in the playoffs'
        cf = [g for g in on('ncaaf', 'USC') + on('ncaaf', 'WIS') if g['state'] != 'post']
        if cf:
            live = [g for g in cf if g['state'] == 'in']
            pick = sorted(live or cf, key=lambda g: (g['t'], g['ab'] != 'USC'))[0]
            return 'ncaaf:' + pick['ab'], ('%s playing now' if live else '%s plays next') % self.HOME_NAME['ncaaf:' + pick['ab']]
        m, d = today.month, today.day
        if m >= 9 or m == 1 or (m == 2 and d <= 14):
            return 'nfl:CHI', 'football season'
        if m <= 2 or (m == 3 and d < 25):
            if not on('nba', 'CHI'):
                if on('nba', 'SA'):
                    return 'nba:SA', 'Spurs game day'
                if on('nhl', 'CHI'):
                    return 'nhl:CHI', 'Blackhawks game day'
            return 'nba:CHI', 'basketball season'
        return 'mlb:CHW', 'baseball season'

    def enqueue(self, item):
        """A show into the queue, from the loop or from the remote's thread (there it has to go through the loop, or the shows
        task may not wake up for it)."""
        if self.loop and threading.current_thread() is not threading.main_thread():
            self.loop.call_soon_threadsafe(self.queue.put_nowait, item)
        else:
            self.queue.put_nowait(item)

    def held(self):
        return self.off or bool(self.hold and time.time() < self.hold)

    def power(self, act, src='remote'):
        """One Open / Close at a time (Dec 23: "Alexa, close the bar" then "open the bar" while the close was still going ran both
        at once, so screens went on, off and on again). One that comes in while another is running waits, and only the last one
        asked for runs after it."""
        if getattr(self, 'power_lock', None) is None:
            self.power_lock = threading.Lock()
        self.power_next = (act, src)
        while True:
            if not self.power_lock.acquire(blocking=False):
                log('the bar: %s (%s) after the one that\'s running' % ('OPEN' if act == 'open' else 'CLOSE', src))
                return
            try:
                while self.power_next:
                    act, src = self.power_next
                    self.power_next = None
                    self._power(act, src)
            finally:
                self.power_lock.release()
            if not self.power_next:                                     # (one that came in just as it finished)
                return

    def _power(self, act, src='remote'):
        """Open / close the bar: every screen set up in "screens" on or off (one at a time), the lights with them, and the
        screens' pages told (a screen that isn't set up goes dark on its own page). Runs in its own thread. From the remote or
        the bar switch (Alexa's plug, Dec 23): the switch is set to match, so Alexa, the Kasa app and the remote agree."""
        log('the bar:', 'OPEN' if act == 'open' else 'CLOSE', '(%s)' % src)
        self.post_line({'cmd': 'closed', 'on': act == 'close', 't': int(time.time() * 1000)})
        self.closed = act == 'close'
        save_key('bar_closed', self.closed)                             # (kept: a restart still knows whether the bar is closed)
        if src != 'switch' and (self.cfg.get('bar_switch') or {}).get('ip') and self.loop:
            asyncio.run_coroutine_threadsafe(self.switch_set(act == 'open'), self.loop)
        done = []
        for key in ('main', 'stats', 'bar', 'matchup'):                 # (the Samsung last: on opening it takes a minute)
            if act == 'open' and key != 'matchup' and self.tv_use(key) == 'watching':   # (Dec 26) a TV playing a game: left alone
                app = (self.tvs.get(key) or {}).get('app') or 'a game'
                log('  %s: left alone (watching %s)' % (SCREEN_NAME[key], app))
                done.append('%s: left alone (on %s)' % (SCREEN_NAME[key].split(' (')[0], app))
                continue
            ok, words = power_screen(self.cfg, key, act)
            if ok is None:
                continue
            log('  %s: %s' % (SCREEN_NAME[key], words))
            done.append('%s: %s' % (SCREEN_NAME[key].split(' (')[0], words if ok else 'NOT DONE, ' + words))
        if act == 'close' and not self.off:
            self.closed_lights = True
            asyncio.run_coroutine_threadsafe(self.lights_off(True), self.loop)
        elif act == 'open' and (self.off or getattr(self, 'closed_lights', False)):
            self.closed_lights = False                              # Dec 25, Jamie: opening the bar turns everything on, even after the
            asyncio.run_coroutine_threadsafe(self.lights_off(False), self.loop)   # remote's Lights off (they come back as they were)
        self.power_said = {'act': act, 'at': int(time.time() * 1000), 'done': done}
        self.say()

    async def bar_switch(self):
        """THE BAR SWITCH (Dec 23, Jamie: "Alexa, open the bar"). A spare Kasa plug, named e.g. "The Bar", stands for the bar:
        Alexa already controls Kasa plugs, and this watches it (every 3 s, on the home Wi-Fi). Switched on: Open the bar.
        Switched off: Close the bar. Only a change counts (a restart never opens or closes anything), and the remote's own
        change to it (to keep it in step) does nothing."""
        sw = self.cfg.get('bar_switch') or {}
        ip = sw.get('ip')
        if not ip:
            return
        from kasa import Discover
        log('bar switch: "%s" (%s): turning it on opens the bar, off closes it (Alexa, the Kasa app)' % (sw.get('name', ''), ip))
        self.switch_dev, last, bad = None, None, 0
        while True:
            ip2 = (self.cfg.get('bar_switch') or {}).get('ip') or ip
            if ip2 != ip:                                             # (Dec 28) the finder found it at a new address
                ip, self.switch_dev = ip2, None
            try:
                if self.switch_dev is None:
                    self.switch_dev = await Discover.discover_single(ip, credentials=self.bulbs._creds(), discovery_timeout=5)
                    if self.switch_dev is None:
                        raise RuntimeError('no answer')
                await self.switch_dev.update()
                on = bool(self.switch_dev.is_on)
                self.switch_mac = norm_mac(getattr(self.switch_dev, 'mac', '')) or getattr(self, 'switch_mac', '')
                if bad >= 3:
                    log('bar switch: answering again')
                bad = self.switch_bad = 0
                if last is not None and on != last:
                    if getattr(self, 'switch_expect', None) == on:
                        self.switch_expect = None                     # (the remote's own change: already done)
                    else:                                             # Alexa / the Kasa app: always does it (Dec 23: it only opened if it
                        log('bar switch: %s' % ('ON' if on else 'OFF'))   # thought the bar was closed, and a restart had forgotten that)
                        threading.Thread(target=self.power, args=('open' if on else 'close', 'switch'), daemon=True).start()
                last = on
            except Exception as e:
                bad += 1
                self.switch_bad = bad
                if bad == 3:
                    log('bar switch: not answering (%s: %s): is the plug in, and still at %s? python fancave_lights.py barswitch "%s"' % (type(e).__name__, str(e)[:60], ip, sw.get('name', 'The Bar')))
                d, self.switch_dev = self.switch_dev, None
                if d is not None:
                    try:
                        await d.disconnect()
                    except Exception:
                        pass
            await asyncio.sleep(3)

    async def switch_set(self, on):
        """The bar switch to match the bar (after the remote's Open / Close)."""
        d = getattr(self, 'switch_dev', None)
        if d is None:
            return
        try:
            if bool(d.is_on) == on:
                return
            self.switch_expect = on
            await (d.turn_on() if on else d.turn_off())
        except Exception as e:
            log('bar switch: could not set it (%s)' % type(e).__name__)

    def post_line(self, msg):
        code = str(self.cfg.get('remote_code') or '').lower()
        if code:
            try:
                LINE.post('fancave-remote-' + code, json.dumps(msg))
            except Exception as e:
                log('not sent:', type(e).__name__, e)

    async def lights_off(self, on):
        """The remote's Lights off. On: how every light is now goes into lights-off.json, then every light goes off and stays off
        (no shows, glow or home colors, even after a restart or an update). Off: the lights come back (ones that were already off:
        soft warm white), and the usual rules take over again."""
        if getattr(self, 'off_lock', None) is None:
            self.off_lock = asyncio.Lock()
        async with self.off_lock:                                     # one press at a time: Lights off then Lights on 2 s later mixed up
            await self._lights_off(on)                                # (Dec 15: the off finished last, so the bulbs went dark while it said on)

    async def _lights_off(self, on):
        path = os.path.join(HOME, 'lights-off.json')
        if on and self.off:
            return                                                    # (already off)
        if not on and not self.off and not os.path.exists(path):
            log('lights: already on (remote)')
            await self.bulbs.restore_all({ip: (True, None, 2700, 40) for ip in self.cfg['bulbs']}, 2000)
            self.home_bar = self.home_tv = ''
            return
        if on:
            self.off = True
            save_key('lights_off', True)
            try:
                snap = await self.bulbs.snapshot()
                with open(path, 'w') as f:
                    json.dump({k: list(v) if isinstance(v, tuple) else v for k, v in snap.items()}, f)
            except Exception as e:
                log('lights off: could not save how the lights were:', type(e).__name__, e)
            while self.bulbs.busy:
                await asyncio.sleep(0.5)                              # (a show that's playing: let it finish first)
            await self.bulbs.all_off()
            log('lights: OFF (remote); nothing turns them on until Lights on')
        else:
            self.off = False
            save_key('lights_off', False)
            self.post = []                                            # (a postgame from while they were off: too late now)
            snap = {}
            try:
                with open(path) as f:
                    snap = {k: (v[0], tuple(v[1]) if v[1] else None, v[2], v[3]) for k, v in json.load(f).items()}
                os.remove(path)
            except Exception:
                pass
            back = {ip: (snap[ip] if ip in snap and snap[ip][0] else (True, None, 2700, 40)) for ip in self.cfg['bulbs']}
            await self.bulbs.restore_all(back, 2000)
            self.home_bar = self.home_tv = ''                         # the home colors paint again (daytime)
            log('lights: back ON (remote)')
        self.say()

    def home_target(self):
        """The home colors to show now, or None (switched off, night, movie night)."""
        if not self.home_on or not self.cfg.get('home_colors', True) or (self.movie and time.time() < self.movie):
            return None
        h = datetime.datetime.now().hour
        a, b = int(self.cfg.get('home_start', 8)), int(self.cfg.get('home_end', 23))
        if not ((a <= h < b) if a < b else (h >= a or h < b)):
            return None
        key, why = self.home_team()
        return key, why, COLORS.get(key) or ['ffffff', 'ffffff']

    async def home_paint(self, ips, cols, tag):
        if not ips:
            return
        normal = os.path.join(HOME, 'home-normal.json')             # how the lights were before the team colors (put back at night)
        if not os.path.exists(normal):
            try:
                snap = await self.bulbs.snapshot()
                with open(normal, 'w') as f:
                    json.dump({k: list(v) if isinstance(v, tuple) else v for k, v in snap.items()}, f)
            except Exception as e:
                log('home colors: could not save how the lights were:', type(e).__name__, e)
        await self.bulbs.split(ips, cols, int(self.cfg.get('home_brightness', 40)), 3000)

    async def home_off(self):
        """Night / switched off: the lights back to how they were before the team colors."""
        normal = os.path.join(HOME, 'home-normal.json')
        ips = [ip for ip in self.cfg['bulbs'] if (self.home_bar and ip in self.bulbs.bar_ips()) or (self.home_tv and ip in self.bulbs.glow_ips())]
        self.home_bar = self.home_tv = ''
        try:
            with open(normal) as f:
                snap = {k: (v[0], tuple(v[1]) if v[1] else None, v[2], v[3]) for k, v in json.load(f).items()}
            await self.bulbs.restore_all(snap, 5000, ips)
            os.remove(normal)
        except Exception as e:
            log('home colors: could not put the lights back:', type(e).__name__, e)

    def glow_mode(self, v):
        """The glow in words, for the log: whose game, and what the lights are showing."""
        who = '%s %s' % (v['lg'].upper(), v['ab'])
        split = self.rz_split()
        if v.get('pre'):
            return who + ': pregame fade-in'
        if v.get('pick_pre'):
            return 'your pick, before kickoff: both teams, soft'
        if v['rz'] and v.get('neutral') and split and self.cfg.get('rz_watch_pulse', True):
            return who + ': red zone, TV lights pulse in the colors of the team inside the 20, bar lights too'
        if v['rz']:
            return who + (': red zone, TV lights pulse red, bar lights team colors' if split else ': red zone, team colors back and forth')
        if v.get('opp'):
            return who + ': %s inside your 20, ' % v.get('oab', 'the other team') + (('bar lights their colors, TV lights a soft amber pulse' if self.cfg.get('opp_pulse', True) else 'bar lights their colors, TV lights steady') if split else 'their colors back and forth')
        cw = {1: ', crunch time (slow breath)', 2: ', crunch time (faster)', 3: ', close finish (fast pulse)'}.get(3 if v.get('tense') else v.get('crunch', 0), '')
        if v.get('half') and self.rz_split() and self.cfg.get('half_bar', True):
            cw += ', halftime: the bar lights warm and bright'
        if not v['lead']:
            return who + ': tied' + cw
        if v.get('neutral'):
            return who + ' leading (%s)' % v.get('big', '') + cw
        return who + (' ahead' if v['lead'] > 0 else ' behind') + cw

    def rz_faint(self, top, tick):
        """The red zone's red on the TV lights: a faint, slow pulse (between about 35% and 12% of the glow brightness;
        rz_pulse in lights.json sets the top, 0.35 by default)."""
        hi = max(4, int(top * float(self.cfg.get('rz_pulse', 0.35))))
        return hi if tick % 2 else max(2, hi // 3)

    def rz_split(self):
        return bool(self.cfg.get('rz_split', True)) and bool(self.bulbs.bar_ips())

    def bar_frame(self, v, tick):
        """Split (Dec 21, Jamie): the bar lights in the colors of the team with the ball, the whole drive (brighter inside the
        20), steady, split 2 and 1 between its two colors; the TV lights keep the score (your team's glow, or the leader).
        Back to the home colors at halftime and after the game. "bar_possession": false = the red zone only, as before."""
        if not v or v.get('pre') or v.get('pick_pre') or not self.rz_split():
            return None
        if v.get('half') and self.cfg.get('half_bar', True):          # (Dec 30, Jamie) halftime / intermission: the bar lights warm and bright for
            hb = max(5, min(100, int(self.cfg.get('half_bar_brightness', 90))))   # refills, back to the game when play starts
            return (('ffd29a', 'ffd29a'), hb)
        if not self.cfg.get('bar_possession', True) and not v.get('prz'):
            return None
        C = v.get('pcols')
        top = max(5, min(100, int(self.cfg.get('glow_brightness', 60))))
        if not C and v.get('lg') not in ('nfl', 'ncaaf') and not v.get('neutral') and v.get('cols'):
            C = v['cols']                                             # Dec 25 (Spurs game, the bar lights left green): no "team with the ball"
            c1 = C[0] or 'ffffff'                                     # in basketball / hockey / baseball, so the bar lights wear your team's
            return ((c1, C[1] or c1), max(5, int(top * 0.5)))         # colors for the game, a little dimmer than the TV lights
        if not C:
            return None
        c1 = C[0] or 'ffffff'
        c2 = C[1] or c1
        return ((c1, c2), top if v.get('prz') else max(5, int(top * 0.7)))

    async def movie_dim(self, ips):
        """Movie night: every light eases (movie_fade, 10 s) to a faint warm gold, movie_brightness % (6); the bar lights a little
        brighter, movie_bar_brightness % (14), so you can see to pour. Lights that were off come on to the gold too."""
        from kasa import Module
        bar = self.bulbs.bar_ips()
        ms = int(float(self.cfg.get('movie_fade', 10)) * 1000)

        async def paint(d):
            if Module.Light not in d.modules:
                return
            bri = int(self.cfg.get('movie_bar_brightness', 14) if d.host in bar else self.cfg.get('movie_brightness', 6))
            if not d.is_on:
                await d.modules[Module.Light].set_hsv(36, 75, 1)
                await d.turn_on()
            await d.modules[Module.Light].set_hsv(36, 75, max(1, min(100, bri)), transition=ms)

        await self.bulbs._each(paint, ips)

    async def game_paint(self, ips, phase=0, ms=8000):
        """Game mode (Dec 23, Jamie): a low glow in two colors, the lights taking turns (phase swaps them, so it drifts slowly).
        sports: the team you're playing as (picked on the remote); or a vibe from GAME_VIBES."""
        from kasa import Module
        g = self.game or {}
        order = {ip: i for i, ip in enumerate(self.bulbs.ordered(list(ips)))}
        if g.get('vibe') in MODE_VIBES:                               # (Dec 31, Jamie) party: each light its own party color, drifting to the next;
            strip = set(self.bulbs.glow_ips())                        # TV mode: a low warm glow behind the TV, the bar lights warm and soft
            pb = max(5, min(100, int(self.cfg.get('party_brightness', 70))))

            async def mpaint(d):
                if Module.Light not in d.modules:
                    return
                if g['vibe'] == 'party':
                    c, b = PARTY_COLS[(order.get(d.host, 0) * 2 + phase) % len(PARTY_COLS)], pb
                else:
                    c, b = 'ffb070', int(self.cfg.get('tv_strip', 18)) if d.host in strip else int(self.cfg.get('tv_bar', 30))
                hh, sat = led_hsv(c)
                if not d.is_on:
                    await d.modules[Module.Light].set_hsv(hh, sat, 1)
                    await d.turn_on()
                await d.modules[Module.Light].set_hsv(hh, sat, max(1, min(100, b)), transition=ms)

            await self.bulbs._each(mpaint, ips)
            return
        if g.get('vibe') == 'sports' and g.get('cols'):
            cols, bri = g['cols'], int(self.cfg.get('game_brightness', 40))
        else:
            cols, bri = GAME_VIBES.get(g.get('vibe'), GAME_VIBES['neon'])

        async def paint(d):
            if Module.Light not in d.modules:
                return
            hh, sat = led_hsv(cols[(order.get(d.host, 0) + phase) % 2])
            if not d.is_on:
                await d.modules[Module.Light].set_hsv(hh, sat, 1)
                await d.turn_on()
            await d.modules[Module.Light].set_hsv(hh, sat, max(1, min(100, bri)), transition=ms)

        await self.bulbs._each(paint, ips)

    def kept(self, name, snap=None, drop=False):
        """How the lights were before the glow / red zone took them, kept in a file so a restart in the middle doesn't take the
        game's colors for "how they were" (Dec 16: the TV lights went back to Fresno State red after the bowl). snap: keep it;
        drop: done; neither: the kept one (12 hours at most), or None."""
        path = os.path.join(HOME, 'before-%s.json' % name)
        try:
            if drop:
                os.remove(path)
            elif snap is not None:
                with open(path, 'w') as f:
                    json.dump({'at': time.time(), 'snap': {k: list(v) if isinstance(v, tuple) else v for k, v in snap.items()}}, f)
            else:
                with open(path) as f:
                    j = json.load(f)
                if time.time() - float(j.get('at') or 0) > 12 * 3600:
                    return None
                return {k: (v[0], tuple(v[1]) if v[1] else None, v[2], v[3]) for k, v in j['snap'].items()}
        except Exception:
            pass
        return None

    async def glow_loop(self):
        """Game glow: every 2 seconds, the bulbs follow your live game (a show plays over it, then the glow comes back).
        When the game ends, or you turn it off, the bulbs go back to how they were."""
        saved, active, last, tick, order = None, False, None, 0, list(LEAGUES)
        bsaved = None                                                 # the bar lights as they were, while the red zone has them
        bar_last = None
        gold = self.kept('movie')                                     # movie night: every light as it was before the gold (one from before a restart: put back)
        painted, phase, drift_at = -1, 0, 0                           # game mode: which pick the lights show, and when they last drifted
        while True:
            await asyncio.sleep(2)
            tick += 1
            now = time.time()
            if tick % 150 == 0:
                self.say()                                            # check in with the remote's list every 5 minutes
            for k in [k for k, v in self.amb.items() if now - v['at'] > 150]:
                self.amb.pop(k, None)                                 # not seen for a minute: over, or no longer watched
            if self.held():
                continue                                              # the remote's Hold lights: nothing changes them
            pick = None
            if self.movie and now > self.movie:
                self.movie = 0
                log('movie night: over, the lights are back on')
                self.say()
            if self.post and not self.bulbs.busy and self.queue.empty() and now >= self.post[0]['at']:
                fx = self.post.pop(0)                                 # postgame, after the win show (if any) has played
                if self.movie:
                    continue
                try:
                    G = self.bulbs.glow_ips()
                    base = saved if active else await self.bulbs.snapshot(G)
                    c1 = fx['cols'][0] or 'ffffff'
                    if fx['res'] == 'w':                              # a win: the team color, full, then ease back over a minute
                        log('postgame: win, easing back over a minute')
                        await self.bulbs.glow(c1, 100, 1000)
                        await asyncio.sleep(4)
                        await self.bulbs.restore_all(base, 60000, G)
                    else:                                             # a loss: one slow fade
                        log('postgame: loss, one slow fade')
                        await self.bulbs.glow(c1, 25, 3000)
                        await asyncio.sleep(4)
                        await self.bulbs.restore_all(base, 20000, G)
                    active, last = False, None
                    self.kept('glow', drop=True)
                except Exception as e:
                    log('postgame failed:', type(e).__name__, e)
                continue
            if self.amb_on and self.amb and not self.movie:
                pick = sorted(self.amb.values(), key=lambda v: (not v['focus'],                                # the game you hold, then
                                                               bool(v.get('pre') or v.get('pick_pre')),                       # a game being played over another's pregame (Dec 25), then football
                                                               not v.get('close'),                                            # (a Sunday pick day's closest finish, late)
                                                               v['lg'] not in ('nfl', 'ncaaf'),                               # (yours or a premier game) over every
                                                               bool(v.get('neutral')),                                        # other sport (the Blackhawks wait), your teams, then
                                                               PREMIER.index(v['big']) if v.get('big') in PREMIER else 0,   # the biggest premier game,
                                                               v.get('margin', 0) if v.get('neutral') else 0,                # the closest one
                                                               order.index(v['lg']) if v['lg'] in order else 99))[0]
            if self.bulbs.busy:
                continue
            try:                                                      # the home colors: the bar lights (and the TV lights while nothing glows)
                ht = self.home_target()
                if ht:
                    if ht[0] + ht[1] != self.home_said:
                        self.home_said = ht[0] + ht[1]
                        log('home colors: %s (%s)' % (self.HOME_NAME.get(ht[0], ht[0]), ht[1]))
                    if bsaved is None and self.home_bar != ht[0]:
                        await self.home_paint(self.bulbs.bar_ips(), ht[2], 'bar')
                        self.home_bar = ht[0]
                    if not pick and not active and self.home_tv != ht[0]:
                        await self.home_paint(self.bulbs.glow_ips(), ht[2], 'tv')
                        self.home_tv = ht[0]
                elif self.home_bar or self.home_tv:
                    if self.home_said:
                        log('home colors: off (night, switched off or movie night), the lights back to how they were')
                        self.home_said = ''
                    await self.home_off()
            except Exception as e:
                log('home colors failed:', type(e).__name__, e)
            try:
                bf = self.bar_frame(pick, tick)
                if bf:
                    if bsaved is None:
                        bsaved = self.kept('bar') or await self.bulbs.snapshot(self.bulbs.bar_ips())   # (one from before a restart wins)
                        self.kept('bar', bsaved)
                        log('halftime: the bar lights warm and bright' if pick.get('half') else ('the bar lights take the colors of the team with the ball' if pick['lg'] in ('nfl', 'ncaaf') else 'the bar lights wear %s colors for the game' % pick.get('ab', '')))
                        bar_last = None
                    if bf != bar_last:                                # set once (and again only when the ball changes hands, or a red zone starts or ends)
                        await self.bulbs.split(self.bulbs.bar_ips(), list(bf[0]), bf[1], 1500)
                        bar_last = bf
                elif bsaved is not None:
                    await self.bulbs.restore_all(bsaved, 2000, list(bsaved))
                    bsaved = None
                    self.kept('bar', drop=True)
                    self.home_bar = ''                                # (the home colors go back on, even over a change made in the Kasa app)
                    log('no team with the ball (halftime, the final): the bar lights are back to how they were')
            except Exception as e:
                log('red zone bar lights failed:', type(e).__name__, e)
            try:                                                      # movie night (Dec 21, Jamie): the house lights down to a faint gold, like a theater
                mv = bool(self.movie and now < self.movie)
                if mv and gold is None and not self.off and not active and bsaved is None and not self.home_bar and not self.home_tv and not self.bulbs.busy:
                    if self.cfg.get('movie_gold', True) or self.game:
                        ips = list(self.cfg['bulbs'])
                        gold = await self.bulbs.snapshot(ips)
                        self.kept('movie', gold)
                        if self.game:
                            await self.game_paint(ips, phase)
                            log(({'party': 'party mode', 'tv': 'TV mode'}.get(self.mode_vibe()) or 'game mode') + ': the lights to', self.game['vibe'] + (' (%s)' % self.game['style'] if self.game.get('style') else ''), self.game.get('name') or '')
                        else:
                            await self.movie_dim(ips)
                            log('movie night: the lights ease down to gold')
                        painted, drift_at = self.game_rev, now
                        self.mode_lit = True
                elif mv and gold is not None and not self.off and not self.bulbs.busy and (painted != self.game_rev or (self.game and now - drift_at > self.drift_sec())):
                    ips = list(self.cfg['bulbs'])                     # game mode: a new pick, or the slow drift (the colors trade places)
                    if painted == self.game_rev:
                        phase += 1                                    # (Dec 31: a count, so party mode walks through its five colors)
                    if self.game:
                        await self.game_paint(ips, phase, (3500 if self.mode_vibe() == 'party' else 8000) if painted == self.game_rev else 3000)
                    else:
                        await self.movie_dim(ips)
                    if painted != self.game_rev:
                        log('game mode:' if self.game else 'movie night:', 'the lights to', (self.game or {}).get('vibe', 'gold'), (self.game or {}).get('name') or '')
                    painted, drift_at = self.game_rev, now
                elif not mv and gold is not None and not self.off and not self.bulbs.busy:
                    self.mode_lit = False
                    await self.bulbs.restore_all(gold, int(float(self.cfg.get('movie_fade', 10)) * 1000), list(gold))
                    gold = None
                    self.kept('movie', drop=True)
                    self.home_bar = self.home_tv = ''
                    log('movie night over: the lights ease back to how they were')
            except Exception as e:
                log('movie night lights failed:', type(e).__name__, e)
            try:
                if not pick:
                    if active and not self.post:                      # (a postgame coming: it does the easing back)
                        await self.bulbs.restore_all(saved, 0, list(saved or {}))
                        active, last = False, None
                        self.kept('glow', drop=True)
                        self.home_tv = ''
                        log('game glow: off, the bulbs are back to how they were')
                    continue
                if not active:
                    saved, active = self.kept('glow') or await self.bulbs.snapshot(self.bulbs.glow_ips()), True   # (one from before a restart wins)
                    self.kept('glow', saved)
                    log('game glow: on for', pick['lg'].upper(), pick['ab'] + (' (leading, %s)' % pick['big'] if pick.get('neutral') else ''))
                frame, pulse = self.glow_frame(pick, tick)
                md = self.glow_mode(pick)
                if md != self.glow_said:                              # what the lights are doing, in the log (once per change)
                    self.glow_said = md
                    log('game glow:', md)
                if pulse or frame != last:
                    await self.bulbs.glow(*frame)
                    last = frame
            except Exception as e:
                log('game glow failed:', type(e).__name__, e)

    def final(self, lg, gid, side, sa, sh, fin, p, ours, sides, basket, tag, prio, boo=''):
        """The final: your team won (every sport): the victory show; big basketball games: the winner."""
        if not fin or p['fin'] or sa == sh:
            return
        w = 'away' if sa > sh else 'home'
        if boo:                                                       # (Jan 1) a team we root against: their loss is the party, their win is nothing
            if w != boo and self.cfg['moments'].get('wins'):
                self.add(lg, gid + ':win', side[w]['team'], '%s LOSE' % str(side[boo]['team'].get('abbreviation') or ''), 'rivalloss', prio)
            return
        if ours and self.cfg.get('postgame', True):
            me = ours[0]
            self.post.append({'res': 'w' if w in ours else 'l', 'cols': team_colors(lg, side[w if w in ours else me]['team']),
                              'at': time.time() + float(self.cfg['delay_sec']) + 3})
        if ours and w not in ours:
            nm = team_word(side[ours[0]]['team'])
            self.call_later('Final. %s %s, %d to %d.' % (nm, verb_s(nm, 'fall'), max(sa, sh), min(sa, sh)), 'finals')
        if ours and w in ours and self.cfg['moments'].get('wins'):
            self.add(lg, gid + ':win', side[w]['team'], 'WIN', 'win', prio)   # (prio: 0 your teams, 1 a Sunday rooting game)
        elif basket and w in sides:
            self.add(lg, gid + ':win', side[w]['team'], 'win' + tag, 'quick', prio)
        elif 'Super Bowl' in tag and w in sides:                      # the Super Bowl champions: the victory show in their colors (Dec 14)
            self.add(lg, gid + ':win', side[w]['team'], 'SUPER BOWL CHAMPIONS', 'win', prio)

    def add(self, lg, key, team, what, kind, prio, cols2=None, gap=75):
        now = time.time()
        if gap and now - self.last.get(key, 0) < gap and kind not in ('gw', 'win'):   # the same team again within a minute: one show
            return
        self.last[key] = now
        said = kind                                                   # (the call goes by what happened: a touchdown, before it becomes a dance / fight song)
        simple = said == 'td' and self.cfg.get('td_simple', True)    # (Dec 25) the plain team-color flash
        if kind == 'td' and self.cfg.get('dance', True) and not simple:
            kind = 'dance'                                            # every touchdown the lights show (your teams, big games, the game you're holding): a dance
            spec = fight_of(lg, team) if self.cfg.get('fight_songs', True) else None
            if spec:
                kind, cols2 = 'fight', spec                           # NFL and college: to the team's fight song
        if said == 'td' and not simple and self.cfg.get('clips', True) and clip_file(lg, team.get('abbreviation', '')):
            kind, cols2 = 'clip', clip_file(lg, team.get('abbreviation', ''))   # your own video for this team: the lights to its beat (Dec 16)
        label = '%s %s %s' % (lg.upper(), team.get('abbreviation', ''), what)
        if self.movie and now < self.movie and not (prio == 0 and self.mode_vibe()):
            log('skipped (%s):' % ({'party': 'party mode', 'tv': 'TV mode'}.get(self.mode_vibe()) or 'movie night'), label)   # (Dec 31: party and TV mode let your teams through)
            return
        gid = key.split(':')[0]
        aw, hm = self.games.get(gid, ('', ''))
        if self.focused() and not self.is_focus(lg, gid, aw, hm) and not (prio == 0 and self.cfg.get('focus_keep_my_teams', True)):
            log('skipped (remote focus):', label)                    # you're holding another game with the remote
            return
        info = {'lg': lg, 'id': gid, 'away': aw, 'home': hm, 'team': team.get('abbreviation', ''), 'what': what, 'kind': 'dance' if kind in ('fight', 'clip') else kind,
                'call': self.call_for(lg, gid, team, what, said)}
        self.seq += 1
        hd = self.hinted.get(gid)
        sync = float(self.cfg.get('screen_sync_sec', 0.8)) if self.hub_on() and lg in ('nfl', 'ncaaf') and not (hd and now - hd[0] < 60) else 0   # with the TVs' package (a TV's own: they're already going)
        self.enqueue((prio, self.seq, now + float(self.cfg['delay_sec']) + sync, now, kind, team_colors(lg, team), cols2, label, info))
        log('score:' if prio == 0 else 'big game:', label)

    # ---- the spoken calls
    def score_words(self, gid):
        """'Bears lead 14 to 10' / 'Tied at 14', from the latest score."""
        sc, nm = self.seen.get(gid), self.names.get(gid)
        if not sc or not nm:
            return ''
        a, h = int(sc.get('a') or 0), int(sc.get('h') or 0)
        if a == h:
            return 'Tied at %d.' % a
        who = nm[0] if a > h else nm[1]
        return '%s %s %d to %d.' % (who, verb_s(who, 'lead'), max(a, h), min(a, h))

    def call_for(self, lg, gid, team, what, kind):
        flags = self.cfg.get('sound_calls') or {}
        t = team_word(team) or str(team.get('abbreviation', ''))
        w = re.sub(r'\s*\(.*?\)\s*$', '', str(what or '')).strip()
        if kind in ('wemby', 'bearsrec', 'cr7k') or lg == 'cr7':
            if not flags.get('milestones', True):
                return ''
            if lg == 'cr7':
                m = re.search(r'No\. ?([\d,]+)', w)
                return 'Ronaldo scores!' + (' Goal number %s.' % m.group(1) if m else '')
            return w.capitalize().replace('Wembanyama', 'Wembanyama,') + '!'
        if kind == 'win':
            sc, nm = self.seen.get(gid) or {}, self.names.get(gid)
            if not flags.get('finals', True) or not sc:
                return ''
            a, h = int(sc.get('a') or 0), int(sc.get('h') or 0)
            return 'Final. %s %s, %d to %d!' % (t, verb_s(t, 'win'), max(a, h), min(a, h))
        if not flags.get('scores', True) or kind in ('kick',):
            return 'Kickoff.' if kind == 'kick' and flags.get('scores', True) else ''
        if kind == 'turnover':
            return 'Turnover! %s %s it away.' % (t, verb_s(t, 'take'))
        head = {'td': 'Touchdown, %s!', 'gw': 'Game winner! %s!'}.get(kind) or ('%s, %s.' % (w.capitalize() or 'Score', '%s'))
        if kind == 'td' and lg not in ('nfl', 'ncaaf'):
            head = 'Goal, %s!'
        if kind == 'goal':
            head = 'Goal, %s!'
        return (head % t + ' ' + self.score_words(gid)).strip()

    def call_later(self, text, flag):
        """A call that isn't part of a show (red zone, a lead change, a close finish, pregame, a loss): after the same no-spoilers delay."""
        if not text or not self.sound.on(self.movie) or not (self.cfg.get('sound_calls') or {}).get(flag, True):
            return

        async def go():
            await asyncio.sleep(float(self.cfg['delay_sec']))
            if self.sound.on(self.movie):
                await self.sound.call(text)
        tk = asyncio.ensure_future(go())
        self.tasks.add(tk)
        tk.add_done_callback(self.tasks.discard)

    def edge(self, key, now_on):
        """True the moment something becomes true (not every time it's still true)."""
        was = self.edges.get(key, False)
        self.edges[key] = bool(now_on)
        return bool(now_on) and not was

    def focused(self):
        f = self.focus
        if f and time.time() > f['until']:
            self.focus = f = None
            log('remote: hold over, back to everything')
            self.say()
        return f

    def is_focus(self, lg, gid, aw='', hm=''):
        f = self.focused()
        return bool(f) and f['lg'] == lg and (str(f['id']) == str(gid) or (f['away'] and f['away'] == aw and f['home'] == hm))

    def away(self):
        """(Dec 27) Away hours (away_window) unless Jamie's clearly around: the remote used in the last 2 hours (the
        remote opening counts), a game held with the remote, movie night or game mode, one of his teams playing or
        starting within 45 minutes, or a Vizio playing something (YouTube TV...). While away: scores every 5 minutes
        instead of every minute (every 5 s for a live game), the TV check every 5 minutes instead of 30 s, the light check
        every hour instead of 15 minutes, and the TV pages refresh every 5 minutes. Anything sent from the remote ends it at once."""
        why = None
        if not away_window(self.cfg):
            why = 'hours'
        else:
            now = time.time()
            if now - getattr(self, 'home_at', 0) < 2 * 3600:
                why = 'remote'
            elif self.focused() or (self.movie and now < self.movie):
                why = 'busy'
            elif any(g.get('state') == 'in' or (g.get('state') == 'pre' and -900 < g.get('t', 0) - now < 45 * 60) for g in list(self.mygames.values())):
                why = 'game'
            elif any((v or {}).get('use') == 'watching' for v in list(self.tvs.values())):
                why = 'tv'
        on = why is None
        if on != getattr(self, 'away_on', None):
            was, self.away_on = getattr(self, 'away_on', None), on
            if was is not None or on:
                log('away hours: ' + ('taking it easy (weekday 1 AM to 6 PM): scores every 5 min, TV check every 5 min' if on else
                    'back to normal (' + {'hours': 'the hours are over', 'remote': 'the remote was used', 'busy': 'a game is held, or movie night',
                                          'game': 'one of your teams is on soon', 'tv': 'a TV is playing something'}[why] + ')'))
            threading.Thread(target=self.say, daemon=True).start()   # the TV pages slow down / speed up with it
        return on

    async def replay_loop(self):
        """(Dec 27, Jamie) The 2005 replay (MLB locked out): the TV pages replay the White Sox's 2005 season day by day on the
        same weekday (2005 + 8,036 days, Apr 4 to Oct 27, 2027). Here: the White Sox win show on the lights when a replayed
        Sox game ends in a win (at its 2005 start time plus its real length), and a double show for the World Series clincher
        (Wed Oct 27, 2027 = Oct 26, 2005). It stops for good once real 2027 MLB games are played (the screens and this agree:
        a live or final MLB game from Mar 20 on). lights.json "replay": false turns it off."""
        done = set()
        while True:
            await asyncio.sleep(60)
            try:
                if self.cfg.get('replay') is False or self.cfg.get('replay_over'):
                    continue
                now = datetime.datetime.now()
                if not (datetime.datetime(2027, 4, 4) <= now < datetime.datetime(2027, 10, 28)):
                    continue
                d05 = (datetime.datetime(now.year, now.month, now.day, 12) - datetime.timedelta(days=8036)).strftime('%Y%m%d')
                body, ct, _, code = await asyncio.to_thread(SITE_COPY.get, 'data/replay2005/%s.json' % d05)
                if code != 200 or not body:
                    continue
                day = json.loads(body)
                for g in day.get('games', []):
                    if 'CHW' not in (g.get('a'), g.get('h')) or g['id'] in done:
                        continue
                    hh, mm = [int(x) for x in str(g.get('ct') or '18:05').split(':')]
                    end = datetime.datetime(now.year, now.month, now.day, hh % 24, mm) + datetime.timedelta(minutes=int(g.get('mins') or 175))
                    if now < end:
                        continue
                    done.add(g['id'])
                    if (now - end).total_seconds() > 15 * 60:
                        continue                                       # (a restart later in the day doesn't replay old shows)
                    sox = g['as'] > g['hs'] if g['a'] == 'CHW' else g['hs'] > g['as']
                    log('2005 replay: %s %d, %s %d (%s)%s' % (g['a'], g['as'], g['h'], g['hs'], g.get('post') or 'regular season', ' : White Sox win' if sox else ''))
                    if not sox or (self.movie and time.time() < self.movie) or self.held() or self.off:
                        continue
                    team = {'abbreviation': 'CHW', 'color': '27251f', 'alternateColor': 'c4ced4'}
                    big = g.get('post') == 'World Series' and g['id'] == 'HOU200510260'
                    self.add('mlb', 'rp:' + g['id'], team, 'WORLD SERIES CHAMPIONS (2005)' if big else 'WHITE SOX WIN (2005 replay)', 'win', 0)
                    if big:
                        await asyncio.sleep(25)
                        self.add('mlb', 'rp2:' + g['id'], team, 'WORLD SERIES CHAMPIONS (2005)', 'win', 0)
            except Exception as e:
                log('2005 replay: %s' % e)

    async def away_loop(self):
        """Checks away hours every minute, and tells the TV pages every 10 minutes while away."""
        last = 0
        while True:
            on = self.away()
            if on and time.time() - last > 600:
                last = time.time()
                await asyncio.to_thread(self.say)
            await asyncio.sleep(60)

    def say(self):
        """Answer the remote: what the lights are doing."""
        code = str(self.cfg.get('remote_code') or '').lower()
        if not code:
            return
        f = self.focus if self.focus and time.time() < self.focus['until'] else None
        mv = self.movie if self.movie and time.time() < self.movie else 0
        msg = {'cmd': 'here', 'from': 'lights', 'screen': 'lights', 'name': '', 'held': int(f['until'] * 1000) if f else 0, 'glow': self.amb_on,
               'movie': int(mv * 1000), 'game': self.game if mv else None, 'mscreens': getattr(self, 'movie_screens', None) if mv else None, 'away': bool(getattr(self, 'away_on', False)), 'quiet': bool(self.cfg.get('quiet_hours', True)), 'quietNow': quiet_now(self.cfg),
               'home': {'on': self.home_on, 'team': self.HOME_NAME.get(self.home_team()[0], ''), 'why': self.home_team()[1], 'now': bool(self.home_target())},
               'hold': int(self.hold * 1000) if self.hold and time.time() < self.hold else 0, 'off': self.off,
               'closed': bool(getattr(self, 'closed', False)), 'power': getattr(self, 'power_said', None),
               'showing': 'Lights OFF: nothing turns them on until you tap Lights on' if self.off else 'On hold: nothing changes the lights' if self.held() else 'Movie night: lights down to gold, screens on the marquee' if mv else (('Only %s @ %s%s' % (f['away'], f['home'], ' + your teams' if self.cfg.get('focus_keep_my_teams', True) else '')) if f else
                           ((self.sun['label'] + (' · closest finish now' if self.sun.get('close') else '')) if self.sun and self.sun.get('label') else 'Your teams + big games'))}
        msg['jflip'] = sorted(self.jflip)
        msg['reh'] = bool(self.reh)
        msg['tvs'] = self.tv_state()                                   # (Dec 26) what each Chromecast is on
        msg['phone'] = self.phone_topic()                             # (Dec 30) the game-day check's channel, for the remote's Setup
        self.ontv = {k: v for k, v in self.ontv.items() if time.time() - float(v.get('at', 0)) < 8 * 3600}
        msg['ontv'] = {k: v.get('where') for k, v in self.ontv.items()}
        msg['ontvL'] = {k: v.get('label', '') for k, v in self.ontv.items()}
        if self.cfg.get('sound'):                                    # the remote shows its Sound row only once sound is turned on here
            msg['sound'] = {'mode': self.cfg.get('sound_mode', 'all'), 'vol': int(self.cfg.get('sound_volume', 9)), 'tools': self.sound.tools()}

        def go():
            try:
                urllib.request.urlopen(urllib.request.Request(NTFY[0] + 'fancave-remote-' + code, data=json.dumps(msg).encode(),
                                                              headers={'User-Agent': 'fancave-lights'}, method='POST'), timeout=8).read()
            except Exception as e:
                log('remote: answer failed:', type(e).__name__, e)
        threading.Thread(target=go, daemon=True).start()

    # ---------------- one trigger for the screens and the lights (Dec 14)
    # Whoever sees a football score first tells the others through this tablet: the lights here send each score the moment
    # they see it ({cmd:'score', src:'lights'} on the remote's channel, which every TV listens to) and wait screen_sync_sec
    # so the show lands with the TVs' touchdown package; a TV that saw it first sends it here, and the lights put that score
    # on the game at their next look (right away) instead of waiting for ESPN's copy to catch up.
    def hub_on(self):
        return bool(self.cfg.get('hub_scores', True)) and '/hub/' in NTFY[0] and bool(re.match(r'^[a-z0-9]{6,24}$', str(self.cfg.get('remote_code') or '').lower()))

    def score_hint(self, m):
        try:
            a, h = int(m.get('a')), int(m.get('h'))
        except (TypeError, ValueError):
            return
        key = (m['lg'], str(m.get('id') or ''), str(m.get('away') or ''), str(m.get('home') or ''))
        self.hints[key] = {'a': a, 'h': h, 'play': str(m.get('play') or '')[:240], 'ptype': str(m.get('ptype') or ''), 'at': time.time(), 'screen': m.get('screen', '')}
        self.next_at[m['lg']] = 0                                     # look now
        for k in [k for k, v in self.hints.items() if time.time() - v['at'] > 900]:
            self.hints.pop(k, None)

    def mu_td(self, m):
        """A touchdown the matchup screen is showing (its red zone, or its rotation), in a game the lights aren't following:
        a short, softer flash in the scoring team's colors. The game the lights are on keeps its glow; a game the lights
        already show touchdowns for (your teams, big games, the game you're holding) gets its usual show instead."""
        lg, gid, ab = m.get('lg'), str(m.get('id') or ''), str(m.get('team') or '').upper()
        if not self.cfg.get('matchup_flash', True) or lg not in ('nfl', 'ncaaf') or not ab:
            return
        now = time.time()
        done = self.__dict__.setdefault('mu_done', {})
        for k in [k for k, t in done.items() if now - t > 3600]:
            done.pop(k, None)
        key = '%s:%s:%s' % (lg, gid, m.get('score', ''))
        if key in done:
            return
        done[key] = now
        aw, hm = str(m.get('away') or ''), str(m.get('home') or '')
        if gid in self.games and not (self.focused() and not self.is_focus(lg, gid, aw, hm)):
            return                                                    # the lights show this game's touchdowns already
        if (self.movie and now < self.movie) or self.held():
            return
        team = {'abbreviation': ab, 'color': m.get('color') or '', 'alternateColor': m.get('alt') or ''}
        label = '%s %s touchdown (matchup screen)' % (lg.upper(), ab)
        self.seq += 1
        self.enqueue((1, self.seq, now, now, 'mutd', team_colors(lg, team), None, label, None))
        log('matchup flash:', label)

    def kick_soon(self, m):
        """Game mode only: a game about to start (the matchup screen's alert). One soft pulse in the team's color, once per kickoff."""
        now = time.time()
        if not (self.game and self.movie and now < self.movie) or self.held() or self.off:
            return
        done = self.__dict__.setdefault('soon_done', {})
        for k in [k for k, t in done.items() if now - t > 3 * 3600]:
            done.pop(k, None)
        key = str(m.get('key') or '')
        if not key or key in done:
            return
        done[key] = now
        lg, ab = str(m.get('lg') or ''), str(m.get('team') or '').upper()
        team = {'abbreviation': ab, 'color': m.get('color') or '', 'alternateColor': m.get('alt') or ''}
        label = 'game starting soon: %s' % str(m.get('label') or ab)[:60]
        self.seq += 1
        self.enqueue((1, self.seq, now, now, 'soon', team_colors(lg, team), None, label, None))
        log('game mode alert:', label)

    def to_hint(self, m):
        """A TV saw a turnover in its play-by-play (Dec 17: the scoreboard's last play can lag a minute or more behind)."""
        key = (m['lg'], str(m.get('id') or ''), str(m.get('away') or ''), str(m.get('home') or ''))
        tm = str(m.get('team') or '')
        if not tm or any(k[:4] == key and time.time() - v['at'] < 180 for k, v in self.to_hints.items()):
            return                                                    # (every TV sends it: the first one counts)
        self.to_hints[key + (tm,)] = {'team': tm, 'play': str(m.get('play') or '')[:240], 'at': time.time(), 'screen': m.get('screen', '')}
        self.next_at[m['lg']] = 0                                     # look now

    def take_to_hint(self, lg, gid, side):
        now = time.time()
        for key, v in list(self.to_hints.items()):
            if now - v['at'] > 300:
                self.to_hints.pop(key, None)
                continue
            if key[0] != lg or v.get('used'):
                continue
            if (key[1] and key[1] == gid) or (key[2] == str(side['away']['team'].get('abbreviation') or '') and key[3] == str(side['home']['team'].get('abbreviation') or '')):
                v['used'] = True
                if now - self.to_done.get(gid, 0) < 180:
                    return None                                       # the scoreboard got there first: already shown
                return v
        return None

    def apply_hints(self, lg, data):
        now = time.time()
        for key, hn in list(self.hints.items()):
            if key[0] != lg or now - hn['at'] > 900:
                continue
            for ev in data.get('events', []):
                try:
                    comp = ev['competitions'][0]
                    side = {c['homeAway']: c for c in comp['competitors']}
                    gid = str(ev.get('id'))
                    if not ((key[1] and key[1] == gid) or (key[2] and key[2] == str(side['away']['team'].get('abbreviation') or '') and key[3] == str(side['home']['team'].get('abbreviation') or ''))):
                        continue
                    sa, sh = int(side['away'].get('score') or 0), int(side['home'].get('score') or 0)
                    if hn['a'] + hn['h'] > sa + sh and hn['a'] >= sa and hn['h'] >= sh:
                        side['away']['score'], side['home']['score'] = str(hn['a']), str(hn['h'])
                        if hn['play']:
                            comp.setdefault('situation', {})['lastPlay'] = {'text': hn['play'], 'type': {'text': hn['ptype']}, 'id': 'hint%d' % int(hn['at'])}
                            self.hint_play[gid] = hn['play']
                        if self.hinted.get(gid, (0, 0))[1] != hn['a'] + hn['h']:
                            log('score from the %s first: %s %d, %s %d' % (hn['screen'] or 'TV', key[2], hn['a'], key[3], hn['h']))
                        self.hinted[gid] = (now, hn['a'] + hn['h'])
                    else:
                        self.hints.pop(key, None)                     # ESPN has it now
                except (KeyError, IndexError, TypeError, ValueError):
                    continue

    def post_score(self, lg, gid, a, h, sa, sh, lp):
        if not self.hub_on() or self.posted.get(gid) == (sa, sh):
            return
        self.posted[gid] = (sa, sh)
        hd = self.hinted.get(gid)
        if hd and hd[1] == sa + sh:
            return                                                    # a TV sent this one: they have it
        code = str(self.cfg.get('remote_code') or '').lower()
        msg = {'cmd': 'score', 'src': 'lights', 'lg': lg, 'id': gid, 'away': str(a['team'].get('abbreviation') or ''), 'home': str(h['team'].get('abbreviation') or ''),
               'a': sa, 'h': sh, 'play': str(lp.get('text') or '')[:240], 'ptype': str((lp.get('type') or {}).get('text') or ''), 't': int(time.time() * 1000)}
        try:
            LINE.post('fancave-remote-' + code, json.dumps(msg))       # (the hub is in this program: straight onto the line)
        except Exception as e:
            log('score not sent:', type(e).__name__, e)

    def remote_msg(self, m):
        cmd = m.get('cmd')
        if not m.get('from') and cmd not in ('score', 'turnover', 'mutd', 'clinch', 'here', 'soon', 'celebrate'):   # (the TV pages always say who they are)
            self.home_at = time.time()                                # (Dec 27) the phone remote: Jamie's around, away hours end
            if getattr(self, 'away_on', False):
                self.away()
        if cmd == 'score':                                            # one trigger: a TV saw a score first (the tablet's own go out as 'lights')
            if m.get('src') == 'tv' and m.get('lg') in ('nfl', 'ncaaf'):
                self.score_hint(m)
            return
        if cmd == 'turnover':                                         # one trigger for turnovers too (Dec 17): a TV saw it first
            if m.get('src') == 'tv' and m.get('lg') in ('nfl', 'ncaaf') and self.cfg.get('hub_scores', True):
                self.to_hint(m)
            return
        if cmd == 'soon':                                             # game mode: the matchup screen's "kickoff in 5" alert (Dec 24)
            if m.get('src') == 'tv':
                self.kick_soon(m)
            return
        if cmd == 'mutd':                                             # the matchup screen showed a touchdown (Dec 20)
            if m.get('src') == 'tv':
                self.mu_td(m)
            return
        if cmd == 'ping':
            return self.say()
        if cmd == 'game' and m.get('lg'):
            hold = min(float(m.get('hold') or 0) or 4 * 3600, 4 * 3600)
            self.focus = {'lg': m['lg'], 'id': str(m.get('id') or ''), 'away': m.get('away') or '', 'home': m.get('home') or '', 'until': time.time() + hold,
                          'end': m.get('end') or ''}
            save_key('focus', self.focus)
            self.next_at[m['lg']] = 0                                 # look at that league right away
            log('remote: focused on', m['lg'].upper(), m.get('away'), '@', m.get('home'), 'for %d min' % round(hold / 60))
            self.say()
        elif cmd == 'rehearse':                                       # (Dec 26) the remote's Dress rehearsal (on / stop)
            if m.get('on'):
                self.reh = {'t0': time.time(), 'step': -1}
                log('dress rehearsal: starting (a made-up Packers at Bears Wild Card game, about 5 minutes)')
            elif self.reh:
                self.reh['t0'] = time.time() - REH_SCRIPT[-1][0]          # (ends on the next tick)
        elif cmd == 'clinch' and m.get('team'):                      # (Dec 26) a screen saw a clinch from a game that just ended (or the dress rehearsal)
            lg, ab = str(m.get('lg') or 'nfl'), str(m.get('team')).upper()
            done = self.__dict__.setdefault('clinch_done', {})
            key = '%s:%s:%s' % (lg, ab, m.get('lvl', ''))
            if key in done and time.time() - done[key] < 6 * 3600:
                return
            done[key] = time.time()
            what = str(m.get('what') or 'clinched').upper()
            team = {'abbreviation': ab, 'color': m.get('color') or '', 'alternateColor': m.get('alt') or ''}
            log('clinched: %s %s %s' % (lg.upper(), ab, what))
            if (self.movie and time.time() < self.movie) or self.held() or self.off:
                return
            if self.mine(lg, ab) or lg + ':' + ab in COLORS:
                self.add(lg, 'clinch:' + key, team, 'CLINCHED ' + what, 'win', 0)
            else:
                self.seq += 1
                now = time.time()
                self.enqueue((1, self.seq, now, now, 'mutd', team_colors(lg, team), None, '%s %s clinched (screens)' % (lg.upper(), ab), None))
        elif cmd == 'celebrate' and m.get('team'):                   # a screen's big moment for your team (Selection Day: in the Playoff)
            lg, ab = str(m.get('lg') or ''), str(m.get('team')).upper()
            if self.mine(lg, ab) or lg + ':' + ab in COLORS:
                self.add(lg, 'cele:%s:%s' % (ab, m.get('what', '')), {'abbreviation': ab}, str(m.get('what') or 'big moment').upper(), 'win', 0)
        elif cmd == 'sound' and self.cfg.get('sound'):               # the remote's Sound row (only after "sound on" on the tablet)
            if m.get('mode') in ('all', 'calls', 'off'):
                self.cfg['sound_mode'] = m['mode']
                save_key('sound_mode', m['mode'])
            if m.get('vol') in (1, -1, '1', '-1'):
                self.cfg['sound_volume'] = max(0, min(15, int(self.cfg.get('sound_volume', 9)) + int(m['vol'])))
                save_key('sound_volume', self.cfg['sound_volume'])
            if m.get('act') == 'test':
                asyncio.run_coroutine_threadsafe(self.sound_test('bears'), self.loop)
            log('sound (remote):', self.cfg.get('sound_mode'), 'volume', self.cfg.get('sound_volume'))
            self.say()
        elif cmd == 'glow':                                          # game glow on / off from the remote (kept in lights.json)
            self.amb_on = bool(m.get('on'))
            self.cfg['game_glow'] = self.amb_on
            try:
                save_key('game_glow', self.amb_on)
            except Exception as e:
                log('glow: could not save the setting:', type(e).__name__, e)
            log('game glow:', 'on' if self.amb_on else 'off', '(remote)')
            self.say()
        elif cmd == 'lights':                                        # the remote's light controls
            act = m.get('act')
            if act == 'test':
                self.seq += 1
                cols = COLORS.get('nfl:CHI')
                self.enqueue((0, self.seq, time.time(), time.time(), 'dance', cols, None, 'TEST (remote)', None))
                log('remote: test flash')
            elif act == 'mscreens':                                       # (Dec 29) which TVs show movie night / game mode, changed while it's on
                self.movie_screens = movie_screens(m.get('screens'))
                log('movie night / game mode on:', ', '.join(self.movie_screens) if self.movie_screens else 'every TV')
            elif act == 'movie':
                hrs = min(float(m.get('hours') or 4), 12)
                self.movie = time.time() + hrs * 3600 if m.get('on') else 0
                self.movie_screens = movie_screens(m.get('screens')) if self.movie else None   # (Dec 29, Jamie) just some TVs
                g = None
                if self.movie and m.get('kind') == 'game':                # game mode: the same quiet, its own lights and marquee
                    vibe = str(m.get('vibe') or 'neon')
                    if vibe not in GAME_VIBES and vibe != 'sports' and vibe not in MODE_VIBES:
                        vibe = 'neon'
                    t = m.get('team') if isinstance(m.get('team'), dict) else {}
                    cols = [c.lstrip('#').lower() for c in (t.get('c') or []) if re.match(r'^#?[0-9a-fA-F]{6}$', str(c))][:2]
                    if vibe == 'sports' and not cols:
                        vibe = 'neon'
                    g = {'vibe': vibe, 'name': str(t.get('name') or '')[:40] if vibe == 'sports' else '',
                         'short': str(t.get('short') or '')[:24] if vibe == 'sports' else '', 'cols': (cols * 2)[:2] if vibe == 'sports' else []}
                    if vibe == 'party':                               # (Dec 31) Drift or Beat, picked on the remote
                        g['style'] = 'beat' if m.get('style') == 'beat' else 'drift'
                if g != self.game:
                    self.game = g
                    self.game_rev += 1
                log('movie night:' if not self.game else 'game mode:', ('on for %g hours' % hrs) + (' (%s%s)' % (self.game['vibe'], ', ' + self.game['name'] if self.game and self.game['name'] else '') if self.game else '') if self.movie else 'off', '(remote)')
            elif act == 'home':
                self.home_on = bool(m.get('on'))
                self.cfg['home_colors'] = self.home_on
                try:
                    save_key('home_colors', self.home_on)
                except Exception:
                    pass
                self.home_bar = self.home_tv = '' if self.home_on else self.home_tv
                log('home colors:', 'on' if self.home_on else 'off', '(remote)')
            elif act == 'hold':
                hrs = min(float(m.get('hours') or 12), 12)
                self.hold = time.time() + hrs * 3600 if m.get('on') else 0
                save_key('hold_until', self.hold)
                if not self.hold:
                    self.home_bar = self.home_tv = ''
                log('lights:', 'on hold (nothing changes them) for up to %g hours' % hrs if self.hold else 'off hold', '(remote)')
            elif act == 'off':
                asyncio.run_coroutine_threadsafe(self.lights_off(bool(m.get('on'))), self.loop)
                return
            elif act == 'quiet':
                self.cfg['quiet_hours'] = bool(m.get('on'))
                try:
                    save_key('quiet_hours', self.cfg['quiet_hours'])
                except Exception:
                    pass
                log('quiet hours:', 'on' if self.cfg['quiet_hours'] else 'off', '(remote)')
            self.say()
        elif cmd == 'tvset' and m.get('screen') in ('main', 'stats', 'bar') and m.get('use') in ('auto', 'ticker', 'watching'):   # (Dec 26) the remote's override
            if m['use'] == 'auto':
                self.tv_set.pop(m['screen'], None)
            else:
                self.tv_set[m['screen']] = m['use']
            save_key('tv_set', self.tv_set)
            log('TVs: %s set to %s (remote)' % (SCREEN_NAME[m['screen']], m['use']))
            self.say()
        elif cmd == 'jersey' and m.get('id'):                         # (Dec 26) the remote: this game's jerseys are the other way round tonight
            gid = str(m['id'])
            if m.get('flip'):
                self.jflip[gid] = time.time()
            else:
                self.jflip.pop(gid, None)
            self.jflip = {k: v for k, v in self.jflip.items() if time.time() - float(v) < 12 * 3600}
            save_key('jflip', self.jflip)
            log('jerseys: %s %s (remote)' % (m.get('label') or gid, 'flipped: home team in white, visitors in color' if m.get('flip') else 'the usual way: home team in color'))
            self.say()
        elif cmd == 'ontv' and m.get('id'):                           # (Dec 26) the remote: this game is on the big TV / a Vizio (or on none)
            gid, where = str(m['id']), str(m.get('where') or '')
            if where in ('big', 'left', 'right'):
                for k in [k for k, v in self.ontv.items() if v.get('where') == where and where != 'big']:
                    self.ontv.pop(k, None)                              # (a Vizio shows one game at a time)
                self.ontv[gid] = {'where': where, 'label': str(m.get('label') or '')[:40], 'at': time.time()}
            else:
                self.ontv.pop(gid, None)
            save_key('ontv', self.ontv)
            log('TVs: %s %s (remote)' % (m.get('label') or gid, {'big': 'on the big TV', 'left': 'on the left Vizio', 'right': 'on the right Vizio'}.get(where, 'not on a TV')))
            self.say()
        elif cmd == 'power' and m.get('act') in ('open', 'close'):   # the remote's Open the bar / Close the bar (Dec 21)
            threading.Thread(target=self.power, args=(m.get('act'),), daemon=True).start()
            return
        elif cmd == 'phonetest':                                     # (Dec 30) the remote's Test the game-day check: the real check, sent either way
            threading.Thread(target=self.gameday_check, args=({'lg': 'nfl', 'ab': 'CHI', 't': time.time() + 3600}, 60, True), daemon=True).start()
        elif cmd == 'guests':                                        # (Dec 30, Jamie) one tap when people arrive: the bar opened if it's closed (TVs on,
            if self.closed or self.off:                               # lights on), today's team colors painted again, and a slow welcome in them;
                self.power('open', 'guests')                          # the screens do their part from the same message
            self.home_bar = self.home_tv = ''
            key = (self.home_target() or [self.home_team()[0]])[0]
            cols = COLORS.get(key) or ['ffffff', 'ffffff']
            if not (self.movie and time.time() < self.movie) and not self.held():
                self.seq += 1
                self.enqueue((1, self.seq, time.time() + 4, time.time(), 'welcome', cols, None, 'GUESTS: welcome in %s colors' % self.HOME_NAME.get(key, key), None))
        elif cmd == 'nyetest':                                       # (Dec 29) the remote's Test midnight: the TVs and the lights together, 3 s after the tap
            t0 = float(m.get('time') or 0) / 1000.0
            t0 = t0 if abs(time.time() - t0) < 8 else time.time()
            self.nye_go(t0 + 3, 'TEST New Year countdown (remote)')
        elif cmd == 'tdtest':                                        # the remote's Test video: the TVs play it, the lights to its beat
            lg, ab = str(m.get('lg') or 'nfl'), str(m.get('team') or 'CHI').upper()
            nm = clip_file(lg, ab)
            cols = COLORS.get(lg + ':' + ab) or COLORS.get('nfl:CHI')
            self.seq += 1
            tk = 'td' if self.cfg.get('td_simple', True) else ('clip' if nm else 'dance')   # (the lights as a real touchdown does them)
            self.enqueue((0, self.seq, time.time(), time.time(), tk, cols, nm, 'TEST %s touchdown (remote)' % ab, None))
            log('remote: test touchdown,', ('video %s' % nm) if nm else 'no video on the tablet for it (the usual dance)')
        elif cmd == 'normal':
            if self.focus:
                log('remote: back to everything')
            self.focus = None
            save_key('focus', None)
            self.say()

    def remote_listen(self):
        """Runs in a thread: the phone remote's channel on ntfy.sh, a line per message."""
        code = str(self.cfg.get('remote_code') or '').lower()
        wait = 15
        while True:
            t0 = time.time()
            try:
                r = urllib.request.urlopen(urllib.request.Request(NTFY[0] + 'fancave-remote-%s/json' % code, headers={'User-Agent': 'fancave-lights'}), timeout=120)
                log('remote: listening')
                self.say()
                for line in r:
                    try:
                        d = json.loads(line.decode('utf-8'))
                    except ValueError:
                        continue
                    if d.get('event') != 'message':
                        continue
                    t = int(d.get('time') or 0)
                    if t and t < self.max_t - 300:
                        continue
                    self.max_t = max(self.max_t, t)
                    try:
                        self.remote_msg(json.loads(d.get('message') or '{}'))
                    except Exception as e:
                        log('remote: bad note', type(e).__name__, e)
            except Exception as e:
                busy = '429' in str(e)
                wait = 15 if time.time() - t0 > 120 else min(wait * 2, 900)   # a line that keeps failing: wait longer each time (up to 15 min),
                log('remote: %s, again in %d s' % ('ntfy.sh is limiting this Wi-Fi (too many requests)' if busy else 'line dropped (%s)' % type(e).__name__, wait))
                time.sleep(wait)                                  # so the house never keeps ntfy.sh's limit used up
                continue
            time.sleep(15)

    def tv_use(self, key):
        """What a screen is on, the remote's override first: 'ticker', 'watching', 'idle', 'asleep' or '?'."""
        o = self.tv_set.get(key)
        if o in ('ticker', 'watching'):
            return o
        return (self.tvs.get(key) or {}).get('use', '?')

    def tv_state(self):
        out = {}
        for key in ('main', 'stats', 'bar'):
            if not (self.cfg.get('screens') or {}).get(key):
                continue
            t = self.tvs.get(key) or {}
            out[key] = {'use': self.tv_use(key), 'seen': t.get('use', '?'), 'app': t.get('app', ''), 'set': self.tv_set.get(key) or 'auto', 'at': int(t.get('at', 0) * 1000)}
        return out

    def ids(self):
        """(Dec 28) What each device is, apart from its address (lights.json "device_ids"): the Kasa lights and the bar switch by
        hardware address {"kasa": {MAC: ip}}, the Chromecasts by serial number {"screens": {name: serial}}."""
        d = self.cfg.get('device_ids')
        if not isinstance(d, dict):
            d = self.cfg['device_ids'] = {}
        d.setdefault('kasa', {})
        d.setdefault('screens', {})
        return d

    def ids_learn(self):
        """The lights' and the bar switch's hardware addresses, learned while they answer, kept."""
        ids, ch = self.ids(), False
        pairs = list(self.bulbs.macs.items())
        sw = (self.cfg.get('bar_switch') or {}).get('ip')
        if sw and getattr(self, 'switch_mac', ''):
            pairs.append((sw, self.switch_mac))
        for ip, mac in pairs:
            if ids['kasa'].get(mac) != ip:
                for m in [m for m, v in ids['kasa'].items() if v == ip and m != mac]:
                    ids['kasa'].pop(m)                                  # (another device has that address now)
                ids['kasa'][mac] = ip
                ch = True
        if ch:
            save_key('device_ids', ids)

    def learn_serial(self, key, host):
        """A Chromecast that answered: its serial number, once per address."""
        seen = self.__dict__.setdefault('serial_seen', {})
        if seen.get(key) == host:
            return
        dev = host if ':' in host else host + ':5555'
        sn = _adb(['-s', dev, 'shell', 'getprop', 'ro.serialno'], 8).strip()
        if re.match(r'^[A-Za-z0-9_-]{6,40}$', sn):
            seen[key] = host
            ids = self.ids()
            if ids['screens'].get(key) != sn:
                ids['screens'][key] = sn
                save_key('device_ids', ids)

    def find_screen(self, key, host):
        """(Dec 28) A Chromecast not reachable at its address: look for it by serial number among the addresses with port 5555
        open (at most every 10 minutes). Saves and returns its new address, or None."""
        sn = self.ids()['screens'].get(key)
        tried = self.__dict__.setdefault('find_at', {})
        told = self.__dict__.setdefault('find_told', {})
        if not sn or time.time() - tried.get(key, 0) < 600:
            return None
        tried[key] = time.time()
        sc = dict(self.cfg.get('screens') or {})
        skip = [str(v).split(':')[0] for k, v in sc.items() if k != key and v]
        ip = find_chromecast(sn, skip)
        if not ip or ip == host.split(':')[0]:
            if not told.get(key):
                told[key] = True
                log('TVs: %s: not reachable at %s, and not found anywhere else (off? if it restarted, Wireless debugging is off: '
                    'turn it on and run python fancave_lights.py screens fix %s <the port it shows>)' % (SCREEN_NAME[key], host, key))
            return None
        told[key] = False
        sc[key] = ip
        self.cfg['screens'] = sc
        save_key('screens', sc)
        log('TVs: %s moved from %s to %s: using the new address (an address reservation in the Orbi keeps it put)' % (SCREEN_NAME[key], host, ip))
        return ip

    async def finder(self):
        """(Dec 28, Jamie) A light or the bar switch that stops answering may only have moved: the Orbi gave it a new address.
        Every 5 minutes (away hours: 30) one that has been quiet for 5 minutes is looked for by its hardware address (at most
        every 10 minutes) and used at its new address: its spot (TV or bar) and its place left to right go with it. The
        Chromecasts and the Samsung are looked for when they don't answer (find_screen, samsung_moved)."""
        await asyncio.sleep(60)
        last = 0
        while True:
            self.ids_learn()
            now, ids = time.time(), self.ids()
            mac_of = {ip: m for m, ip in ids['kasa'].items()}
            lost = []
            for ip in self.cfg.get('bulbs') or []:
                e, ok = self.bulbs.err.get(ip), self.bulbs.ok_at.get(ip, self.started)
                if e and e[0] >= ok and now - ok > 300 and mac_of.get(ip):
                    lost.append(('light', ip, mac_of[ip]))
            sw = (self.cfg.get('bar_switch') or {}).get('ip')
            if sw and getattr(self, 'switch_bad', 0) >= 3 and mac_of.get(sw):
                lost.append(('bar switch', sw, mac_of[sw]))
            if lost and now - last > 600 and not self.bulbs.busy:
                last = now
                await self.relocate(lost)
            await asyncio.sleep(1800 if getattr(self, 'away_on', False) else 300)

    async def relocate(self, lost):
        log('finder: %s not answering: looking for %s by hardware address' % (', '.join(ip for _, ip, _ in lost), 'it' if len(lost) == 1 else 'them'))
        found = await scan_kasa(home_net(), self.bulbs._creds(), [m for _, _, m in lost])
        ids = self.ids()
        for kind, old, mac in lost:
            hit = found.get(mac)
            if not hit:
                log('finder: the %s at %s (%s) isn\'t on the network: unplugged, or switched off at the wall?' % (kind, old, mac))
                continue
            new, name = hit[0], hit[1] or kind
            if new == old:
                continue                                              # (it's there: it just missed a few)
            if kind == 'light':
                if new in (self.cfg.get('bulbs') or []):
                    log('finder: "%s" is at %s now, but that\'s another light\'s address in the list: left as it is' % (name, new))
                    continue
                d = self.bulbs.devs.pop(old, None)
                if d is not None:
                    try:
                        await d.disconnect()
                    except Exception:
                        pass
                for m in (self.bulbs.err, self.bulbs.ok_at, self.bulbs.fails, self.bulbs.cool, self.bulbs.macs):
                    m.pop(old, None)
                self.bulbs.failed.discard(old)
                move_ip(self.cfg, old, new)
            else:
                sw = dict(self.cfg.get('bar_switch') or {})
                sw['ip'] = new
                self.cfg['bar_switch'] = sw
                save_key('bar_switch', sw)
            ids['kasa'][mac] = new
            save_key('device_ids', ids)
            log('finder: "%s" moved from %s to %s: using the new address (an address reservation in the Orbi keeps it put)' % (name, old, new))

    def tv_watch(self):
        """Runs in a thread: every 30 s, which app each Chromecast has in front. A change goes to the log and the remote.
        A TV that's back on its ticker page lets go of the game marked on it."""
        quiet = {}
        while True:
            changed = False
            for key in ('main', 'stats', 'bar'):
                host = (self.cfg.get('screens') or {}).get(key)
                if not host:
                    continue
                try:
                    use, app = tv_front(host)
                    if use != '?':
                        self.learn_serial(key, host)
                    elif app == 'not reachable':
                        nh = self.find_screen(key, host)                # (Dec 28) moved to a new address?
                        if nh:
                            host = nh
                            use, app = tv_front(host)
                    tried = self.__dict__.setdefault('reopen_at', {})
                    if use == '?' and app == 'not reachable' and self.cfg.get('auto_reopen') and time.time() - tried.get(key, 0) > 600:   # (off: see adb_reopen, Dec 27)
                        tried[key] = time.time()                       # (Dec 26) at most every 10 minutes: find its port and reopen 5555
                        ok, why = adb_reopen(host)
                        log('TVs: %s: port 5555 closed; %s' % (SCREEN_NAME[key], why))
                        if ok:
                            use, app = tv_front(host)
                except Exception as e:
                    use, app = '?', type(e).__name__
                old = self.tvs.get(key) or {}
                if use == '?' and old.get('use') not in (None, '?') and time.time() - old.get('at', 0) < 120:
                    continue                                            # (one missed answer on a shaky Wi-Fi: keep what it was for 2 minutes)
                self.tvs[key] = {'use': use, 'app': app, 'at': time.time()}
                try:
                    self.tv_lost(key, host, use)
                except Exception as e:
                    log('TVs: lost-connection note: %s' % type(e).__name__)
                if (old.get('use'), old.get('app')) != (use, app):
                    changed = True
                    if use != '?' or not quiet.get(key):
                        log('TVs: %s: %s' % (SCREEN_NAME[key], {'ticker': 'its ticker page', 'watching': 'watching ' + app, 'idle': app, 'asleep': 'asleep'}.get(use, 'no answer (%s)' % app)))
                    quiet[key] = use == '?'
                where = {'main': 'left', 'stats': 'right'}.get(key)
                if where and self.tv_use(key) == 'ticker':
                    drop = [gid for gid, v in self.ontv.items() if v.get('where') == where]
                    for gid in drop:
                        self.ontv.pop(gid, None)
                    if drop:
                        changed = True
                        save_key('ontv', self.ontv)
            if changed:
                self.say()
            time.sleep(300 if getattr(self, 'away_on', False) else 30)   # (Dec 27) away hours: every 5 minutes

    def tv_lost(self, key, host, use):
        """(Jan 1 2027, Jamie: the left Vizio's Chromecast restarted and dropped off; he found out at game time) A Chromecast
        that's on but won't take commands for 10 minutes: one note to the phone, whatever's on today. Once per time it
        happens (it resets when the tablet reaches it again); 8 AM to 11 PM and not in away hours (then it waits).
        lights.json "tv_lost_note": false turns it off."""
        L = self.__dict__.setdefault('lost_at', {})
        if use != '?':
            if L.pop(key, None):
                log('TVs: %s answers again' % SCREEN_NAME[key])
            return
        if not self.cfg.get('tv_lost_note', True) or not (knock_port(host, 8008) or knock_port(host, 8009)):
            return                                                      # (off, or really unplugged: nothing to fix from the couch)
        now = time.time()
        rec = L.setdefault(key, {'at': now, 'sent': False})
        hr = datetime.datetime.now().hour
        if rec['sent'] or now - rec['at'] < 600 or getattr(self, 'away_on', False) or not (8 <= hr < 23):
            return
        rec['sent'] = True
        nm = SCREEN_NAME[key].split(' (')[0]
        body = ('%s is on but the tablet lost its connection (it probably restarted), so Open / Close the bar can\'t reach it (and after a restart its ticker page may not be open).\n'
                'Fix: on that TV, Settings > System > Developer options > Wireless debugging: Enabled. Then in Termux:\n'
                'cd ~/fancave-lights && python fancave_lights.py screens fix %s <the port after the colon under IP address & Port>\n'
                'Then set Wireless debugging back to Disabled.') % (nm, key)
        ok, why = phone_post(self.phone_topic(), '%s lost its connection' % nm, body, 'warning', 'high')
        log('TVs: %s lost its connection 10 min ago; phone %s' % (SCREEN_NAME[key], why))

    def line(self, msg):
        code = str(self.cfg.get('remote_code') or '').lower()
        if code and '/hub/' in NTFY[0]:
            LINE.post('fancave-remote-' + code, json.dumps(msg))

    async def reh_loop(self):
        """(Dec 26) Plays the dress rehearsal's script while one is on: the made-up game for the scores and the TVs, step by step."""
        said = 0
        while True:
            r = self.reh
            if r:
                t = time.time() - r['t0']
                i = max(k for k, row in enumerate(REH_SCRIPT) if row[0] <= t)
                row = REH_SCRIPT[i]
                if row[1] == 'end':
                    REH[0], self.reh = None, None
                    self.line({'cmd': 'rehearsal', 'on': False})
                    log('dress rehearsal: over')
                    self.next_at['nfl'] = 0
                    self.say()
                else:
                    REH[0] = reh_event(r['t0'], row)
                    if i != r['step']:
                        r['step'] = i
                        self.next_at['nfl'] = 0                        # (the scores look at it right away)
                        log('dress rehearsal: %ds %s' % (row[0], row[9] or row[1]))
                        if row[10] == 'clinch':
                            m = {'cmd': 'clinch', 'lg': 'nfl', 'team': 'CHI', 'lvl': 'rehearsal', 'name': 'BEARS', 'what': 'ON TO THE DIVISIONAL ROUND',
                                 'color': '0b162a', 'alt': 'c83803', 'key': 'nfl:CHI:rehearsal:%d' % int(r['t0']), 'test': True}
                            self.line(m)
                            self.clinch_done = {k: v for k, v in self.__dict__.get('clinch_done', {}).items() if 'rehearsal' not in k}
                            self.remote_msg(dict(m, src='hub'))
                    if time.time() - said > 15 or i != r.get('said'):
                        said, r['said'] = time.time(), i
                        self.line({'cmd': 'rehearsal', 'on': True, 'at': int(r['t0'] * 1000)})   # (a screen that loads mid-way joins in)
                    if self.next_at.get('nfl', 0) > time.time() + 4:
                        self.next_at['nfl'] = time.time() + 4         # (the NFL scores every 4 s while it plays)
            await asyncio.sleep(1)

    async def tvs_loop(self):
        if not any((self.cfg.get('screens') or {}).get(k) for k in ('main', 'stats', 'bar')):
            return
        await asyncio.to_thread(self.tv_watch)

    async def remote(self):
        if not re.match(r'^[a-z0-9]{6,24}$', str(self.cfg.get('remote_code') or '').lower()):
            log('remote: no remote_code in lights.json, so a game you hold with the phone remote won\'t flash (the remote shows the code)')
            return
        await asyncio.to_thread(self.remote_listen)

    async def poll(self):
        first = {lg: True for lg in LEAGUES}
        while True:
            now = time.time()
            for lg, path in LEAGUES.items():
                mine = bool(self.cfg['teams'].get(lg))
                fx = self.focused()
                picked = bool(fx) and fx['lg'] == lg                  # the remote's game is in this league: always look
                if lg == 'ncaab' and not picked and not mine and not (self.cfg['big_games'] and datetime.date.today().month in (3, 4)):
                    continue                                          # college basketball: your teams, March Madness, a pick
                if lg == 'ncaab' and not picked and football_season() and self.cfg.get('cbb_wait_for_football', True):
                    continue                                          # ... and in football season only a game you hold (Dec 19)
                if lg in PICK_ONLY and not picked and not mine:
                    continue
                if not mine and not picked and not self.cfg['big_games'] and not (lg == 'nfl' and self.cfg['primetime_nfl']):
                    continue
                if now < self.next_at.get(lg, 0):
                    continue
                q = {'ncaaf': '?groups=80&limit=300', 'ncaab': '?groups=50&limit=400'}.get(lg, '?limit=200')
                try:
                    data = await asyncio.to_thread(get_json, ESPN + path + '/scoreboard' + q + '&_=%d' % int(now // 5))   # (a fresh copy, not a cached one)
                    if lg == 'nfl' and REH[0]:
                        data.setdefault('events', []).append(REH[0])           # (Dec 26) the dress rehearsal's made-up game
                    if lg == 'mlb' and not self.cfg.get('replay_over'):    # (Dec 27) real 2027 games played: the 2005 replay is over for good
                        for ev in data.get('events', []):
                            st = ((ev.get('status') or {}).get('type') or {})
                            if str(ev.get('date', '')) >= '2027-03-20' and st.get('state') in ('in', 'post') and not re.search(r'postpon|cancel', str(st.get('description', '')), re.I):
                                self.cfg['replay_over'] = True
                                save_cfg(self.cfg)
                                log('2005 replay: real MLB games are back; the replay is over')
                                break
                    if lg == 'ncaaf' and self.cfg['big_games']:
                        fx = self.focused()
                        data.setdefault('events', []).extend(await asyncio.to_thread(fcs_big, fx['id'] if fx and fx['lg'] == 'ncaaf' else ''))   # the SWAC title game, the Celebration Bowl, the FCS title game
                    if self.hints:
                        self.apply_hints(lg, data)                    # a score a TV saw first
                    live = self.check(lg, data, first[lg])
                    self.espn_ok[lg], self.espn_bad[lg] = time.time(), 0
                    first[lg] = False
                    self.next_at[lg] = now + (float(self.cfg.get('live_poll_sec', 5)) if live else 60)   # a game it's watching is on: every 5 seconds (was 8, Dec 17)
                    if getattr(self, 'away_on', False) and not picked:
                        self.next_at[lg] = now + 300                  # (Dec 27) away hours: every 5 minutes
                except Exception as e:
                    log('ESPN', lg, 'failed:', type(e).__name__, e)
                    self.espn_bad[lg] = self.espn_bad.get(lg, 0) + 1
                    self.next_at[lg] = now + 30
            self.beat['poll'] = time.time()                            # (Dec 26) the health check's sign the score loop is alive
            await asyncio.sleep(2)

    async def sound_loop(self):
        """Sound housekeeping: make your teams' touchdown drums ahead of time (so the first one isn't late), and the keep-awake sound."""
        made = False
        while True:
            if self.sound.on(self.movie):
                if not made:
                    made = True
                    for key in COLORS:
                        lg, ab = key.split(':')
                        if lg in ('nfl', 'ncaaf') and self.mine(lg, ab):
                            loc = {'usc': 'USC', 'wis': 'Wisconsin'}.get(ab.lower(), '')
                            spec = fight_of(lg, {'abbreviation': ab, 'location': loc})
                            try:
                                await asyncio.to_thread(self.sound.wav_for, fight_show(spec, COLORS[key][0], COLORS[key][1] or 'ffffff'), True)
                            except Exception as e:
                                log('sound: could not make the drums:', type(e).__name__, e)
                ka = float(self.cfg.get('sound_keepalive_min') or 0)
                if ka > 0 and time.time() - self.edges.get('ka', 0) >= ka * 60 and not self.bulbs.busy:
                    self.edges['ka'] = time.time()
                    await self.sound.keepalive()
            await asyncio.sleep(30)

    async def sound_test(self, name='bears'):
        lg, ab = NICK.get(name, 'nfl:CHI').split(':')
        cols = COLORS.get(lg + ':' + ab, ['ffb400', 'ffffff'])
        spec = fight_of(lg, {'abbreviation': ab, 'location': {'usc': 'USC', 'wisconsin': 'Wisconsin'}.get(name, '')})
        steps = fight_show(spec, cols[0], cols[1] or 'ffffff')
        nm = {'bears': 'Bears', 'eagles': 'Eagles', 'usc': 'USC', 'wisconsin': 'Wisconsin'}.get(name, name.title())
        if await self.sound.show(steps, 'fight', 'Touchdown, %s! This is a sound test.' % nm):
            await asyncio.sleep(max(0, float(self.cfg.get('sound_sync_ms', 300))) / 1000.0)
        await self.bulbs.play(steps, 'TEST sound %s' % name)

    async def shows(self):
        while True:
            prio, _, at, made, kind, cols, cols2, label, info = await self.queue.get()
            late = 15 if kind in ('mutd', 'soon') else (30 if kind in ('turnover', 'kick', 'goal', 'quick', 'fg', 'safety', 'boo') else 90)   # a quick moment a minute late just confuses (Dec 15)
            if prio > 0 and time.time() - made > late:                # a big-game show that waited too long behind others: skip it
                log('skipped (too late):', label)
                continue
            if at > time.time():
                await asyncio.sleep(at - time.time())
            if kind == 'nye' and time.time() - at > 4:                # (another show ran over 11:59:50: the countdown out of step with the TVs is no countdown)
                log('skipped (too late):', label)
                continue
            if self.held():
                log('skipped (lights on hold):', label)
                continue
            if info and (info.get('away') or info.get('home') or info.get('id')):   # (Dec 26: not for a show with no game, like a clinch)
                tk = asyncio.create_task(asyncio.to_thread(tell_screens, self.cfg, info))   # the TVs jump to the game as the lights go
                self.tasks.add(tk)
                tk.add_done_callback(self.tasks.discard)
            try:
                steps = pattern(kind, cols, self.cfg, cols2)
                if self.sound.on(self.movie):
                    try:
                        if await self.sound.show(steps, kind, (info or {}).get('call', '')):
                            await asyncio.sleep(max(0, float(self.cfg.get('sound_sync_ms', 300))) / 1000.0)
                    except Exception as e:
                        log('sound failed:', type(e).__name__, e)
                await self.bulbs.play(steps, label, beat=kind == 'clip')
                self.home_bar = self.home_tv = ''                     # after a show: the home colors back (even over a change made in the Kasa app)
            except Exception as e:
                log('show failed:', type(e).__name__, e)

    async def records(self):
        """Record alerts, like the ticker's: a record broken or tied in the major sports (ESPN's headlines), gold and white."""
        path = os.path.join(HOME, 'records-seen.json')
        try:
            with open(path) as f:
                seen = json.load(f)
            primed = True
        except Exception:
            seen, primed = {}, False
        news = {'nfl': 'football/nfl', 'ncaaf': 'football/college-football', 'nba': 'basketball/nba', 'ncaab': 'basketball/mens-college-basketball',
                'mlb': 'baseball/mlb', 'nhl': 'hockey/nhl', 'wnba': 'basketball/wnba'}
        while True:
            if self.cfg['moments'].get('records'):
                for lg, pth in news.items():
                    try:
                        arts = (await asyncio.to_thread(get_json, ESPN + pth + '/news?limit=30')).get('articles', [])
                    except Exception:
                        continue
                    for art in arts:
                        r = record_of(art, lg)
                        if not r or r[0] in seen:
                            continue
                        seen[r[0]] = time.time()
                        if primed and time.time() - r[1] < 4 * 3600:
                            self.seq += 1
                            self.enqueue((1, self.seq, time.time(), time.time(), 'record', ['ffb400', 'ffffff'], None, 'RECORD: ' + r[2], None))
                            log('record:', r[2])
                cut = time.time() - 5 * 86400
                seen = {k: v for k, v in seen.items() if v > cut}
                try:
                    with open(path, 'w') as f:
                        json.dump(seen, f)
                    primed = True
                except Exception:
                    pass
            await asyncio.sleep(600)

    async def cr7(self):
        """Cristiano Ronaldo's goals for Al Nassr (Saudi league, King's Cup, the Asian cups), like the ticker's Chase to 1K:
        today's and yesterday's matches, every 30 seconds while one is on, else every 10 minutes."""
        if not self.cfg.get('cr7_goals', True):
            return
        known = None
        while True:
            live, keys = False, set()
            days = [datetime.date.today() - datetime.timedelta(days=1), datetime.date.today()]
            for lg in ('ksa.1', 'ksa.kings.cup', 'afc.champions', 'afc.cup'):
                for d in days:
                    try:
                        data = await asyncio.to_thread(get_json, ESPN + 'soccer/%s/scoreboard?dates=%s' % (lg, d.strftime('%Y%m%d')))
                    except Exception:
                        continue
                    for ev in data.get('events', []):
                        comp = (ev.get('competitions') or [{}])[0]
                        me = [c for c in comp.get('competitors', []) if re_search(r'nassr', (c.get('team') or {}).get('displayName', ''))]
                        if not me:
                            continue
                        if ((comp.get('status') or ev.get('status') or {}).get('type') or {}).get('state') == 'in':
                            live = True
                        for i, g in enumerate(comp.get('details') or []):
                            if not g.get('scoringPlay') or g.get('ownGoal') or g.get('shootout'):
                                continue
                            if str((g.get('team') or {}).get('id', '')) != str(me[0].get('team', {}).get('id', '')):
                                continue
                            if not any(re_search(r'cristiano ronaldo', a.get('displayName', '') or a.get('fullName', '')) for a in g.get('athletesInvolved') or []):
                                continue
                            keys.add('%s:%s:%s' % (ev.get('id'), (g.get('clock') or {}).get('displayValue', ''), i))
            if known is not None:
                new = sorted(keys - known)
                for i, k in enumerate(new):
                    tot = self.cr7_total(keys) - (len(new) - 1 - i)       # this goal's number in his career
                    if tot == 1000 and 'cr7:1000' not in self.done:
                        self.mark('cr7:1000')
                        self.add('cr7', 'cr7:' + k, {'abbreviation': 'NASSR'}, 'RONALDO GOAL No. 1,000', 'cr7k', 0, gap=0)
                    else:
                        self.add('cr7', 'cr7:' + k, {'abbreviation': 'NASSR'}, 'RONALDO GOAL' + (' No. %d' % tot if tot else ''), 'td', 0, gap=0)
            known = keys if known is None else (known | keys)
            await asyncio.sleep(30 if live else 600)

    async def fights(self):
        """UFC (ESPN): the main event, a title fight just before it, and a bout you hold with the remote: the winner when it
        ends, a knockout or submission bigger. Boxing (TheSportsDB): the main event's result when it's posted."""
        if not self.cfg.get('fights', True):
            return
        seen, box, first = {}, {}, True
        while True:
            on = False
            try:
                sb = await asyncio.to_thread(get_json, ESPN + 'mma/ufc/scoreboard')
            except Exception:
                sb = {}
            for ev in sb.get('events', []):
                comps = ev.get('competitions') or []
                if not comps:
                    continue
                order = sorted(comps, key=lambda c: c.get('matchNumber') or 99) if any(c.get('matchNumber') for c in comps) else list(reversed(comps))
                big = {str(order[0].get('id')): 'main event'}
                if len(order) > 1 and re_search(r'\btitle (fight|bout)\b|championship', json.dumps(order[1])):
                    big[str(order[1].get('id'))] = 'title fight'
                for c in comps:
                    cid, st = str(c.get('id')), ((c.get('status') or {}).get('type') or {}).get('state', '')
                    if st == 'in':
                        on = True
                    prev, seen[cid] = seen.get(cid), st
                    picked = self.is_focus('ufc', 'ufc' + cid)
                    if first or prev in (None, 'post') or st != 'post' or not (cid in big or picked):
                        continue
                    win = [x for x in c.get('competitors', []) if x.get('winner')]
                    who = ((win[0].get('athlete') or {}).get('displayName') or '').split(' ')[-1] if win else ''
                    txt = json.dumps(c.get('status') or {})
                    how = 'KO' if re_search(r'\bKO\b|\bTKO\b|knockout', txt) else ('submission' if re_search(r'submission', txt) else ('decision' if re_search(r'decision', txt) else ''))
                    self.add('fight', 'ufc:' + cid, {'abbreviation': 'UFC'}, '%s wins%s (%s)' % (who.upper() or 'FIGHT ENDS', ' by ' + how if how else '', big.get(cid, 'your pick')),
                             'td' if how in ('KO', 'submission') else 'quick', 0 if picked else 1, gap=0)
            # boxing: today's main events from TheSportsDB (a result shows up after the fight)
            try:
                for d in (datetime.date.today() - datetime.timedelta(days=1), datetime.date.today()):
                    r = await asyncio.to_thread(get_json, 'https://www.thesportsdb.com/api/v1/json/123/eventsday.php?d=%s&s=Boxing' % d.isoformat())
                    for ev in (r or {}).get('events') or []:
                        eid, done = str(ev.get('idEvent')), bool(re_search(r'finish|^FT$|final', ev.get('strStatus') or '') or (ev.get('strResult') or '').strip())
                        prev, box[eid] = box.get(eid), done
                        if first or prev is None or prev or not done:
                            continue
                        res = (ev.get('strResult') or '').strip()
                        self.add('fight', 'box:' + eid, {'abbreviation': 'BOX'}, (ev.get('strEvent') or 'boxing') + ': ' + (res[:60] or 'result'),
                                 'td' if re_search(r'\bK\.?O\b|\bTKO\b|knockout|stoppage', res) else 'quick', 1, gap=0)
                    await asyncio.sleep(3)
            except Exception:
                pass
            first = False
            await asyncio.sleep(30 if on else 300)

    async def updates(self):
        """Every 6 hours: a newer version of this program on GitHub? Save it and restart into it (the starter brings it back)."""
        me = os.path.abspath(__file__)
        while True:
            await asyncio.sleep(6 * 3600)
            if not self.cfg.get('auto_update', True):
                continue
            try:
                new = await asyncio.to_thread(lambda: urllib.request.urlopen(RAW + '/fancave_lights.py', timeout=20).read().decode('utf-8'))
                with open(me) as f:
                    cur = f.read()
                if new != cur and 'FANCAVE_LIGHTS' in new:
                    compile(new, me, 'exec')                           # only a version that runs
                    with open(me, 'w') as f:
                        f.write(new)
                    log('updated to the newest version: restarting')
                    os._exit(0)
                self.upd = {'at': time.time(), 'res': 'up to date'}
            except Exception as e:
                self.upd = {'at': time.time(), 'res': 'failed (%s)' % type(e).__name__}
                log('update check failed:', type(e).__name__, e)

    async def health(self):
        """The health check (Dec 14): every 15 minutes, ask each light that hasn't been used lately if it's there (no change to
        it), and again 30 minutes before each of your teams' games (the pre-game check, in the log too)."""
        while True:
            await asyncio.sleep(60)
            now, pre = time.time(), None
            for g in list(self.mygames.values()):
                if g.get('state') == 'pre' and 0 < g['t'] - now < 35 * 60 and '%s:%s' % (g['ab'], int(g['t'])) not in self.pre_done:
                    pre = g
            for g in list(self.mygames.values()):                    # (Dec 30, Jamie) the game-day check to the phone: an hour before, and again 20
                for lead in (60, 20):                                 # minutes before if something was wrong, only when there's something to fix
                    k = 'gd%d:%s:%s' % (lead, g['ab'], int(g['t']))
                    if not getattr(self, 'away_on', False) and g.get('state') == 'pre' and lead - 5 < (g['t'] - now) / 60.0 <= lead and k not in self.pre_done and (lead == 60 or k.replace('gd20', 'gd60') in getattr(self, 'gd_bad', set())):
                        self.pre_done.add(k)
                        try:
                            await asyncio.get_event_loop().run_in_executor(None, self.gameday_check, g, lead)
                        except Exception as e:
                            log('game-day check failed:', type(e).__name__, e)
            if not pre and now - self.hc_at < (60 if getattr(self, 'away_on', False) else 15) * 60:   # (away hours: hourly)
                continue
            if self.bulbs.busy:
                continue
            self.hc_at = now
            idle = [ip for ip in self.cfg.get('bulbs', []) if now - self.bulbs.ok_at.get(ip, 0) > 10 * 60]
            if idle:
                try:
                    await self.bulbs._each(lambda d: asyncio.sleep(0), idle)
                except Exception:
                    pass
            if pre:
                self.pre_done.add('%s:%s' % (pre['ab'], int(pre['t'])))
                r = self.report(str(self.cfg.get('remote_code') or ''))
                bad = [i['name'] + ': ' + i['why'] for i in r['items'] if i['level'] in ('red', 'yellow')]
                log('pre-game check (%s):' % pre['ab'], 'all good' if not bad else '; '.join(bad))

    def phone_topic(self):
        """The phone's private ntfy channel: made up once, kept in lights.json only (never in the repo)."""
        t = str(self.cfg.get('phone_topic') or '')
        if not t:
            t = 'fancave-alerts-' + ''.join(random.choice(string.ascii_lowercase + string.digits) for _ in range(12))
            self.cfg['phone_topic'] = t
            save_key('phone_topic', t)
        return t

    def gameday_problems(self):
        """What would stop Open the bar or the game from working: a TV that's off is fine (Jamie turns everything off)."""
        out = []
        for key in ('main', 'stats', 'bar'):                          # a Chromecast that's on but won't take commands: Wireless debugging is off
            host = (self.cfg.get('screens') or {}).get(key)
            tv = self.tvs.get(key) or {}
            if host and tv.get('use') == '?' and (knock_port(host, 8008) or knock_port(host, 8009)):
                out.append('%s: Wireless debugging looks off (on that Chromecast: Settings > System > Developer options > Wireless debugging), so Open the bar can\'t turn it on' % SCREEN_NAME[key].split(' (')[0])
        r = self.report(str(self.cfg.get('remote_code') or ''))
        for i in r['items']:
            if i['name'] in ('Lights', 'Scores feed', 'Score checks') and i['level'] in ('red', 'yellow'):
                out.append('%s: %s' % (i['name'], i['why']))
            elif i['name'] == 'Tablet' and i['level'] == 'red':
                out.append('Tablet: ' + i['why'])
        return out

    def gameday_check(self, g, lead, test=False):
        """Runs in a thread. Nothing wrong: nothing sent (a line in the log). Something wrong: one note to the phone."""
        bad = self.gameday_problems()
        nm = self.HOME_NAME.get('%s:%s' % (g.get('lg', ''), g.get('ab', '')), g.get('ab', 'Your team'))
        when = time.strftime('%I:%M %p', time.localtime(g['t'])).lstrip('0') if g.get('t') else ''
        if not bad and not test:
            log('game-day check (%s, %d min before): all good, nothing sent' % (nm, lead))
            return
        if bad:
            self.__dict__.setdefault('gd_bad', set()).add('gd%d:%s:%s' % (lead, g.get('ab'), int(g.get('t', 0))))
        title = ('Still to fix before ' if lead == 20 else 'Before ') + '%s at %s' % (nm, when) if not test else 'Game-day check (test)'
        body = '\n'.join('- ' + b for b in bad) if bad else 'Everything is ready. You only get a note like this when something needs fixing.'
        ok, why = phone_post(self.phone_topic(), title, body, 'warning' if bad else 'white_check_mark', 'high' if bad else 'default')
        log('game-day check (%s, %d min before): %s; phone %s' % (nm, lead, '; '.join(bad) or 'all good', why))

    def report(self, code):
        """Everything the health check knows, for the remote and the main TV (/hub/report/<channel>)."""
        now, items = time.time(), []
        soon = None
        for g in list(self.mygames.values()):
            if g.get('state') == 'in' or (g.get('state') == 'pre' and -600 < g['t'] - now < 30 * 60):
                if not soon or g['t'] < soon['t']:
                    soon = g
        game = {'soon': bool(soon), 'what': ('%s %s' % (soon['ab'], 'playing now' if soon.get('state') == 'in' else 'kicks off in %d min' % max(0, round((soon['t'] - now) / 60)))) if soon else ''}

        def mins(sec):
            m = int(sec // 60)
            return '%d min' % m if m < 90 else ('%d hr' % round(m / 60.0) if m < 2880 else '%d days' % round(m / 1440.0))
        names = {'main': 'Main TV', 'matchup': 'Matchup screen', 'stats': 'Matchup Stats', 'bar': 'Bar screen'}
        st = LINE.status.get('fancave-remote-' + str(code).lower(), {}) if code else {}
        for k, m in sorted(st.items()):
            if m.get('screen') in ('lights', '') or m.get('from') == 'lights':
                continue
            ago = now - m.get('at', 0) / 1000.0
            if ago > 2 * 86400:
                continue
            nm = names.get(m.get('screen'), m.get('screen') or 'Screen') + (' · ' + m['name'] if m.get('name') else '')
            hp, lv, why = m.get('hp') or {}, 'green', 'OK'
            tvn = (self.tvs.get(m.get('screen')) or {}) if ago > 7 * 60 else {}
            if tvn.get('use') in ('watching', 'asleep', 'idle'):          # (Dec 27) its Chromecast is on YouTube TV (or asleep): on purpose, not offline
                lv, why = 'grey', {'watching': 'watching %s (the ticker waits)' % (tvn.get('app') or 'another app'), 'asleep': 'asleep', 'idle': 'on the home screen'}[tvn['use']]
            elif ago > 7 * 60:
                lv, why = ('red' if soon else 'grey'), ('no check-in for %s (off, asleep, or not on the ticker?)' % mins(ago) if soon else 'last seen %s ago (off?)' % mins(ago))
            elif hp.get('f', 0) >= 3:
                lv, why = 'red', "can't reach the scores (%d tries in a row)" % hp['f']
            elif hp.get('d', 0) > 20 * 60:
                lv, why = 'red', 'scores not updated for %s' % mins(hp['d'])
            elif hp.get('d', 0) > 6 * 60:
                lv, why = 'yellow', 'scores %s old' % mins(hp['d'])
            elif hp.get('ln', 0) > 180:
                lv, why = 'yellow', "hasn't heard the tablet for %s (the remote may not reach it)" % mins(hp['ln'])
            elif hp.get('e', 0):
                lv, why = 'yellow', '%d page error%s in the last hour (%s)' % (hp['e'], '' if hp['e'] == 1 else 's', hp.get('em', ''))
            elif hp:
                why = 'scores %s' % ('just updated' if hp.get('d', 0) < 90 else 'updated %s ago' % mins(hp['d'])) + (' · %dx%d' % (hp['w'], hp['h']) if hp.get('w') else '')
            items.append({'name': nm, 'level': lv, 'why': why, 'ago': int(ago)})
        B = list(self.cfg.get('bulbs') or [])
        bad = [ip for ip in B if ip in self.bulbs.err and self.bulbs.err[ip][0] >= self.bulbs.ok_at.get(ip, 0)]
        unk = [ip for ip in B if ip not in self.bulbs.err and ip not in self.bulbs.ok_at]
        if self.off:
            items.append({'name': 'Lights', 'level': 'green', 'why': 'turned off with the remote'})
        elif not B:
            items.append({'name': 'Lights', 'level': 'yellow', 'why': 'no lights set up'})
        elif bad:
            items.append({'name': 'Lights', 'level': 'red' if len(bad) == len(B) else 'yellow', 'why': '%d of %d not answering: %s (unplugged, switched off at the wall, or off the Wi-Fi?)' % (len(bad), len(B), ', '.join(bad))})
        else:
            items.append({'name': 'Lights', 'level': 'green', 'why': 'all %d answering' % len(B) + (' (%d not checked yet)' % len(unk) if unk else '')})
        fails = max(self.espn_bad.values()) if self.espn_bad else 0
        last = max(self.espn_ok.values()) if self.espn_ok else 0
        if fails >= 5:
            items.append({'name': 'Scores feed', 'level': 'red', 'why': "the tablet can't reach ESPN (%d tries in a row): check its internet" % fails})
        elif last and now - last > 15 * 60:
            items.append({'name': 'Scores feed', 'level': 'yellow', 'why': 'last read %s ago' % mins(now - last)})
        else:
            items.append({'name': 'Scores feed', 'level': 'green', 'why': 'reading' if last else 'starting'})
        pb = self.beat.get('poll')
        if pb and now - pb > 120:                                      # (Dec 26: the score loop died with the lights for 16 minutes and the remote only said "yellow")
            items.append({'name': 'Score checks', 'level': 'red', 'why': 'stopped %s ago on the tablet (they restart on their own; if this stays red, run ~/fancave-lights/start.sh)' % mins(now - pb)})
        recent = [(k, v) for k, v in self.job_err.items() if now - v['at'] < 30 * 60]
        if recent:
            k, v = max(recent, key=lambda kv: kv[1]['at'])
            items.append({'name': 'Tablet', 'level': 'yellow', 'why': '%s hit an error %s ago and restarted itself (%s)%s' % (k, mins(now - v['at']), v['err'][:80], '' if len(recent) == 1 else ' (+%d more)' % (len(recent) - 1))})
        up = 'running %s' % mins(now - self.started)
        if self.upd['at'] and self.upd['res'] != 'up to date':
            items.append({'name': 'Tablet', 'level': 'yellow', 'why': up + ' · last update check ' + self.upd['res']})
        else:
            items.append({'name': 'Tablet', 'level': 'green', 'why': up + (' · up to date (checked %s ago)' % mins(now - self.upd['at']) if self.upd['at'] else ' · checks for updates every 6 hours')})
        order = {'red': 3, 'yellow': 2, 'green': 1, 'grey': 0}
        level = max([i['level'] for i in items] or ['green'], key=lambda x: order[x])
        return {'at': int(now * 1000), 'level': 'green' if level == 'grey' else level, 'game': game, 'items': items}


import re as _re
REC_RE = _re.compile(r"\b(break(s|ing)?|broke|set(s|ting)?|shatter(s|ed|ing)?|smash(es|ed|ing)?|eclips(e|es|ed|ing)|surpass(es|ed|ing)?|pass(es|ed)|top(s|ped)|ti(e|es|ed)|tying|claim(s|ed)?|own(s|ed)?|new)\b[^.;:]{0,70}\brecords?\b|\brecord[- ](breaking|setting|tying)\b|\b(all-time|career) (leader|record)\b|\b(most|fastest|first|youngest|oldest)\b[^.;:]{0,60}\b(ever|in [\w.' -]{0,30}history)\b|\bmakes? history\b", _re.I)
REC_NOT = _re.compile(r"\?|\b(could|can|would|will|might|may|chas(e|es|ing)|on pace|near(s|ing)?|closing in|close to|eyes|eyeing|within|approach(es|ing)?|threat(en|ens)?|bid|shot at|path to|how|why|watch(ing)?|preview|odds|fantasy|bet(s|ting)?|picks?|predictions?|aims?|sights|looks? to|tries|try|chance|potential|projected|still|ranking|best (\w+ )?records?|worst (\w+ )?records?|record (deal|contract|crowd|attendance|ratings?|viewership|audience|revenue|label|signing|fee|transfer|haul|sales?)|\d+-\d+(-\d+)? record|records? (at|to|is|falls|improves|drops|moves)\b|on the record|off the record)\b", _re.I)
REC_LG = _re.compile(r"\b(NFL|NBA|MLB|NHL|WNBA|MLS|NCAA|FBS|FCS|AL|NL|American League|National League|Division I|[Cc]ollege [Ff]ootball|[Cc]ollege [Bb]asketball|[Mm]ajor [Ll]eague|Premier League|Champions League|[Ll]eague|Big Ten|SEC|ACC|Big 12|Big East|Pac-12|Mountain West|[Cc]onference|[Ww]orld|Olympic|Super Bowl|World Series|Stanley Cup|NBA Finals|[Pp]ostseason|[Pp]layoffs?|[Bb]owl|[Ee]ver|[Hh]istory)\b")
REC_SMALL = _re.compile(r"\b(school|program|franchise|team|club|stadium|arena|ballpark)\b", _re.I)
REC_POSS = _re.compile(r"([A-Z][\w.&-]*(?: [A-Z][\w.&-]*){0,3})'s? (all-time|career|single-season|single-game|season|freshman|rookie|postseason|passing|rushing|receiving|scoring)\b")
MY_TEAM_IDS = {'nfl': ('3', '21'), 'ncaaf': ('30', '275'), 'nba': ('4', '24'), 'mlb': ('4',), 'nhl': ('4',)}


def record_of(art, lg):
    """(id, published time, headline) for a story about a record just broken or tied, else None."""
    hd = str(art.get('headline') or '')
    if not hd or str(art.get('type', '')).lower() in ('media', 'video', 'preview') or not REC_RE.search(hd) or REC_NOT.search(hd):
        return None
    mine = any(str(c.get('teamId') or (c.get('team') or {}).get('id') or '') in MY_TEAM_IDS.get(lg, ()) for c in art.get('categories') or [])
    big = bool(REC_LG.search(hd)) and not REC_SMALL.search(hd) and all(REC_LG.search(m.group(1)) for m in REC_POSS.finditer(hd))
    if not (big or mine):
        return None
    try:
        pub = datetime.datetime.fromisoformat(str(art.get('published') or art.get('lastModified')).replace('Z', '+00:00')).timestamp()
    except Exception:
        return None
    return (str(art.get('id') or hd), pub, hd)


# ---------------------------------------------------------------- commands
async def scan(base_ip, creds=None):
    """Every Kasa device on that network, asked one address at a time (twice, slowly) so a sleepy bulb isn't missed."""
    from kasa import Discover
    if base_ip.count('.') == 2:
        base_ip += '.0'                                             # "192.168.1" works too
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
                name = '(wrong Kasa email / password?)' if 'auth' in msg or 'credential' in msg or 'login' in msg or 'challenge' in msg or 'Authentication' in type(e).__name__ else '(no name: %s)' % type(e).__name__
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
    if '@' not in cfg['email']:
        print('That email doesn\'t look right. Run setup again.')
        return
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
        locked = [f for f in bulbs if 'password' in f[2]]
        if locked and len(locked) >= len(bulbs) - 1:                   # the new-style bulbs all turned the login down: don't save it
            print('\nKasa turned down that email / password (%d of your %d color lights said so). Nothing was saved, and the lights keep the login they had.' % (len(locked), len(bulbs)))
            print('Check the password by signing in to the Kasa app with it, then run setup again and type it exactly (capitals count).')
            return
        if not bulbs:
            print('\nNo color bulbs answered (KL125s would show as KL125). Is every lamp with one in it switched on?')
            print('Turn them on (the Kasa app should show them online), then run setup again. Nothing was changed.')
            return
        pick = ask('Which ones join the shows? Numbers separated by spaces (leave out a porch or outdoor light), or Enter for every color light (%d)' % len(bulbs))
        ips = [found[int(x) - 1][0] for x in pick.split() if x.isdigit() and 0 < int(x) <= len(found)] if pick else [b[0] for b in bulbs]
        if not ips:
            print('No bulbs picked. Nothing was changed.')
            return
    cfg['bulbs'] = ips
    save_cfg(cfg)
    print('\nSaved %d bulb(s): %s. Test flash (Bears colors) now...' % (len(ips), ', '.join(ips)))
    await Bulbs(cfg).show(COLORS['nfl:CHI'], cfg['quick_flashes'], 'TEST')
    print('Done. Tip: in your router, reserve these addresses for the bulbs so they never change.')


async def cmd_test(args):
    cfg = load_cfg()
    if not cfg['bulbs']:
        sys.exit('No bulbs saved yet: run  python3 fancave_lights.py setup')
    words = [w.lower() for w in args]
    if words and words[0] == 'fight':                                # test fight bears / test fight michigan state / test fight nfl MIN
        name = ' '.join(words[1:]).strip() or 'bears'
        if name in NICK:
            lg, ab = NICK[name].split(':')
            team, cols = {'abbreviation': ab, 'location': {'usc': 'USC', 'wisconsin': 'Wisconsin'}.get(name, '')}, COLORS[NICK[name]]
        elif name.startswith('nfl '):
            q0 = name[4:].upper()                                     # (Dec 27: "test fight nfl WAS" found nobody: ESPN says WSH) the usual other spellings
            q0 = {'WAS': 'WSH', 'JAC': 'JAX', 'LAR': 'LA', 'ARZ': 'ARI', 'GNB': 'GB', 'KAN': 'KC', 'NWE': 'NE', 'NOR': 'NO', 'SFO': 'SF', 'TAM': 'TB', 'LVR': 'LV', 'OAK': 'LV'}.get(q0, q0)
            lg, team, cols = 'nfl', {'abbreviation': q0}, None
        else:
            lg, team, cols = 'ncaaf', {'location': name}, None
        if not cols:                                                 # the team's colors from ESPN
            try:
                q = team['abbreviation'] if lg == 'nfl' else name
                L = get_json(ESPN + LEAGUES[lg] + '/teams?limit=1000')
                for t in (x['team'] for s in L['sports'] for g in s['leagues'] for x in g['teams']):
                    if (lg == 'nfl' and t.get('abbreviation', '').upper() == q.upper()) or (lg == 'ncaaf' and str(t.get('location', '')).lower() == q):
                        cols = team_colors(lg, t)
                        break
            except Exception as e:
                log('colors: could not look up (%s)' % type(e).__name__)
        if not cols:
            print('No team called %s on ESPN, so this is the standard orange and white (NFL: use ESPN\'s letters, like WSH or JAX).' % name)
        else:
            print('colors on the bulbs: #%s and #%s' % (cols[0], cols[1] or 'ffffff'))
        cols = cols or ['ffb400', 'ffffff']
        spec = fight_of(lg, team)
        known = (lg == 'nfl' and team.get('abbreviation', '').upper() in FIGHT_NFL) or (lg == 'ncaaf' and name in FIGHT_NCAAF) or name in NICK
        print('%s: %d beats a minute, %s%s%s' % (name, spec[0], spec[1], ', opening line: ' + spec[2] if spec[2] else '', '' if known else ' (not in the list: the standard march)'))
        b = Bulbs(cfg)
        await b.play(fight_show(spec, cols[0], cols[1] or 'ffffff'), 'TEST fight %s' % name)
        await b.close()
        return
    if words and words[0] == 'color':                                # (Dec 27) test color ff0048 ff0060 ff0080: each one on every light, 6 s, to compare
        L = [w.lstrip('#') for w in words[1:] if re.match(r'^#?[0-9a-f]{6}$', w)] or ['ff0048', 'ff0060', 'ff0080']
        b = Bulbs(cfg)
        for i, h in enumerate(L):
            print('%s: #%s' % ('ABCDEFGH'[i], h))
            await b.play([([h], 6.0, 100, 0)], 'TEST color %s' % h)
            await asyncio.sleep(1.5)
        await b.close()
        return
    key = next((NICK[w] for w in words if w in NICK), 'nfl:CHI')
    kind = next((w for w in words if w in SHOWS), 'quick')
    other = COLORS['nfl:CHI'] if key != 'nfl:CHI' else COLORS['nfl:PHI']
    b = Bulbs(cfg)
    await b.play(pattern(kind, COLORS[key], cfg, other), 'TEST %s %s' % (key, kind))
    await b.close()


async def cmd_run():
    cfg = load_cfg()
    if not cfg['bulbs']:
        sys.exit('No bulbs saved yet: run  python3 fancave_lights.py setup')
    log('watching:', ', '.join('%s %s' % (k.upper(), '/'.join(v)) for k, v in cfg['teams'].items() if v),
        '+ NFL prime time' if cfg['primetime_nfl'] else '', '| bulbs:', ', '.join(cfg['bulbs']))
    log('also:', 'the ticker\'s big games' if cfg['big_games'] else '', '| moments:', ', '.join(k for k, v in cfg['moments'].items() if v))
    loop = asyncio.get_running_loop()
    def quiet(lp, ctx):                                            # the bulb library's "Unclosed client session" notes: harmless, keep them out of the log
        if 'Unclosed' in str(ctx.get('message', '')):
            return
        lp.default_exception_handler(ctx)
    loop.set_exception_handler(quiet)
    if cfg.get('hub', True):
        try:
            hub_serve(int(cfg.get('hub_port', 8080)))
            NTFY[0] = 'http://127.0.0.1:%d/hub/' % int(cfg.get('hub_port', 8080))
            HUB_CODE[0] = str(cfg.get('remote_code') or '').lower()
            ip = my_ip() or '<this tablet>'
            log('hub: on. TVs: http://%s:%d/index.html (matchup.html, stats.html) | remote: http://%s:%d/remote.html' % (ip, int(cfg.get('hub_port', 8080)), ip, int(cfg.get('hub_port', 8080))))
        except Exception as e:
            log('hub: could not start (%s: %s), using ntfy.sh' % (type(e).__name__, e))
    w = Watcher(cfg, Bulbs(cfg))
    w.loop = loop                                                  # (the remote's line runs in a thread: light changes from it go onto this loop)
    if cfg.get('remote_code'):
        log('remote: on (holding a game narrows the lights to it%s)' % (' + your teams' if cfg.get('focus_keep_my_teams', True) else ''))
    if cfg.get('sound'):
        log('sound: on (%s, volume %s)%s' % (cfg.get('sound_mode', 'all'), cfg.get('sound_volume', 9), '' if w.sound.tools() else ' but the Termux:API tools are missing: pkg install termux-api'))
    jobs = [('the score checks', w.poll), ('the light shows', w.shows), ('records', w.records), ('updates', w.updates), ('the remote', w.remote), ('Ronaldo', w.cr7),
            ('fights', w.fights), ('Illinois', w.illinois), ('the NFL table', w.nfl_table), ('the glow', w.glow_loop), ('trackers', w.trackers),
            ('milestones', w.milestones), ('New Year', w.nye), ('party beat', w.party_beat), ('away hours', w.away_loop), ('2005 replay', w.replay_loop), ('sound', w.sound_loop), ('the health check', w.health), ('the bar switch', w.bar_switch), ('the TV checks', w.tvs_loop), ('the finder', w.finder), ('the dress rehearsal', w.reh_loop)]
    await asyncio.gather(*[supervise(w, nm, fn) for nm, fn in jobs])


async def supervise(w, name, fn):
    """(Dec 26) Runs one of the hub's jobs and starts it again if it crashes, so one bug can't stop the rest (a broken line in the
    remote's job took the lights and the score checks down for 16 minutes). Waits 15 s, 30 s... (at most 5 minutes) between tries;
    the log gets the error and the line it came from, the remote's health list says it restarted."""
    fails = 0
    while True:
        t0 = time.time()
        try:
            await fn()
            return                                                     # (a job that ends on its own, e.g. nothing to do, stays ended)
        except asyncio.CancelledError:
            raise
        except Exception as e:
            fails = fails + 1 if time.time() - t0 < 600 else 1
            wait = min(300, 15 * fails)
            tb = traceback.extract_tb(e.__traceback__)
            where = ('line %d (%s)' % (tb[-1].lineno, tb[-1].name)) if tb else ''
            err = '%s: %s %s' % (type(e).__name__, e, where)
            log('%s stopped: %s; starting it again in %d s' % (name, err, wait))
            w.job_err[name] = {'at': time.time(), 'err': err, 'n': fails}
            await asyncio.sleep(wait)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'run'
    if cmd == 'setup':
        asyncio.run(cmd_setup())
    elif cmd == 'test':
        asyncio.run(cmd_test(sys.argv[2:]))
    elif cmd == 'sound':                                              # sound on | off | calls | all | vol N | keepalive N | test [team] | (nothing: what's set)
        cfg, a = load_cfg(), [x.lower() for x in sys.argv[2:]]
        if a[:1] == ['on']:
            save_key('sound', True)
        elif a[:1] == ['off']:
            save_key('sound', False)
        elif a[:1] in (['calls'], ['all']):
            save_key('sound_mode', a[0])
        elif a[:1] == ['vol'] and len(a) > 1 and a[1].isdigit():
            save_key('sound_volume', max(0, min(15, int(a[1]))))
        elif a[:1] == ['keepalive'] and len(a) > 1 and a[1].isdigit():
            save_key('sound_keepalive_min', int(a[1]))
        elif a[:1] == ['test']:
            async def t():
                c = load_cfg()
                c['sound'], c['sound_mode'] = True, c.get('sound_mode') if c.get('sound_mode') != 'off' else 'all'
                w = Watcher(c, Bulbs(c))
                if not w.sound.tools():
                    print('The Termux:API tools are missing: install the Termux:API app (same place you got Termux), then: pkg install termux-api')
                await w.sound_test(a[1] if len(a) > 1 else 'bears')
                await asyncio.sleep(3)
                await w.bulbs.close()
            asyncio.run(t())
            return
        c = load_cfg()
        print('Sound: %s | mode: %s | volume: %s (quiet hours %s) | keep-awake: %s | Bluetooth only: %s' % (
            'ON' if c.get('sound') else 'off', c.get('sound_mode'), c.get('sound_volume'), c.get('sound_quiet_volume'),
            ('every %s min' % c.get('sound_keepalive_min')) if c.get('sound_keepalive_min') else 'off', 'yes' if c.get('sound_require_bt', True) else 'no'))
        if a[:1] in (['on'], ['off'], ['calls'], ['all'], ['vol'], ['keepalive']):
            print('Restart the lights to use it: ./start.sh')
    elif cmd == 'glowlights':                                         # which lights do the game glow: addresses (or their last number), or "all"
        cfg = load_cfg()
        want = sys.argv[2:]
        if not want or want[0].lower() == 'all':
            save_key('glow_lights', [])
            print('Game glow: every light (%s). Restart with ./start.sh' % ', '.join(cfg['bulbs']))
            return
        pick = [ip for ip in cfg['bulbs'] if any(ip == w or ip.split('.')[-1] == w.split('.')[-1] for w in want)]
        if not pick:
            print('None of those are in the show. Your lights: %s' % ', '.join(cfg['bulbs']))
            return
        save_key('glow_lights', pick)
        rest = [ip for ip in cfg['bulbs'] if ip not in pick]
        print('Game glow: %s. Shows only: %s. Restart with ./start.sh' % (', '.join(pick), ', '.join(rest) or 'none'))
    elif cmd == 'swap' and len(sys.argv) > 3:                       # a replaced bulb: swap 53 192.168.1.60 (its spot, glow or bar, carries over)
        cfg = load_cfg()
        old, new = sys.argv[2], sys.argv[3]
        if new.count('.') != 3:
            new = '.'.join(cfg['bulbs'][0].split('.')[:3] + [new.split('.')[-1]]) if cfg['bulbs'] else new
        hit = [ip for ip in cfg['bulbs'] if ip == old or ip.split('.')[-1] == old.split('.')[-1]]
        if not hit or new.count('.') != 3:
            print('%s is not one of your lights (%s). Use: python fancave_lights.py swap OLD NEW' % (old, ', '.join(cfg['bulbs'])))
            return
        rep = lambda L: [new if ip == hit[0] else ip for ip in L]
        save_key('bulbs', rep(cfg['bulbs']))
        if cfg.get('glow_lights'):
            save_key('glow_lights', rep(cfg['glow_lights']))
        lo = cfg.get('light_order')
        if isinstance(lo, dict) and hit[0] in lo:                     # (Dec 28) its place left to right carries over too
            lo[new] = lo.pop(hit[0])
            save_key('light_order', lo)
        print('Swapped %s for %s. Your lights: %s. Restart with ./start.sh, then tap Test flash on the remote.' % (hit[0], new, ', '.join(rep(cfg['bulbs']))))
    elif cmd == 'find' and len(sys.argv) > 2:
        cf = load_cfg()                                             # with the saved Kasa login, so each light gives its name (Dec 15)
        for f in asyncio.run(scan(sys.argv[2], Bulbs(cf)._creds())):
            print('%-15s %-8s %s' % f)
    elif cmd == 'order':                                              # order: each light blinks green; type where it hangs (1 = left)
        cf = load_cfg()
        bl = Bulbs(cf)
        pos, ips = {}, list(cf.get('bulbs') or [])
        print('Each light will blink green a few times. Type its place, left to right as you face the room (1, 2, 3...), or just Enter to skip it.')

        async def blink(ip):
            from kasa import Module
            snap = await bl.snapshot([ip])
            for k in range(3):
                async def g(d, on=(k % 2 == 0)):
                    if Module.Light in d.modules:
                        if not d.is_on:
                            await d.turn_on()
                        await d.modules[Module.Light].set_hsv(120, 100, 100 if on else 5)
                await bl._each(lambda d: g(d, True), [ip])
                await asyncio.sleep(0.5)
                await bl._each(lambda d: g(d, False), [ip])
                await asyncio.sleep(0.4)
            await bl._each(lambda d: g(d, True), [ip])
            return snap

        async def walk():                                           # (one run for all of them: the lights' connections stay on one loop)
            for ip in ips:
                snap = await blink(ip)
                ans = (await asyncio.get_running_loop().run_in_executor(None, input, '  %s (blinking, now green): place? ' % ip)).strip()
                await bl.restore_all(snap, 0, [ip])
                if ans.isdigit():
                    pos[ip] = int(ans)
            await bl.close()

        asyncio.run(walk())
        save_key('light_order', pos)
        print('Saved: ' + ', '.join('%s = %s' % (ip, pos[ip]) for ip in sorted(pos, key=pos.get)) + '. Restart: ./start.sh')
    elif cmd == 'signal':                                             # signal: each light's Wi-Fi strength (Dec 25: the strip kept timing out)
        cf = load_cfg()
        bl = Bulbs(cf)

        async def sig():
            for ip in list(cf.get('bulbs') or []) + ([cf['bar_switch']['ip']] if (cf.get('bar_switch') or {}).get('ip') else []):
                try:
                    d = await asyncio.wait_for(bl._dev(ip), 15)
                    r = getattr(d, 'rssi', None)
                    word = '?' if r is None else ('strong' if r >= -60 else 'OK' if r >= -67 else 'weak' if r >= -75 else 'very weak')
                    print('  %-15s %-22s %s dBm  %s' % (ip, str(getattr(d, 'alias', '') or '')[:22], r, word))
                except Exception as e:
                    print('  %-15s no answer (%s)' % (ip, type(e).__name__))
            await bl.close()
            print('Weak or very weak: move the Orbi satellite closer, or the light closer to it. (-50 is great, -80 is barely there.)')

        asyncio.run(sig())
    elif cmd == 'burgundy':                                           # (Dec 27) burgundy ff0080: the shade maroon / burgundy teams get on the bulbs
        v = (sys.argv[2:3] or [''])[0].lstrip('#').lower()
        if re.match(r'^[0-9a-f]{6}$', v):
            save_key('burgundy', v)
            print('Burgundy on the bulbs: #%s (the running lights pick it up within a minute)' % v)
        else:
            print('Burgundy on the bulbs: #%s. Compare shades: python fancave_lights.py test color ff0048 ff0060 ff0080, then: python fancave_lights.py burgundy <the one you like>' % burgundy())
    elif cmd == 'barswitch':                                          # barswitch "The Bar" | barswitch 192.168.1.60 | barswitch off | barswitch
        cf, a = load_cfg(), sys.argv[2:]
        cur = cf.get('bar_switch') or {}
        if not a:
            print('Bar switch: %s' % ('"%s" at %s' % (cur.get('name', ''), cur.get('ip')) if cur.get('ip') else 'none. Add one: python fancave_lights.py barswitch "The Bar"'))
        elif a[0].lower() == 'off':
            save_key('bar_switch', {})
            print('Bar switch removed. Restart: ./start.sh')
        else:
            want = ' '.join(a).strip()
            base = my_ip() or '192.168.1.1'
            print('Looking for "%s" on the Wi-Fi (about a minute)...' % want)
            found = asyncio.run(scan(base, Bulbs(cf)._creds()))
            key = lambda t: re.sub(r'[^a-z0-9]', '', t.lower())
            hit = [x for x in found if x[0] == want or key(x[2]) == key(want)]
            if not hit:
                print('Not found. The Kasa devices on the Wi-Fi:')
                for x in found:
                    print('  %-15s %-8s %s' % x)
                print('Use the exact name (or the address): python fancave_lights.py barswitch "<name>"')
            else:
                ip, model, name = hit[0]
                if ip in (cf.get('bulbs') or []) and not model.upper().startswith(('HS', 'KP', 'EP', 'P1', 'KS')):
                    print('Note: %s (%s) looks like a light, not a plug.' % (name, model))
                save_key('bar_switch', {'ip': ip, 'name': name})
                print('Bar switch: "%s" (%s, %s). Turning it on opens the bar, off closes it. Restart: ./start.sh' % (name, ip, model))
    elif cmd == 'screens':                                            # screens | screens add main 192.168.1.120 | screens test main open|close | screens remove main
        cfg, a = load_cfg(), sys.argv[2:]
        sc = dict(cfg.get('screens') or {})
        if a[:1] == ['add'] and len(a) > 2 and a[1] in SCREEN_PAGE:
            sc[a[1]] = a[2]
            save_key('screens', sc)
            print('%s: %s. Try it: python fancave_lights.py screens test %s open' % (SCREEN_NAME[a[1]], a[2], a[1]))
            if a[1] == 'matchup':
                info = samsung_info(a[2])
                if info and info.get('wifiMac'):
                    save_key('samsung_mac', info['wifiMac'])
                    print('Samsung found: %s (%s)' % (info.get('modelName') or info.get('name') or 'TV', info['wifiMac']))
                else:
                    print('The Samsung didn\'t answer at that address: is it on?')
        elif a[:1] == ['pair'] and a[1:2] == ['matchup'] and sc.get('matchup'):
            print('Look at the Samsung: choose Allow when it asks (you have 60 seconds)...')
            ok, words = samsung_key(sc['matchup'], None, 60)
            print('Paired: it won\'t ask again.' if ok and os.path.exists(SAMSUNG_TOKEN) else ('Connected (%s)' % words if ok else 'NOT DONE: ' + words))
        elif a[:1] == ['apps'] and a[1:2] == ['matchup'] and sc.get('matchup'):     # the Samsung's apps (to find its browser)
            try:
                apps = samsung_apps(sc['matchup'])
                for nm, aid in apps:
                    print('%-30s %s' % (nm, aid))
                if not apps:
                    print('The Samsung didn\'t send its app list (some models don\'t).')
            except Exception as e:
                print('NOT DONE: %s %s' % (type(e).__name__, str(e)[:80]))
        elif a[:1] == ['fix'] and len(a) == 3 and a[2].isdigit():                   # (Dec 27) screens fix bar 41234: one step after a restart
            k = a[1]
            if not sc.get(k):
                print('No screen called %s (main, stats, bar).' % k)
            else:
                ip = sc[k].split(':')[0]; dev = '%s:%s' % (ip, a[2])
                c = _adb(['connect', dev], 10)
                if 'timed out' in c or c.startswith('ERR'):                 # (Dec 27: adb itself was stuck; kill-server fixed it) restart adb, try again
                    _adb(['kill-server'], 10); _adb(['start-server'], 15)
                    c = _adb(['connect', dev], 15)
                if 'connected' not in c or 'failed' in c or 'unable' in c:
                    print('%s: NOT DONE: %s (is that the port under IP address & Port, with Wireless debugging still on? if it asks, pair again: Pair device with pairing code)' % (SCREEN_NAME[k], c[:80]))
                else:
                    _adb(['-s', dev, 'tcpip', '5555'], 10); time.sleep(3)
                    use, app = tv_front(sc[k])
                    print('%s: %s' % (SCREEN_NAME[k], 'FIXED: port 5555 open again (%s). You can turn Wireless debugging off.' % (app or use) if use != '?' else 'connected on %s, but 5555 didn\'t open; run it again' % a[2]))
        elif a[:1] == ['fix']:                                                      # (Dec 26) reopen port 5555 on the Chromecasts that lost it
            keys = [k for k in (a[1:] or ['main', 'stats', 'bar']) if sc.get(k) and k != 'matchup']
            for k in keys:
                use, app = tv_front(sc[k])
                if use != '?':
                    print('%s: fine (%s)' % (SCREEN_NAME[k], app or use))
                    continue
                print('%s: not reachable. On that Chromecast: Settings > System > Developer options > Wireless debugging: On, then run: python fancave_lights.py screens fix %s <the port shown under IP address & Port>' % (SCREEN_NAME[k], k))
        elif a[:1] == ['browser'] and a[1:2] == ['matchup'] and len(a) > 2:         # use this app as its browser
            save_key('samsung_browser', a[2])
            print('The Samsung\'s browser: %s' % a[2])
        elif a[:1] == ['remove'] and len(a) > 1:
            sc.pop(a[1], None)
            save_key('screens', sc)
            print('Removed', a[1])
        elif a[:1] == ['test'] and len(a) > 2 and a[1] in SCREEN_PAGE and a[2] in ('open', 'close'):
            ok, words = power_screen(cfg, a[1], a[2])
            print('%s: %s' % (SCREEN_NAME[a[1]], words if ok else 'NOT DONE: ' + str(words)))
        else:
            for k in ('main', 'stats', 'matchup', 'bar'):
                print('%-28s %s' % (SCREEN_NAME[k], sc.get(k) or '(not set up)'))
            print('Add one: python fancave_lights.py screens add main|stats|bar|matchup <address>; then: screens test <name> open | close')
        if a[:1] in (['add'], ['remove']):
            print('Restart the lights so the remote uses it: ./start.sh')
    elif cmd == 'run':
        asyncio.run(cmd_run())
    else:
        print(__doc__)


if __name__ == '__main__':
    main()
