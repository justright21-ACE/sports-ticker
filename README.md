# Edwards' Sports Wire

A full-screen live sports ticker for the FanCave TVs: every league's scores, big screens for the games that matter,
a matchup screen, a stats screen, and Kasa lights that flash for scores.

**Every option, always current:** [help.html](https://justright21-ace.github.io/sports-ticker/help.html) (or add `?help` to any screen).
It also has a box that explains any TV's link. **Everything that's been built, in detail:** [CHANGELOG.md](CHANGELOG.md).

## The screens

In the FanCave: the **main ticker** is the left Vizio, the **matchup screen** is the corner HP monitor (Chromecast with Google TV), and **Matchup Stats** is the right Vizio. The 75" Samsung is the TV you watch, not part of the ticker. All three load from the lights tablet (the hub): `http://<tablet>:8080/index.html`, `matchup.html`, `stats.html`, each with `?remote=<your code>`.

| Screen | Link | What it shows |
|---|---|---|
| Main ticker | [index.html](https://justright21-ace.github.io/sports-ticker/) | Every league's games, big screens for primetime / your teams / close games, standings, the bottom bar, the Wire Wrap mornings and nights, RECRUITING in signing season |
| Matchup | [matchup.html](https://justright21-ace.github.io/sports-ticker/matchup.html) | One game at a time: the field, the drive, timeouts and challenges, every flag; red zone mode while football is live; a halftime show at football halftime; a Star Matchup before marquee NFL games and fight main events; hockey gets a power-play countdown, shots and goalies, a rink with the period's shots, and shot attempts by period |
| Matchup Stats | [stats.html](https://justright21-ace.github.io/sports-ticker/stats.html) | The matchup screen's game in numbers: tale of the tape, form, injuries, live team stats, box score, scoring, win probability |

**Phone remote:** [remote.html](https://justright21-ace.github.io/sports-ticker/remote.html). At the top, your teams: today's games, live first (score, clock, channel, the possession and RED ZONE in football, Wemby's and Bedard's lines, Ronaldo's goals for Al Nassr), then each team's next game this week; tap one to put it on the screens. Put any of today's games on every screen, the main TV or the side TVs (1, 5, 15 minutes or until you say), Bears / USC game buttons, the Wire Wrap or RECRUITING on the main TV, red zone on / off / auto, back to normal, and which screens are listening and what each shows. Also: REFRESH SCREENS (reloads every TV), Wire Wrap on all three TVs, NBA / college hoops crunch time, and the Lights row. Add it to your home screen and it opens like an app. It talks to the TVs through the lights tablet on the home Wi-Fi (opened from `http://<tablet>:8080/remote.html`; from GitHub it falls back to a private ntfy.sh channel); each TV's link needs `&remote=<your code>` once (the gear in the remote shows the code and the full links). A screen the remote is holding shows a small REMOTE tag. A game sent to the main TV gets a full big screen of its own (a YOUR PICK tab) even if it normally wouldn't. With the remote's code in the lights' `lights.json` (`"remote_code"`), holding a game also narrows the Kasa lights to that game plus your teams (`"focus_keep_my_teams": false` for only that game); the lights show up in the remote's Screens list.

Favorites: Bears, Eagles, USC, Wisconsin, Spurs, Bulls, White Sox, Blackhawks (the `favorites` setting in index.html).

## Options people actually use

Add them after a `?`, joined with `&` (for example `matchup.html?team=chi&statsec=20`). The full list is on help.html.

| Option | What it does |
|---|---|
| `?team=chi` | Matchup / stats screen: stick to one team's game |
| `?theme=bears` | Force a color theme (`house`, `bears`, `usc`, `wis`, `sox`, `bulls`, `cyber`…); normally it follows the day |
| `?leagues=nfl,ncaaf` | Only these leagues |
| `?wrap=0` | No Wire Wrap on this screen |
| `?recruit=1` / `?recruit=0` | RECRUITING tab always / never |
| `?lightsfollow=0` | This screen doesn't jump to the game the lights flash for |
| `?flags=0` | No penalty FLAG banners |
| `?statsec=20` | Seconds per Matchup Stats panel |
| `?statsgrow=1` | Matchup Stats panels stay at normal size |
| `?remote=<code>` | Listen to your phone remote (once; the TV remembers it). `?remote=off` forgets it |
| `?name=left` | What the remote calls this screen |

## What runs in the background

- **The TVs update themselves.** Each screen checks for a new version every 5 minutes and reloads at the next screen change (about 6–13 minutes after a change).
- **Safety net.** A TV only reloads to a new version whose script parses, so a broken edit can't black out the screens. The *TV safety check* on GitHub (`.github/workflows/check.yml`) also loads every screen after each change and emails the repo owner if one breaks.
- **Illinois high school scores** (`.github/workflows/hs-scores.yml` → `data/hs.json`): during the IHSA playoffs.
- **Star trackers** (`.github/workflows/trackers.yml` → `data/trackers.json`): Wembanyama, Bedard, the Bears record watch and Ronaldo's goal count, every 2 hours.
- **Star matchups** (`.github/workflows/stars.yml` → `data/stars.json`, `data/stars/`): the matchup screen's STAR MATCHUP; photos are freely licensed Wikimedia Commons pictures (credited on screen) or linked from ESPN, never copied.
- **Recruiting** (`.github/workflows/recruits.yml` → `data/recruits.json`): USC and Wisconsin classes, the class rankings and the latest moves from CollegeFootballData.com. Needs the free key saved as the repo secret `CFBD_API_KEY`.
- **Kasa lights** (`tools/lights/`, on the Samsung tablet in Termux): flashes the bulbs in team colors for scores, wins, kickoffs, takeaways and records, glows in your team's colors while it plays (game glow, on/off from the remote), serves the ticker to the TVs and carries the remote's messages on the home Wi-Fi (the hub: http://<tablet>:8080/), and tells the screens which game it's flashing for. The remote's Lights row: Lights off (every light off and kept off until tapped again), Game glow, Movie night (lights down to a faint gold, the TVs but the bar on a gold marquee with the bar's mark), Quiet hours, Test flash, Home colors (the season's team colors between games), Hold lights. It updates itself from here every 6 hours. Its login stays on the tablet only.

## Rules for changes

- Plain ES5 JavaScript (the TV browsers are old). Check: ``npx --yes acorn@8.11.3 --ecma5 <(sed -n '/<script>/,/<\/script>/p' index.html | sed '1d;$d')``
- Test at 1920x1080, 1366x768, 1280x1024 and 800x480.
- Never put keys or passwords in this repo: it's public.
- Pull before pushing (the data jobs commit here too).

## Files

- `index.html`: the whole ticker (all three screens). `matchup.html` and `stats.html` just forward to it.
- `help.html`: the options page.
- `remote.html` (+ `remote.webmanifest`, `img/remote-*.png`): the phone remote.
- `img/`: helmets, touchdown animals, broadcast badges, playoff art.
- `data/`: files the GitHub jobs keep up to date.
- `tools/`: the job scripts (`hs_scores.py`, `recruits.py`, `trackers.py`, `stars/`), the safety check (`check/`) and the lights program (`lights/`).

## Once a season

- `nbaCup` in index.html: the next NBA Cup's nights, groups and knockout dates (each October).
- `PORTAL_OPENS` in tools/recruits.py: the next January transfer portal window.
- `hs-scores.yml`: add the November line back for the IHSA football playoffs.
