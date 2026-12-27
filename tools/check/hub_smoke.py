#!/usr/bin/env python3
"""Pre-update check for the tablet program (Dec 26, after a one-word slip stopped the lights for 16 minutes).

Runs the real fancave_lights.py `run` for ~25 s in a throwaway home folder with fake lights (tools/check/fakes) and a
fake ESPN (one live Bears game in the red zone, then a touchdown), the web server on a spare port, no updates from
GitHub and no adb. Fails if any job crashes ("... stopped:"), if a traceback shows up, if the web server or the
health report doesn't answer, or if the lights got no commands. Usage:  python3 tools/check/hub_smoke.py
"""
import asyncio, io, json, os, sys, tempfile, threading, time, urllib.request, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, 'fakes'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'lights'))
home = tempfile.mkdtemp(prefix='hubsmoke-')
os.environ['HOME'] = home
os.makedirs(os.path.join(home, 'fancave-lights'))
PORT = 18080 + os.getpid() % 500
json.dump({'bulbs': ['10.0.0.52', '10.0.0.103', '10.0.0.77', '10.0.0.101'], 'remote_code': 'smoketest1', 'hub_port': PORT,
           'screens': {'main': '10.0.0.48', 'stats': '10.0.0.27'}, 'bar_switch': {'ip': '10.0.0.24', 'name': 'The Bar'}, 'delay_sec': 0},
          open(os.path.join(home, 'fancave-lights', 'lights.json'), 'w'))

import fancave_lights as F                                          # noqa: E402
import kasa                                                          # noqa: E402  (the fake)

F.HOME = os.path.join(home, 'fancave-lights'); F.CFG = os.path.join(F.HOME, 'lights.json')
T0 = time.time()


def ev(score_chi, rz, clock):
    team = lambda i, ab, loc, nm, c, a: {'id': i, 'abbreviation': ab, 'location': loc, 'name': nm, 'displayName': loc + ' ' + nm, 'shortDisplayName': nm, 'color': c, 'alternateColor': a}
    return {'id': '990001', 'date': time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime(T0 - 3600)), 'name': 'Green Bay Packers at Chicago Bears', 'shortName': 'GB @ CHI',
            'status': {'period': 2, 'clock': clock, 'displayClock': '%d:%02d' % (clock // 60, clock % 60), 'type': {'state': 'in', 'completed': False, 'detail': '2nd', 'shortDetail': '2nd', 'name': 'STATUS_IN_PROGRESS'}},
            'competitions': [{'id': '990001', 'venue': {'fullName': 'Soldier Field', 'indoor': False},
                              'competitors': [{'id': '3', 'homeAway': 'home', 'score': str(score_chi), 'team': team('3', 'CHI', 'Chicago', 'Bears', '0b162a', 'c83803')},
                                              {'id': '9', 'homeAway': 'away', 'score': '3', 'team': team('9', 'GB', 'Green Bay', 'Packers', '203731', 'ffb612')}],
                              'situation': {'possession': '3', 'down': 1, 'distance': 10, 'yardLine': 85 if rz else 40, 'isRedZone': rz, 'downDistanceText': '1st & 10',
                                            'lastPlay': {'text': 'C.Williams pass to R.Odunze for 12 yards', 'type': {'text': 'Pass'}}},
                              'broadcasts': [{'names': ['FOX']}]}]}


def fake_get_json(url, *a, **k):
    if 'football/nfl/scoreboard' in url:
        t = time.time() - T0
        return {'events': [ev(14 if t > 12 else 7, t < 12, 600 - int(t))]}
    if 'scoreboard' in url:
        return {'events': []}
    return {}


F.get_json = fake_get_json


def local_site(path):                                                # the web server serves this working copy, not GitHub Pages
    import mimetypes
    fp = os.path.join(ROOT, (path.split('?')[0].lstrip('/') or 'index.html'))
    try:
        return (open(fp, 'rb').read(), mimetypes.guess_type(fp)[0] or 'application/octet-stream', time.time(), 200)
    except OSError:
        return (b'not here', 'text/plain', time.time(), 404)
F.SITE_COPY.get = local_site
F._adb = lambda args, timeout=10: 'NO_ADB'


async def no_updates(self):
    await asyncio.sleep(3600)
F.Watcher.updates = no_updates                                       # (never pull a new copy from GitHub over the working tree)

out = io.StringIO()


class Tee:
    def write(self, s):
        out.write(s); sys.__stdout__.write(s)

    def flush(self):
        sys.__stdout__.flush()


def http(path):
    try:
        return urllib.request.urlopen('http://127.0.0.1:%d/%s' % (PORT, path), timeout=5).read()
    except Exception as e:
        return ('ERR %s' % e).encode()


async def main():
    task = asyncio.ensure_future(F.cmd_run())
    for _ in range(25):
        await asyncio.sleep(1)
        if task.done():
            import traceback as _tb; e = task.exception(); print('the program ended early:', ''.join(_tb.format_exception(e)) if e else 'cancelled')
            break
    rep = await asyncio.to_thread(http, 'hub/report/fancave-remote-smoketest1')
    page = await asyncio.to_thread(http, 'remote.html')
    task.cancel()
    return rep, page

with contextlib.redirect_stdout(Tee()), contextlib.redirect_stderr(Tee()):
    loop = asyncio.new_event_loop()                                  # (not asyncio.run: it would wait forever on the hub's threads)
    try:
        rep, page = loop.run_until_complete(main())
    except SystemExit as e:
        rep, page = b'', b''
        print('EXIT', e)

log = out.getvalue()
problems = []
if ' stopped: ' in log:
    problems += [l for l in log.splitlines() if ' stopped: ' in l]
if 'Traceback' in log:
    problems.append('a traceback in the output')
try:
    r = json.loads(rep)
    bad = [i for i in r.get('items', []) if i.get('name') in ('Score checks',) and i.get('level') == 'red']
    if bad:
        problems.append('health: %s' % bad)
except Exception:
    problems.append('the health report did not answer: %r' % rep[:120])
if b'<html' not in page.lower() and b'<!doctype' not in page.lower():
    problems.append('the web server did not serve remote.html: %r' % page[:120])
if not kasa.SENT:
    problems.append('the lights got no commands (a live Bears game was on)')
print('\n=== hub smoke test: %s ===' % ('PASS' if not problems else 'FAIL'))
print('lights got %d commands; health: %s' % (len(kasa.SENT), (json.loads(rep).get('level') if rep.startswith(b'{') else '?')))
for p in problems:
    print(' -', p)
sys.stdout.flush()
os._exit(1 if problems else 0)                                        # (the hub's threads would keep the process alive)
