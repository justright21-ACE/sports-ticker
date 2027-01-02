# The FanCave Wire: feature notes and history

Everything that's been built, in the order it was added, in full detail (this was the README until Dec 1 2026).
The short guide is in [README.md](README.md); every option, always current, is on [help.html](https://justright21-ace.github.io/sports-ticker/help.html).

## Dec 31 2026: Weekly announcer crews

- Added TV crews for 20 games, Dec 30 2026 to Jan 4 2027 (NFL Week 17 and the College Football Playoff quarterfinals); dropped games before Dec 29.

## Jan 01 2027: The shh: the bar's mark comes alive on the sign

Jamie picked #3 from the mockups.

- On the bar screen's sign, the hand rises into place, the lips appear behind the finger, then a small pop (about 2.5 s). It plays the first time the sign comes around after the page loads, right after Open the bar (the bar screen goes to the sign), and for Guests are here. The rest of the time the mark sits still.
- It needs to know where the hand ends and the lips begin: the mark file now carries that outline ("split"), and the tablet keeps it with the mark (hub change). A mark without it just rises into place. `&shhanim=0` on the bar link turns it off.

## Jan 01 2027: Eliminated teams marked on the standings

Jamie: the standings should show which teams are eliminated.

- Every standings page, every sport: an eliminated team gets a small red **e** after its name (ESPN's mark), and its name and numbers go gray, so the live teams stand out. The green clinch letters are unchanged.

## Jan 01 2027: College football award winners end with New Year's Eve

Jamie: drop the 2026 award winners now; from here on the page goes away after New Year's Eve.

- The award winners screens (THE BIG WINNERS and the rest) now run in December only, from the time 8 or more winners are in through Dec 31. They used to stay through the end of January. Nothing else in the college rotation changes. `?awards=0` still turns them off early.

## Jan 01 2027: Clinch marks on the division standings, every sport

Jamie: the x / y marks only showed on the playoff picture; they belong on the division pages too, in every sport.

- Every standings page (NFL divisions, NBA, NHL, MLB, and the rest) now shows ESPN's clinch mark in small green letters after the team's name, the same as the playoff picture: x playoff spot, y division, z bye (or the conference's best record), * home field / league's best; MLB's w (wild card) and NHL's p (Presidents' Trophy) too. Eliminated teams get no mark. The playoff picture takes the same two extra letters.

## Jan 01 2027: A phone note when a Chromecast drops off

The left Vizio's Chromecast restarted this morning and the tablet lost it (a restart turns Wireless debugging off, and nothing on the network can turn it back on). Jamie found out by looking at a blank screen. The game-day check already warned about this an hour before your own teams' games, but not on other days.

- Now, any day, 8 AM to 11 PM (outside away hours): a Chromecast that's on but hasn't taken commands for 10 minutes sends one note to the phone (ntfy), with the fix: Wireless debugging on that TV, `screens fix main <port>`, Wireless debugging back off. Once per time it happens; it resets when the tablet reaches it again. `"tv_lost_note": false` in lights.json turns it off.

## Jan 01 2027: Rooting against Dallas, Green Bay and Notre Dame

Jamie: "We always root against Dallas, the Packers and Notre Dame, no matter what. Something cheeky when they're winning or score a touchdown, and something extra exciting when they lose."

- **Their games get a big screen** on the main ticker ("Rooting against"), and the heading of any of their games says how it's going in red: "Ugh. The Cowboys are winning", "The Packers are losing. Keep it up", "Tied. Anybody but the Irish".
- **Their touchdown, or when they take the lead:** no touchdown package, no mascot run. A dark "UGH." card drops in with a thumbs-down, what they did ("COWBOYS TOUCHDOWN") and a cheeky line ("AMERICA'S TEAM? NOT IN THIS HOUSE.", "THE CHEESE STANDS ALONE.", "SIT DOWN, IRISH."). Their field goals just flip the number.
- **They lose:** a celebration. Their logo grayed out with a big red L stamped on it, confetti, "COWBOYS LOSE! / HOW 'BOUT THEM COWBOYS?", "PACKERS LOSE! / CHEESE OFF THE MENU!", "NOTRE DAME LOSES! / NOT SO FIGHTING TODAY". Their wins get nothing, even in primetime or a bowl. A Bears win over the Packers is still BEARS WIN.
- **Lights (tablet):** whoever plays them is yours for the day, so that team's scores get shows. Their touchdown: the room deflates, a cold gray-blue sinking to almost off, then back. Their loss: white strobe, confetti colors spinning around the room, then the winner's colors. Setting `root_against` in lights.json (default Dallas, Green Bay, Notre Dame). `?boo=0` turns the TV part off.

## Dec 31 2026: Purple looks purple on the bulbs, gold looks gold

- Jamie: the Ravens had the ball and the bar lights were white and blue, not purple. Jamie's color list gives the Ravens' purple hue 248, and a Kasa bulb shows 240-255 as blue; their gold at hue 46 came out nearly white.
- Any color named purple or violet now goes to the bulbs at hue 272 or more, full color (the Ravens, Vikings, LSU, TCU, Washington and the rest). Any color named gold goes at hue 42 or less, full color, so it reads as gold. The screens' colors aren't touched.

## Dec 31 2026: Party mode and TV mode

Jamie asked for a music/party mode and a TV mode for when no game is on. The remote's **Game mode** button is now **Modes**. It opens Party (Drift or Beat), TV mode and game mode's vibes; no new row. Both new modes ride on game mode: the same quiet, the same "go to" choice of TVs (All TVs includes the bar screen), 6 hours. Only your teams' moments get through: their light shows, and the screens step aside for them the way they do for a game you send.

- **Party mode**
  - The lights:
    - **Drift:** each light in its own party color (purple, pink, blue, gold, teal), moving on to the next every 4 seconds.
    - **Beat:** a gentle pulse at 120 beats a minute, new colors every 8 beats.
    - lights.json options: `party_brightness` (70) and `party_bpm` (120).
  - The main TV, the matchup screen and Matchup Stats: slow drifting party colors, the bar's mark, a big clock, NOW POURING and the drink of the day, and your teams' and tonight's games small along the bottom. On New Year's Eve evening the line under the clock counts down ("1 HOUR 42 MIN TO 2027").
  - The bar screen: the sign, the drinks and the menu.
- **TV mode**
  - The lights: a low warm glow behind the TV (the strip at 18%) and the bar lights warm and soft (30%). lights.json: `tv_strip`, `tv_bar`.
  - Every screen: dim and still. A big gray clock, the date, Chicago's weather, and TONIGHT: up to 6 games, yours first.
- **Midnight:** both modes count down with the screens and the lights. Movie night still skips it.

## Dec 31 2026: No fireworks until midnight

- Jamie: fireworks and confetti on New Year's Eve afternoon should be tomorrow's. New Year's Eve now keeps its gold, white and lavender look with a gentle twinkle and the COUNTDOWN TO 2027 card (stars instead of fireworks). The midnight countdown is the first burst, and New Year's Day keeps the fireworks and confetti.

## Dec 31 2026: Weekly fun fact

- Eagles: Saquon Barkley's 2,005 rushing yards in 2024 are the Eagles' single-season record (source: Pro Football Reference).

## Dec 31 2026: A safety says SAFETY

- Jamie: Nebraska's sack for a safety showed 2-POINT CONVERSION on the main ticker. Two points counted as a safety only if the last play said "safety", and by the time the score changes the last play is usually already the free kick that follows.
- The main ticker now goes, in order: the play says two-point or conversion (a try), or safety or free kick (a free kick only ever follows a safety); then ESPN's scoring plays when they've caught up to the score; then whether that team scored a touchdown in the last 6 minutes (a try); a sack or tackle in the end zone is a safety; with nothing to go on it says 2 POINTS rather than guess.
- The tablet's lights: the same, so a safety gets the safety show (the hard hit, then 2 flashes). Two points without a touchdown by that team in the last 6 minutes is a safety.

## Dec 30 2026: Movie night isn't held up by a game that's gone

- Jamie: movie night on every TV, but the main TV kept its normal loop for a while (then the sign came up on its own). The game sent from the remote earlier (Kraken at Canucks, "until the final") still held the main TV, and a game you send beats the movie sign. The main TV's copy came from the backup scores, which dropped the game once it ended, so the main TV never saw the final and held on with nothing to show.
- Now the movie sign only steps aside while the game you sent is still there to show, and a held game that's gone from the scores for 10 minutes counts as over.

## Dec 30 2026: The new Game Center look for basketball and hockey too

- Jamie: all the sports, not just football. Basketball: the court with the shooter's name big over it, the shot underneath ("3-POINTER · Q4 3:18"), and the result in color (+3 green, MISS red, BLOCKED). Hockey: the rink with the moment big over it (GOAL green, SAVE blue, PENALTY red), the team and time left under it, and LAST PLAY under the rink. No boxes; the stat bars and top performers on the right behind a thin line, as with football.

## Dec 30 2026: Matchup Stats' Game Center in the matchup screen's look

- Jamie: the two screens' football Game Center pages had a similar feel but not a similar look, and the matchup screen's looked better. After a mockup, Jamie said yes.
- Matchup Stats' live Game Center now has no boxes. "GB DRIVE ▶" sits over big DOWN and BALL ON numbers, then the same wide field (no team badge on the ball, as on the matchup screen), then a plain LAST PLAY line. The team stat bars and top performers stay on the right, set off by a thin line instead of a box, with bigger numbers. The top strip and the other pages are as they were. `?gcmu=0` brings back the boxed look.

## Dec 30 2026: The remote's pick shows its leaders on the main TV

- Jamie: picking Kraken at Canucks on the remote, every TV looked right but the main one. It held the game, but no leaders, no period scores, just the score and the clock.
- The game came from the backup scores (SportsBlaze), which has no ESPN game id, and the main TV's big screen loads its leaders and periods from ESPN by that id. Matchup Stats already found the id by the two teams. Now the main TV does too (once found, it's kept; a miss waits 10 minutes before trying again), and it builds the game's teams, records and periods from ESPN's game feed when it has no ESPN scoreboard copy of the game.

## Dec 30 2026: Game-day lights, red zone edge, touchdown shot, Guests are here, game-day check

Jamie picked these from a list of ideas.

- **Pregame:** the TV lights already faded into your team's colors 30 minutes before kickoff, at a soft glow. Now they get a little brighter every minute, the most in the last ten, and reach full glow at kickoff. Kickoff already has its own show.
- **Crunch time:** the TV lights used to pulse fast only in the last two minutes of a one-score game. Now a tight game breathes through the whole final quarter or period, in three steps: a slow breath when it's tight, faster when it's tighter, the fast pulse at the end and in overtime.
  - Football: within 8 points in the 4th (8 minutes left: faster; 2 minutes: fast).
  - Basketball: within 10 points in the last 6 minutes (3 minutes and within 8: faster; the last minute and within 5: fast).
  - Hockey: within a goal in the 3rd, or two goals in the last 5 minutes.
  - Baseball: within two runs from the 8th.
  - A blowout stays calm. `crunch: false` in lights.json goes back to the old last-two-minutes pulse.
- **Halftime:** at halftime, or a hockey intermission, the bar lights go warm and bright (90%) for refills, then back to the game when play starts. `half_bar: false` turns it off, and `half_bar_brightness` sets how bright.
- **Red zone on the main ticker:** when one of your teams has the ball inside the 20 (NFL or college), a glowing edge in its color goes around the main ticker, whatever page is up, with a tag at the bottom like "BEARS · RED ZONE · 2nd & 6 at GB 14". Not on that game's own big screen, which already says so.
- **Touchdown shot:** after one of your teams' touchdowns, a TOUCHDOWN SHOT page leads the bar screen's loop for 5 minutes, right after the celebration: a shot-size pour of the drink of the day ("BEARS OLD FASHIONED SHOT"), with its smoke wood.
- **Guests are here:** a new button between Open the bar and Close the bar on the remote.
  - The bar opens if it's closed (TVs and lights on).
  - Today's team colors walk slowly across the lights as a welcome.
  - Every TV goes to the game: one of yours that's on (football first), else the biggest game on, else yours coming up in the next 3 hours.
  - The bar screen shows the sign for 30 seconds, then the drinks of the day and the full menu with its smoke woods, then its usual loop.
- **Game-day check:** an hour before each of your teams' games, the tablet checks what would stop Open the bar or the game from working, and sends a note to Jamie's phone only if something needs fixing. If it's still wrong, it sends another note 20 minutes before. It checks for:
  - a Chromecast that's on but has Wireless debugging off
  - lights that don't answer
  - the tablet losing the scores feed
  - the tablet's score checks stopping
  - a TV that's simply off is fine.
  - The note goes through the free ntfy app, on a private channel the tablet makes up once and keeps in lights.json only. The remote's Setup shows the channel to subscribe to, and has a Test the game-day check button that sends the note either way. Not during away hours.

## Dec 30 2026: Every screen counts to midnight on the tablet's clock

- Jamie's test: all four TVs went off, but the main TV was a second behind. Each TV counted by its own clock, and the fix from yesterday only stepped in at 3 seconds off (the keepalive only gives whole seconds).
- The tablet now answers /hub/clock with its time to the millisecond. Each TV asks three times, allows half the round trip, keeps the best answer, and counts by the tablet's clock (the same clock the lights use). It asks when it starts, every 15 minutes, a minute before midnight, and on Test the midnight countdown. A difference under 0.06 s is left alone.
- A tablet without the update still works the old way (the keepalive).

## Dec 30 2026: Twelve smoke woods on the bar menu

- Jamie's new tins: mesquite, hickory, American oak, cherry, apple, pear, peach, orange, cinnamon, pecan, rosemary and beech (it was cherry, apple, pecan and oak).
- Each smokable drink gets the wood that suits it: mezcal, aged tequila and the Bloody Mary mesquite; anything with peach or pear in it peach or pear; coffee, caramel and dessert drinks pecan; spiced and cozy ones (Hot Toddy, eggnog) cinnamon; cider, honey and the Whiskey Sour apple; the Manhattan family cherry; the Negroni family and the Sidecar orange; the Old Fashioned, maple and bourbon hickory; rye, scotch, cognac and neat pours American oak; gin martinis rosemary; vodka martinis beech. Bright, fizzy, minty and frozen drinks, beer and wine still don't get smoked.
- Each wood has its own colored dot. The SMOKED TO ORDER key moved to its own line under the menu's rule, since twelve didn't fit beside THE MENU. The drink cards and section strips say the wood by name ("Try it smoked · american oak wood").

## Dec 30 2026: Bulls and Blackhawks cries; no more same-color stat bars

- Win screens: BULLS WIN! / SEE RED! and HAWKS WIN! / ONE GOAL! (they said their win line twice).
- Jamie: when both teams' colors are close (Bulls and Hawks, both red), the home team keeps its main color and the away team takes its second color. If that's close too, or too dark to see on the screen (the Bulls' black), the away team goes light gray. On Matchup Stats: the Tale of the Tape and team-stat bars, the header's color wash, the field / court / rink drawings and the basketball and hockey panels.

## Dec 30 2026: Matchup Stats goes through the Playoff matchups while the bracket is up

- Jamie: when the matchup screen shows the CFP bracket, Matchup Stats should rotate quickly through the bracket's games. Before, it said there was no game.
- Now, while the bracket is up, Matchup Stats shows each Playoff game still to play for 8 seconds, in order of kickoff: the teams, records, kickoff time and channel, and its TALE OF THE TAPE. A game that just finished comes first, with its GAME CENTER. The bar lists every matchup (MIA · UTAH, IOWA · ND, BYU · UGA, TEX · WAKE) with the current one lit, and a bar fills until the next. Up to 6 games.
- Each game's stats are kept for 5 minutes (30 seconds while it's on), so going round doesn't ask ESPN again every 8 seconds.
- (The NFL and NBA brackets are on the main ticker, not the matchup screen, so this is the Playoff bracket for now.)

## Dec 30 2026: Every saved team's touchdown mascot checked

- Jamie: check every team against its real mascot. All 32 NFL and 134 college teams in the colors list were run through the touchdown picker.
- A bug: a Dec 23 note had swallowed two lines, so South Carolina and Jacksonville State (Gamecocks) got a helmet instead of the gamecock. Fixed.
- Changed: Texas A&M from a steer (that's Texas's Bevo; A&M's is Reveille, a collie) to its logo. Utah State from a steer to a bull (Big Blue). New Mexico State from a steer to a cowboy (Pistol Pete). James Madison from a monarch to a bulldog (the Duke Dog). Middle Tennessee from a cavalry rider (their retired Blue Raider) to a horse (Lightning). Ole Miss and UNLV from a Civil War-era "rebel" (Colonel Reb and Hey Reb are both retired) to their logos. Arkansas from an African warthog to its logo (the razorback itself). The 49ers from a helmet to a gold miner (Sourdough Sam).
- Jamie's picks: Alabama from a wave to its logo (no elephant picture for Big Al). Texas Tech from Middle Tennessee's cavalry rider to its logo (Jamie's Raider Red picture goes on the tablet).
- Left as they are: Navy's midshipman (Bill the Goat has no picture), Tulane's wave, Iowa State's cyclone, the Wildcats' bobcat. A team with no picture keeps its helmet.

## Dec 30 2026: Penn State's touchdown animal is a mountain lion

- Jamie: a Nittany Lion is a mountain lion, not an African lion. Penn State touchdowns now use the mountain lion picture (the same one as the Cougars: BYU, Houston, Washington State). The Detroit Lions and other Lions teams keep the lion.

## Dec 30 2026: The bar screen's live-game loop

- Jamie: with a game on, everything but the scores, the sign, the game and the menu is noise. Live, the loop is now: the scoreboard (20 s a page), the sign (10 s), ON NOW for the game that's on (15 s: its bowl, the score, the clock, the drink of the day, and your next game in the small spots underneath), the drinks of the day (15 s), then one page of the full menu (a different page each time round). No facts, race or full "next up" board while a game is on.
- The ON NOW page works for any game the bar is on, not just yours (CARDINALS at TIGERS, away at home).
- (The Auburn game hadn't counted as "a game on" at all: the scoreboard skipped it, see below, so the bar ran its full loop.)

## Dec 30 2026: Every bowl game on the bar's scoreboard

- Jamie: the drink of the day was the Auburn Mint Julep (the Gator Bowl, live), but the scoreboard skipped Auburn and showed Miami's Fiesta Bowl tonight. The scoreboard listed a college game only if both teams were ranked or it was a Playoff or New Year's Six bowl; the drink goes by any football that's on.
- Now every bowl game counts for the scoreboard, and the drink of the day's game is always on it.

## Dec 29 2026: College football win screens with each program's cry

- Jamie: the same as the NFL for the big college programs. 73 of them (WIN_CHANT_CFB in index.html, by ESPN's full team name): every SEC and Big Ten team, most of the ACC and Big 12, Notre Dame, Army, Navy, Washington State, Oregon State, Tulane, Marshall. A few: Mississippi State HAIL STATE!, Alabama ROLL TIDE!, Auburn WAR EAGLE!, LSU GEAUX TIGERS!, Ole Miss HOTTY TODDY!, Texas A&M GIG 'EM!, Ohio State O-H! I-O!, Michigan GO BLUE!, Penn State WE ARE! PENN STATE!, Oklahoma BOOMER SOONER!, Texas HOOK 'EM HORNS!, Kansas ROCK CHALK JAYHAWK!, Miami IT'S ALL ABOUT THE U!
- New: a college win screen for the winner of every bowl and Playoff game (they already have big screens), and for your college teams winning their game day. Never for a team that just beat USC or Wisconsin. USC and Wisconsin keep their own celebrations (FIGHT ON!, ON, WISCONSIN!).
- College teams go by their nickname: BULLDOGS WIN! / HAIL STATE!, CRIMSON TIDE WINS!. A program not on the list gets the win line and no second line.
- Win-screen words leave a little more room at the edges (CRIMSON TIDE WIN! touched them).

## Dec 29 2026: Each NFL team's rallying cry on its win screen

- Jamie: the Bears' win screen said BEARS WIN! twice. It now says BEARS WIN! / BEAR DOWN!, like the Spurs' GO SPURS GO!.
- Every NFL team that wins a big game (prime time, a holiday game, the playoffs) gets its own second line, from WIN_CHANT in index.html:
  - Cardinals RISE UP, RED SEA! · Falcons RISE UP! · Ravens RAVENS FLOCK! · Bills BILLS MAFIA! · Panthers KEEP POUNDING! · Bengals WHO DEY! · Browns HERE WE GO, BROWNIES!
  - Cowboys HOW 'BOUT THEM COWBOYS! · Broncos BRONCOS COUNTRY, LET'S RIDE! · Lions ONE PRIDE! · Packers GO PACK GO! · Texans WE ARE TEXANS! · Colts FOR THE SHOE!
  - Jaguars DUUUVAL! · Chiefs CHIEFS KINGDOM! · Raiders JUST WIN, BABY! · Chargers BOLT UP! · Rams WHOSE HOUSE? RAMS HOUSE! · Dolphins FINS UP! · Vikings SKOL!
  - Patriots GO PATS! · Saints WHO DAT! · Giants GO BIG BLUE! · Jets J-E-T-S! JETS! JETS! JETS! · Eagles FLY, EAGLES, FLY! · Steelers HERE WE GO, STEELERS!
  - 49ers FAITHFUL TO THE BAY! · Seahawks GO HAWKS! · Buccaneers FIRE THE CANNONS! · Titans TITAN UP! · Commanders HAIL TO THE COMMANDERS!

## Dec 29 2026: The midnight countdown on Matchup Stats

- Jamie's test: the countdown played on every TV but Matchup Stats. That screen hides everything on the page but its own parts, and the countdown wasn't on its list. Now it is.
- The countdown now sits above game mode's cover too (it was under it).
- A TV whose clock is off by more than 3 seconds counts by the tablet's clock instead (from the tablet's keepalive every 25 s), so every screen hits midnight together.

## Dec 29 2026: The midnight countdown (New Year's Eve)

- At 11:59:50 PM on Dec 31, every screen (the main ticker, Matchup Stats, the matchup screen and the bar screen) shows a big gold 10-to-1 with ten dots filling in under it, "COUNTDOWN TO 2027" above.
- At midnight: a white flash, then HAPPY NEW YEAR and a big gold 2027, with gold, white and lavender fireworks across the whole screen for about 13 seconds. It fades out at 15 seconds and the screen goes back to what was on. It plays once, over anything, a live game or game mode included.
- It skips a TV in movie night, and every screen in away hours. The screens go by their own clocks, so they count together.
- The lights count with it: ten gold beats getting brighter, a white pop at midnight, a gold, white and lavender sparkle (each bulb its own color), then a long gold glow (about 25 seconds). They skip it like any show when they're off or on hold, or in movie night or game mode. A show still running at 11:59:50 makes them skip it rather than count late. `nye_lights: false` in lights.json turns the lights' part off.
- Test it: the remote's Setup has a small **Test the midnight countdown** button under Test flash. Every screen and the lights start together 3 seconds after the tap. `?nyetest=1` on a page plays it there alone.
- A TV's 6-hourly fresh start waits until the countdown is over.

## Dec 29 2026: Your own touchdown pictures (the Oregon Duck)
- Jamie asked why Oregon gets a helmet, not the Duck. The run's animals are photos of real animals, never a team's mascot character, and there was no duck on the list. He has the Duck logo, so now any team can have a picture of yours.
- **From the phone remote** (the alerts sheet, under the Bears video): Touchdown pictures. Pick College or NFL, type the team's letters (ORE), say which way the picture faces, send. It's kept on the lights tablet only (media/ncaaf-ORE-td.png, or -td-l.png if it faces left), never in the public repo, like the Bears video. One picture per team; a new one replaces it. TEST IT runs that team's touchdown on every screen.
- **On the TVs:** that team's touchdown run carries your picture across in place of its animal or helmet, turned to face the way it's going (the run comes back the other way too). It also leaps up in the scoring package and jumps up in both corners of the win celebration, each facing in. A picture with a see-through background works best.
- Needs the tablet update (the tablet takes pictures now); remote BUILD 2026-12-29b.

## Dec 29 2026: Matchup Stats: team-stat numbers no longer cut off
- Jamie's photo of the Bulls-Hawks game: in the new GAME CENTER, numbers like "30-65 42%" were cut off. The stats there sit in a narrower column, but each number was still held to 15% of its width. They now take the room they need (the narrow-screen layout too). TV only: REFRESH TVs.

## Dec 29 2026: Matchup Stats page cleaned up: the field / court / rink, no photos during play
- Jamie: the stats page is busy, and some of it is noise you can't watch. After mockups he picked: the field view on the stats page too (the matchup screen stays as it is), and photos only before and after the game and at halftime / intermissions.
- **While the game is on**, GAME CENTER is the matchup screen's own drawing, big on the left: the field with the drive, line to gain and last play's path (football), the court with the shots (basketball), the rink with this period's shots (hockey). The last play sits under it with a tag (+3, MISS, SAVE, GOAL...). On the right: five key team stats and each team's top two.
- **No photos during play:** no GAME CENTER photo, no IN PICTURES page, no picture by each scoring play. At the breaks (before, halftime, intermissions, after) GAME CENTER goes back to its photo version, IN PICTURES comes back after SCORING, and the scoring plays get their pictures again.
- If a game's plays haven't loaded yet, GAME CENTER shows the stats version without a photo. The NEW HIGHLIGHT corner card is unchanged. TV only: REFRESH TVs.

## Dec 29 2026: Movie night and game mode on just some TVs; a game you send beats the sign
- Jamie: playing the PS5 in game mode, he sometimes watches something on one of the other TVs, and wants the matchup screen on that game while the rest stay on game night.
- **Which TVs:** the Game mode panel and the Lights panel on the remote have "Movie night & game mode go to": All TVs, or any of Main ticker, Matchup Stats, Matchup. The TVs left out keep their usual pages. Changing it while one is on changes it right away (new tablet message "mscreens"). The Lights line says which ("Game mode: neon · matchup only"). Kept on the phone. (Not a chip in the Lights row: that row is full on a phone.)
- **A game you send beats the sign:** tap a game, pick Matchup (or any TV), and that screen shows the game over the GAME NIGHT / movie sign until its hold ends or Back to normal. Before, the matchup screen only came off the sign for live games it already covered.
- Needs the tablet update; remote BUILD 2026-12-29a.

## Dec 28 2026: Basketball matchup: team stats and quarter scores fixed
- Jamie's photos of the Suns game and the Kings-Canucks game on the matchup screen: the right-hand column (basketball TEAM STATS, hockey SHOT ATTEMPTS) was piled on top of itself in one line, and the quarter / period scores showed dashes.
- Team stats: the Bubble Watch page (Dec 27) used the same style names (.bbr, .bbc, .bbh, .bbl) as the basketball panel's columns, and its .bbr rule squeezed the panel's right column into one short row. Bubble Watch has its own names now (.bub…). A check of the other recent pages found no other clashes.
- Quarter scores: when ESPN's scoreboard leaves out quarters, the table now takes them from the game's own summary (which the screen already downloads), on the basketball line score and the matchup table.
- TV only: REFRESH TVs.

## Dec 28 2026: No play symbol on highlight pictures
- Jamie asked why "random pop-ups" showed up when video is off. They're the NEW HIGHLIGHT corner card: a new ESPN clip's still and headline for 20 seconds, nothing plays (video highlights have been paused since Nov 8). Its ▶ symbol made it look like a video about to start. Jamie picked: keep the card, drop the ▶.
- The ▶ is gone from the corner card and from the clip stills on the IN PICTURES page. TV only: REFRESH TVs.

## Dec 28 2026: Game Center photos show the whole picture
- Jamie: the photos on the Matchup Stats screen's Game Center page cut off the top or bottom of people's heads. The photo frame there is about 3.6 times wider than it is tall, and ESPN's photos and video stills are 16:9, so filling the frame cut away about half of every picture.
- Now the whole picture shows, centered, with a dimmed, blurred copy of it filling the sides. The caption stays along the bottom. The IN PICTURES page already showed whole pictures. TV only: REFRESH TVs.

## Dec 28 2026: The tablet finds a light or screen that moved
- On Dec 28 the Orbi handed out new addresses: three bar lights, the matchup Samsung and two Chromecasts moved, and it took `find`, `swap` and `screens add` by hand to point the tablet at them again. Now it looks for them itself.
- While each device answers, the tablet learns what it is, separate from its address: the lights and the bar switch by hardware address, the Chromecasts by serial number (lights.json "device_ids"; the Samsung's was already kept).
- If a light or the bar switch stays quiet for 5 minutes, the tablet asks every Kasa device on the network who it is (at most every 10 minutes; every 30 in away hours) and uses the new address. The light keeps its spot (TV or bar) and its place left to right. One that isn't on the network at all is reported in the log ("unplugged, or switched off at the wall?"), not guessed at.
- If a Chromecast isn't reachable, the tablet checks the network for it by serial number (at most every 10 minutes). If it can't be found, which is what happens after a restart (Wireless debugging is off), the log says to run `screens fix <name> <port>`.
- If the Samsung doesn't answer at its address on Open / Close the bar, the tablet looks for it by its hardware address, including right after waking it.
- `swap` now carries a light's place left to right too (Dec 28's swaps left the old order behind, so the sweeps ran out of order until `order` was run again).
- Each move is logged as "moved from X to Y". The Orbi reservations stay the first line of defense; this is the backup. Needs the tablet update.

## Dec 27 2026: Bar board: football takes the small spots first
- On the bar board, the two small spots under NEXT UP now go to your football games (Bears, Eagles, USC, Wisconsin) in the next 8 days before any basketball or hockey game, even when a Bulls or Spurs game is sooner. They're still shown in date order. With no football in the next 8 days (after the bowls and the Super Bowl), the soonest games fill them as before. The big spot is unchanged.

## Dec 27 2026: Team light colors from your Kasa list
- The lights now use your color list (data/kasa-colors.json) for all 32 NFL teams and all 134 FBS schools: your hue and saturation, at full strength, so navy, dark green and purple come out deep instead of pale.
- Black is skipped (a bulb can't show it, and the list turns #101820 into a blue). A second shade of the same color (the Cowboys' two blues, the Titans' blues) gives way to the team's next color. Silver only shows where it's really the team's color. Burgundy and maroon (Commanders, Texas A&M, Mississippi State) use your burgundy pick, #ff0080.
- Other leagues and any school not in the list keep the old colors. `test fight <team>` shows what a team will look like.

## Dec 27 2026: bar screen tidy-up (from Jamie's rehearsal photo)
- The DRESS REHEARSAL tag moved to the bottom-right corner (it covered the BEARS · LIVE label at the top right), and the Kwanzaa kinara is fainter on the bar screen (it sat over the drink cards with the faded bar name and mark). TV-only: REFRESH TVs.

## Dec 27 2026: burgundy, your pick
- `test fight nfl WSH`: Jamie said the wine-red (#ff0038) was still a little bright red. The default moves further toward wine (#ff0060), and he can pick the shade on the real bulbs: `python fancave_lights.py test color ff0048 ff0060 ff0080` shows each on every light for 6 seconds (A, B, C), then `python fancave_lights.py burgundy <the one he likes>` saves it (lights.json "burgundy"; the running lights pick it up within a minute). Used for every burgundy / maroon team (Commanders, and any dark red ESPN gives). Needs the tablet update.

## Dec 27 2026: test fight finds the Commanders (WSH)
- Jamie's `test fight nfl WAS` played orange and white, no red: ESPN's letters for Washington are WSH, so the test found no team and quietly used its standard orange and white. The new wine-red (#ff0038) was never on the bulbs. Now the test accepts the usual other spellings (WAS, JAC, LAR, GNB, KAN...), prints the two colors it's using, and says so when it can't find the team. Games always used ESPN's own team, so the real colors were never affected. Movie night's gold levels: perfect (Jamie). Needs the tablet update.

## Dec 27 2026: screens fix restarts a stuck adb by itself
- Jamie's bar Chromecast fix: `screens fix bar 36199` timed out until `adb kill-server`; then `screens fix bar 44011` said "FIXED: port 5555 open again". Now when the connect times out, `screens fix <name> <port>` restarts adb and tries again on its own, so after a Chromecast restart it's still just: Wireless debugging On, `screens fix <name> <port on screen>`, Wireless debugging back to Disabled.

## Dec 27 2026: Chromecast after a restart: one short command (the automatic search is off)
- Jamie's test (bar Chromecast unplugged and back): "open ports none (66 s)". A restarted Chromecast turns Wireless debugging off, so there's no port for the tablet to find, and the search cost a minute each time (it would have repeated every 10 minutes all night for a Chromecast that's off). The automatic search is now off (lights.json "auto_reopen": true brings it back). After a restart: on that Chromecast, Settings > System > Developer options > Wireless debugging: On, then on the tablet `python fancave_lights.py screens fix bar <the port shown under IP address & Port>` (main / stats / bar). It connects, reopens 5555 and checks it; Wireless debugging can go back off after. `screens fix` alone says which Chromecast needs it.

## Dec 27 2026: Chromecast self-reconnect without mDNS
- Jamie's `screens fix` showed "adb: mdns is not supported by this version of adb": Termux's adb can't search the network, so the Dec 26 self-reconnect couldn't find a restarted Chromecast's wireless-debugging port. Now, when mDNS isn't there, the tablet knocks on the ports that Chromecast could be using (30000-50000, only that one device, a few seconds), tries adb on the ones that answer, and reopens 5555 as before. Log: "open ports [...] (n s)" then "reopened port 5555 (found it on ...)". Same triggers (the TV check at most every 10 minutes per Chromecast, Open the bar, `screens fix`). Needs the tablet update; to test, restart one Chromecast and run `python fancave_lights.py screens fix`.

## Dec 27 2026: a soft amber pulse for the other team in your red zone, and a tidier remote
- Lights (Jamie's #4): in your teams' games, when the other team gets inside your 20, the TV string lights pulse a soft amber (the bar lights already wear that team's colors) and go back to your glow when the drive ends. Log: "... inside your 20, bar lights their colors, TV lights a soft amber pulse". lights.json "opp_pulse": false goes back to steady. Needs the tablet update.
- Remote (Jamie's #1): Now showing, Quick and Red zone fold to one line like the TVs card. Tap a heading to open or close it (each remembers). A folded line still says what matters: Now showing counts the screens and shows a held game in gold and screens not answering in red (a TV watching YouTube TV doesn't count as not answering); Red zone shows its setting (Auto, Football, NBA crunch time...). Refresh TVs and the ask-again arrow stay on the Now showing line. Build 2026-12-27e (REFRESH TVs, then reopen the remote).

## Dec 27 2026: Kwanzaa, the kinara instead of falling candles
- Jamie: no more falling candles. Through Kwanzaa (Dec 26 to Jan 1) every screen has the kinara faint in the background, with that night's candles lit (the main ticker behind its pages, the matchup screen, Matchup Stats, the bar screen). On the Sunday, Monday and Thursday night football screens it sits across the lower half of the faint night-game badge, and the page-wide one steps aside there. Approved from a mockup. TV-only: REFRESH TVs.

## Dec 27 2026: the red zone pulses in any game the lights follow
- Jamie (Jaguars at Cowboys, Sunday night): a game the lights follow that isn't one of his (prime time, a premier game, one held with the remote) now makes the TV string lights pulse in the colors of the team inside the 20 (its jerseys: tonight's Cowboys at home in white, so white and navy) for as long as it's there, then back to the leader's glow. The bar lights still brighten in that team's colors. Your own teams are unchanged (the faint red pulse on your drive, steady on the other team's). Log: "red zone, TV lights pulse in the colors of the team inside the 20". lights.json "rz_watch_pulse": false goes back to the old way. Needs the tablet update.

## Dec 27 2026: hockey GOAL! is a whole goal now
- Jamie: "it only looks like half a goal": the puck slid across a dark screen to a small net at the far right edge, and the goal light's two beams left half the screen dark at a time. Now the net is front and center (bigger, posts, crossbar and goal line), the puck slides into the middle of it, the net shakes and the screen flashes in the team's color as it goes in, then GOAL! slams in with four beams sweeping the whole screen. TV-only: REFRESH TVs.

## Dec 27 2026: the 2005 replay (while MLB is locked out)
- MLB locked out its players on Dec 2; Opening Day (Mar 24) is in doubt. Until real games are played, the White Sox's 2005 World Series season plays again, day by day, on the same weekday: 2005 + 8,036 days, so Opening Night (Sun Apr 3, 2005) is Sun Apr 4, 2027 and the clincher (Wed Oct 26, 2005, Game 4 in Houston, 1-0) is Wed Oct 27, 2027.
- Every game of that 2005 day goes into the MLB list as if live: it starts at its 2005 first-pitch time (Central) and fills in half-inning by half-inning over its real length, then goes final (last night's finals stay until noon). The MLB tab reads MLB 2005; its standings pages are the 2005 AL and NL standings as of that morning, plus a league leaders page (HR, average, RBI, wins, ERA, saves; the White Sox's top hitters along the bottom). Postseason games carry "2005 ALDS / ALCS / World Series".
- The Samsung (matchup screen) shows the replayed Sox game when no football or other live game is on: the score, the inning, the line score filling in, the starters (at the final: W / L / S and the crowd). The bar's scoreboard has the same games. The lights play the White Sox win show when a replayed Sox game ends in a win, twice for the World Series clincher.
- It stops for good once real 2027 MLB games are played (a live or final game from Mar 20 on), on every screen and the tablet. `?replay=0` on a TV link, or "replay": false in lights.json, turns it off. `?replay=2005-10-26` previews any 2005 date now.
- Data: data/replay2005/ (199 days, 2,461 games), built once by tools/replay2005/build.py from Retrosheet's 2005 play-by-play with the Chadwick tools; checked against the record (White Sox 99-63, Konerko 40 HR / 100 RBI, Game 4 Garcia W, Jenks S). The information used here was obtained free of charge from and is copyrighted by Retrosheet. Interested parties may contact Retrosheet at www.retrosheet.org (shown on the standings and leaders pages).

## Dec 27 2026: Black History Month, a pioneer a day (February)
- data/bhm.json: 28 facts for February 2027, one a day, each about a Black athlete or sports pioneer, written by hand in our own words: Jackie Robinson, Jesse Owens, Wilma Rudolph, Tony Dungy and Lovie Smith (Feb 4: Super Bowl XLI, 20 years to the day), Willie O'Ree, Bill Russell, Fritz Pollard, Kenny Washington, Althea Gibson, Arthur Ashe, Jack Johnson, Joe Louis, Major Taylor, Doug Williams (Feb 14, Super Bowl Sunday), Earl Lloyd, Ernie Davis, Michael Jordan (Feb 17, his birthday), Wendell Scott, Rube Foster, Minnie Minoso, Larry Doby, Frank Robinson, Walter Payton, Vonetta Flowers, Serena Williams, Mike Garrett, Ron Dayne, Satchel Paige. Several tie to Jamie's teams (Bears, White Sox, Bulls, USC, Wisconsin).
- Main ticker: a BLACK HISTORY MONTH page with the day's fact once a loop through February (`?bhm=0` off). Bar screen: the day's fact leads FUN FACTS. TV-only.

## Dec 27 2026: Bubble Watch (ready for Feb 15)
- Main ticker, college basketball: a BUBBLE WATCH page after the college hoops scores from Feb 15 (the day after the Super Bowl; football leads until then) to Selection Sunday, Mar 14 2027: Wisconsin's outlook up top (in / on the bubble / out, a seed, a one-line note, tonight's game), then LAST IN, FIRST OUT and NEXT OUT with each team's record and tonight's game (live score in red, time, or W/L final). Jan 25 to Feb 14: just Wisconsin's outlook, and only on days with no football. 76-team field (the first year of it). Hides itself if the data is more than 8 days old. `?bubble=0` off.
- data/bubble.json: the bubble, researched by hand from published bracketology (team names and positions only), by a new scheduled task "Bubble Watch update" on Mondays and Thursdays (Jan 25 to Mar 11) and the morning of Selection Sunday. Empty until then.
- Remote: a gold BUBBLE tag on college hoops games with a bubble team in them (build 2026-12-27d).

## Dec 27 2026: a TV on YouTube TV isn't "offline"
- The remote said Matchup Stats had been offline for hours while THE TVS card showed its Chromecast on YouTube TV. Now a screen whose Chromecast is watching another app (or asleep, or on the home screen) shows that instead: "Watching YouTube TV (the ticker waits)" in Now showing, and grey (not red) in the health list, even during your team's game. A screen that's silent while its Chromecast is on the ticker app (or can't be reached) still shows as before. Needs the tablet update (health list) and REFRESH TVs (remote build 2026-12-27c).

## Dec 27 2026: football leads the bar's drinks
- Bar screen (Jamie: "if football is on, it leads everything"): the drink of the day, the second drink card and the drink pages' colors now follow football first: (1) one of your football teams live; (2) any other football game live: the best one (your fantasy starters, matters for the Bears, good teams, ranked/bowl/playoff, prime time, close late games up, blowouts down; it sticks unless another is clearly better); (3) your football team playing later today (game day all day); (4) football kicking off within 3 hours: the best of the next kickoffs; (5) your football team's game that just ended (90 minutes). Only with no football on (or the seasons over) do the Bulls, Spurs, Blackhawks and White Sox lead.
- A football game that isn't yours: the home city's drink leads ("STEELERS Sazerac · Pittsburgh: rye whiskey and a beer back. For Panthers at Steelers, on now."), the second card is THE VISITORS ("PANTHERS Old Fashioned · For the Panthers side of the room"), and the pages wear the home team's color. The remote's own pick of the drink of the day still wins. TV-only: REFRESH TVs.

## Dec 27 2026: live fantasy points on the matchup screen
- data/fantasy.json now also has Jamie's league scoring (full PPR: 25 passing yards a point, 4 per passing TD, -1 per interception, 10 rushing/receiving yards a point, 6 per TD, 1 per catch, -1 per fumble lost; kickers 3/4/5 by field goal distance, 1 per extra point; defense 1 per sack, 2 per interception or fumble recovery, 6 per TD, 10/7/4/1/0/-1/-4 by points allowed).
- Matchup screen (the Samsung), NFL games live or final: under each team's timeouts, FANTASY and his starters on that team with their points so far ("Warren 4.3"), worked out from the game's box score (kickers from the scoring plays' field goal distances; a defense from sacks, interceptions, the other team's lost fumbles, return/defensive TDs and the other team's score). Not counted: two-point conversions, safeties and blocked kicks, so Yahoo stays the official number. Checked against Yahoo's own lines (Herbert 47 pass + 3 rush yds = 2.18; Browns D 1 sack + 7 allowed = 5.0) and a test game. `?fantasy=0` off. TV-only: REFRESH TVs.

## Dec 27 2026: fantasy players in the what-to-watch ranking
- data/fantasy.json: Jamie's fantasy lineup for the week (players, positions, NFL teams, starter or bench; nothing about the league). Week 16: Herbert, Warren, Walker, Higgins, Lamb, Tremble, Moore, Reichard, Browns D/ST; bench Downs, Kincaid. It stops counting after "until" (Monday night).
- The remote's NFL ranking adds a bump for games with his players (+14 a starter, +7 kicker or defense, +3 a bench player, up to +40) and leads the reason with them ("fantasy: Warren, Tremble · one score, 4th quarter"). A blowout with his QB in it still says so ("fantasy: Herbert · blowout"). Remote build 2026-12-27b.

## Dec 27 2026: what to watch (65" vs the Vizios)
- Remote > Today's games > NFL: this window's games are ranked for Jamie's setup (one game on the 65", YouTube TV / Sunday Ticket multiview boxes on the two Vizios; the Samsung stays the red zone screen). #1 gets a gold "65″ TV" tag, the rest "VIZIO 2", "VIZIO 3"... in order, with a short reason under the teams ("one score, 4th quarter", "matters for the Bears", "two good teams", "3-pt spread", "blowout").
- Before kickoff: both teams' records, how close the spread is, and whether the game matters for the Bears (from the main ticker's rooting guide). Live: overtime and close 4th quarters jump up, blowouts drop, the pregame spread stops counting. The window is the games on now plus any starting within 30 minutes (before the first kickoff: the next window). A Bears or Eagles game is always the 65". The 65" pick only moves when another game is clearly better, so it doesn't bounce around. No new rows: tags on the existing game rows, NFL list sorted by rank. Remote build 2026-12-27a (REFRESH TVs, then reopen the remote).

## Dec 27 2026: away hours (weekdays 1 AM to 6 PM)
- Jamie is asleep or at work weekdays 1 AM to 6 PM, so the tablet takes it easy then: scores every 5 minutes instead of every minute (and instead of every 5 s for a big game nobody's watching), the Chromecast check every 5 minutes instead of 30 s, the idle light check hourly instead of every 15 minutes, and the TV pages (main, matchup, Stats, bar) refresh scores every 5 minutes instead of every 20-60 s.
- It steps aside on its own when Jamie's clearly around: anything from the phone remote (opening it counts) for 2 hours, a game held with the remote, movie night or game mode, one of his teams playing or starting within 45 minutes (checked on the slower 5-minute scores, so a pregame still gets its fade-in), or a Vizio playing something (YouTube TV...). Not on holidays that fall on a weekday: New Year's Day, Memorial Day, July 4, Labor Day, Thanksgiving and the Friday after, Christmas Eve, Christmas, New Year's Eve. Going back to normal refreshes the TVs right away.
- Log: "away hours: taking it easy..." / "away hours: back to normal (the remote was used)". lights.json: "away_hours": {"days": [0,1,2,3,4], "from": 1, "to": 18} to change it, or false to turn it off; "away_holidays": false to ignore the holiday list. Needs the tablet update; TVs pick it up with REFRESH TVs.

## Dec 26 2026: game mode finds every school (UCLA)
- Remote > Game mode > Another team > College didn't find UCLA. The search used one big ESPN college list, which can leave schools out, and dropped any school listed without a color. Now it merges that list with ESPN's FBS and FCS lists, keeps schools with no color (a neutral slate until picked colors exist), and matches the school, the full name, the short name, the abbreviation or the nickname ("UCLA", "Bruins"); exact matches first. Tested with a fake ESPN where UCLA is missing from the big list and has no color: found. Remote build 2026-12-26f (REFRESH TVs, then reopen the remote).

## Dec 26 2026: game mode keeps the matchup screen on live games
- In game mode, the matchup screen (the 24" Samsung) stays a matchup screen while any game it covers is live (its usual rotation, red zone and all), so nothing's missed; when nothing's live it shows the GAME NIGHT marquee, and it goes back and forth on its own (checked every 15 s). Still silent (no touchdown video or sound), and the lights stay in game mode. The other screens keep the marquee. The 5-minute kickoff countdown still shows over the marquee; a football kickoff no longer locks the screen to that one game for 4 hours (the live rule covers it, and other games that start later rotate in). Another sport's kickoff for one of your teams still switches to that game. `?gmlive=0` on the matchup link turns this off.
- Fixed: the `?game=` / `?movie=` preview links never drew the marquee (it ran before the marquee existed). TV-only: REFRESH TVs.

## Dec 26 2026: Chromecasts reopen themselves, a one-line TVs card, the playoff switch checked
- Chromecasts that restarted: Android 14 closes the port the tablet uses (5555) after a restart, which used to mean Wireless debugging, the port it shows, `adb connect`, `adb tcpip 5555` by hand. The Chromecast announces that port on the network, so now the tablet finds it, connects and reopens 5555 by itself: when the TV check (every 30 s) can't reach one (at most once every 10 minutes per Chromecast) and when Open the bar can't. Log: "TVs: Left Vizio: port 5555 closed; reopened port 5555 (found it on 46723)". By hand: `python fancave_lights.py screens fix`. Needs Wireless debugging left on and the pairing kept (both true now); if the tablet's adb can't search the network, or the pairing was lost, the log says so and the old steps still work.
- Remote: THE TVS card is one line ("TVs  Vizios YouTube TV · Bar Ticker · 1 marked", gold for watching, red if one can't be reached); tap it for the Auto/Ticker/Watching chips and the marked games. It remembers open or closed. Build 2026-12-26e.
- The end of the NFL season, checked: Week 18 is Jan 9-10 2027 and Wild Card weekend Jan 16-18 (not Jan 3-4 as noted earlier). Once ESPN's scores say postseason, the rooting guide, THE RACE, the playoff picture, standings, power rankings and stat leaders step aside and the PLAYOFF BRACKET takes over; the bar's THE RACE fades within 6 hours of the last rooting guide. New check tools/check/season.js (in run.sh): a mid-January clock with ESPN in the postseason, main ticker and matchup screen. The weekly crews task already covers playoff games (Thursday runs catch Week 18 crews on Jan 7 and Wild Card crews on Jan 14).

## Dec 26 2026: playoff dress rehearsal (and the bug it found)
- Remote > gear > DRESS REHEARSAL: the tablet plays a made-up Packers at Bears NFC Wild Card game for about 5 minutes. It goes into the tablet's own NFL scores (so the lights run their real code) and the tablet serves it at /hub/rehearsal (so every screen runs its real code); a red DRESS REHEARSAL tag sits in each screen's corner. The script: kickoff countdown, kickoff, a Bears drive into the red zone, a Bears touchdown, a Packers touchdown that's overturned on review, halftime ("2ND HALF: PACKERS RECEIVE"), a 4th-quarter red zone and touchdown, the win, then a CLINCHED-style "ON TO THE DIVISIONAL ROUND" banner. The matchup screen follows the game; the bar screen shows it on its scoreboard and plays the Bears touchdown celebration. Tap the button again to stop early.
- Fixed (found by the rehearsal): a score taken back on replay came back with the next score ("6-14" after the Packers' touchdown was overturned). The tablet kept the higher score forever (its Dec 15 "scores never go down" rule) and sent it on; now, like the screens, a lower score that's newer (ESPN's clock 45+ game seconds past) or lower for 4 minutes counts as taken back (log: "score taken back"). The screens also let go right away when a score comes in, and a later score only raises the side that actually went up.
- Tested end to end (the real tablet program with fake lights, the matchup screen, main ticker and bar screen in a test browser): every step fires, no script errors. Tablet update + REFRESH TVs; remote build 2026-12-26d.

## Dec 26 2026: CLINCHED moment
- When a game that just ended clinches a playoff spot, the division, the bye or home field for the Bears or Eagles (whichever game did it), or for a team in the game on the matchup screen, the main ticker and the matchup screen show a CLINCHED banner for 12 s in the team's colors ("CLINCHED · BEARS · NFC NORTH CHAMPIONS"). The lights celebrate: the win show for your teams, a short flash for others. Clinch levels come from ESPN's marks plus the clinching lines' worst-case math with today's finals; a clinch mark that appears later (not right after a game) doesn't fire, and the first look after a screen loads only records where everyone stands. ?clinch=0 off. Tablet update + REFRESH TVs.

## Dec 26 2026: pre-update checks (tools/check)
- `sh tools/check/run.sh` runs every check before an update goes out: the ES5 check on index.html and bar.html, the tablet program for ~25 s with fake lights and a fake live Bears game (tools/check/hub_smoke.py: fails if any job crashes, the web server or health report doesn't answer, or the lights get no commands), and every page loaded in a test browser (tools/check/screens.js: fails on any script error). With today's broken line put back, the hub check fails and names it. Nothing changes on the TVs or the tablet.

## Dec 26 2026: the tablet's jobs restart themselves
- Each of the tablet program's jobs (score checks, light shows, glow, the remote, TV checks...) now restarts itself if it crashes (after 15 s, then 30 s, up to 5 minutes), and the others keep running. Today one broken line in the remote's job stopped the lights and score checks for 16 minutes.
- The remote's health bar: Score checks turns red if the score loop hasn't run for 2 minutes; Tablet turns yellow for 30 minutes after a job restarts, with the error and its line. The log says "<job> stopped: ... starting it again in N s". Tablet update needed.

## Dec 26 2026: matchup screen: who gets the ball to start the 2nd half
- At halftime, and in the 3rd quarter until the kickoff, the row under the channel says "2ND HALF: PACKERS RECEIVE" (gold, with a football) in place of the weather / crew. It's the team that didn't have the ball first (from ESPN's drives), which is who receives in nearly every game. TV-only: REFRESH TVs.

## Dec 26 2026: matchup screen: who's calling the game
- Under the channel on the matchup screen, live football games now show the TV crew: play-by-play, then the analyst(s), and the referee when there's room ("Noah Eagle · Luke Kuechly · Ref Cheffers"). It trades the row with the weather line every 8 seconds (or has the row to itself indoors).
- ESPN doesn't list announcers, so they come from data/crews.json, hand-researched from the networks' published assignments (NFL weekly lists, ESPN's bowl crews). A weekly scheduled task (Thursdays) adds the next week's games. The referee is from ESPN's game summary. A game without a crew listed just shows the channel. ?crews=0 off. TV-only: REFRESH TVs.
- First list (Dec 26): NFL Week 16 from Saturday on, and ESPN/ABC bowls through Jan 2 (the CW bowls and CFP quarterfinals had no crews announced yet).

## Dec 26 2026: Jerseys: flip a game's jersey colors from the remote
- The possession lights follow the usual home-in-color / road-in-white rule, which some games break (Dec 26: the Vikings at home in their white Winter Warriors, Washington in burgundy). In the remote's game panel, a football game has a small ⇄ jerseys button under its title (Jamie: no new rows on the remote): tap it to swap (gold: swapped), tap again to put it back. Swapped lasts 12 hours. Tablet update needed; remote build 2026-12-26c.

## Dec 26 2026: lights: burgundy and maroon look like burgundy and maroon
- A bulb can't show a dark color, so team colors are brightened to full strength. Dark reds came out wrong that way: the Commanders' burgundy as a pale orange red, Texas A&M's and Mississippi State's maroon as fire-engine red. Dark reds (burgundy, maroon) now play as a deep wine-leaning crimson (ff0038). Brighter reds (Alabama, the Chiefs) are unchanged. Tablet update needed.

## Dec 26 2026: fix: a touchdown taken back stayed on the screens
- Minnesota-UCF showed 3-6 when the feed said 3-0. A score passed around by the tablet or another TV is held for 15 minutes, so a lagging copy of ESPN's feed can't take it back and set off the touchdown twice, but that also kept a touchdown overturned on replay (or wiped out by a penalty). Now a copy of the feed that's lower and newer than the score (its game clock 45+ seconds past where it was then), or lower for 4 minutes straight, takes it back on every copy, and another screen's old word on that score is ignored for 10 minutes. A real score after that still counts. All screens; TV-only: REFRESH TVs.

## Dec 26 2026: fix: the tablet's lights and scores stopped after the TVs update
- Adding the TV checks cut a word from the next line (`re.match` became `re`), so the remote listener crashed at start and took the lights, score checks and the TV checks down with it (the web server kept running, so the screens looked fine). Fixed; tablet update needed.

## Dec 26 2026: the TVs: what each screen is on, and the games you're watching
- Every 30 s the tablet asks each Chromecast (left Vizio, right Vizio, bar) which app is in front, over the same adb as Open the bar: its ticker page, watching (YouTube TV, ESPN, ...), the home screen, or asleep. The remote's new THE TVS card shows it, with Auto / Ticker / Watching to override a screen. The log notes each change.
- Open the bar leaves a Vizio that's playing something alone (Close the bar still turns everything off).
- In the remote's game panel, ON A TV: Big TV / Left Vizio / Right Vizio. While another game is live, the matchup screen passes the marked games over and shows the ones you aren't watching (a game sent to it from the remote still comes; when every live game is on a TV, it shows them). A Vizio that goes back to its ticker lets go of its game; marks end at the final or after 8 hours.
- Tablet update needed (the hub), plus REFRESH TVs (matchup screen). Remote build 2026-12-26a.

## Dec 26 2026: fix: red zone mode missed bowl games
- On bowl days the matchup screen had two copies of many bowl games: the bowl list's (from the all-college crawl, refreshed every ~2 minutes, without ESPN's down and distance) and the college slate the red zone checks every 20 s. It kept whichever it saw first, the bowl list's, so a team inside the 20 never showed: JMU at the goal line in the Fenway Bowl while the screen stayed on UVA-Northwestern. Now the copy with the live situation wins. Matchup and stats screens. TV-only: REFRESH TVs.

## Dec 26 2026: Kwanzaa: falling candles instead of loose flames
- During Kwanzaa (Dec 26-30) the screens' drifting decorations are lit candles in the kinara's colors (red, black, green), drifting down upright with a gentle sway instead of tumbling. The black ones have a light outline so they show on the dark screen. The twinkling stars and the kinara card are unchanged. TV-only: REFRESH TVs.

## Dec 25 2026: possession lights match the jersey each team is wearing
- Football: the team with the ball shows on the bar lights as its jersey today. Home team (colored jersey): its jersey color on the two outside lights, its other color (or white) in the middle; Bears at home: blue, orange, blue. Road team (white jersey): white, team color, white; Packers on the road: white, green, white. This also keeps two blue teams apart: one of them is always in white.
- Teams that wear white at home flip it (and their visitors wear color): the Cowboys and LSU to start; add more with "home_white": ["nfl:MIA"] in lights.json.
- It goes by the usual home-dark / road-white rule, not that day's actual uniform (ESPN doesn't say), so a color-rush or throwback game can be off. Other sports and the touchdown flash are unchanged.

## Dec 25 2026: touchdown lights back to a simple team-color flash
- Every touchdown the lights show now flashes all the bulbs together in the team's two colors, back and forth: 8 changes, 0.8 s apart (about 6 s). The Bears start on blue. The dance, fight-song and video-beat lights are off for touchdowns. They sent 19 to 37 changes in 10 to 15 s, many under 0.4 s apart (the Bears video's beat: 32 of 37), to every bulb. On a shaky Wi-Fi that's when bulbs fall behind and get benched.
- The Bears video and its song still play on the TVs; only the lights changed. The remote's Test video uses the same simple flash.
- `td_simple: false` in lights.json brings the dances back. Wins, game-winners and other shows are unchanged.

## Dec 25 2026: main ticker prime-time page: more cleanup
- Each team's panel shows only its leaders; the YARDS / PASS / RUSH / TURNOVERS rows (and shots / FG% etc. for other sports) are on the stats screen.
- The drive row keeps DOWN and BALL ON (START and PLAYS were often blank dashes).
- The box under the field rotates quarter scores and the latest scores only; head to head is off during the game (it still shows before kickoff).
- The matchup and stats screens are unchanged. TV-only: REFRESH TVs.

## Dec 25 2026: main ticker prime-time page: penalties removed
- The matchup and stats screens show penalties, so the main ticker's prime-time page drops the PENALTIES line under each team's stats, and the PENALTIES row in its halftime comparison. The matchup screen is unchanged. TV-only: REFRESH TVs.

## Dec 25 2026: fix: WHAT'S ON THE LINE showed nothing for Rams-Seahawks
- The card only showed a team whose "if the season ended today" seed changes with this one result. In a tight race one game often doesn't move it (Seattle 7th, the Rams 8th either way by the screen's tiebreak), so both were left off.
- Now a team that's in the race (ESPN's playoff odds between 1% and 99%) shows where it stands and its odds: "SEAHAWKS NOW #7 SEED ODDS 71%". A win/loss that does change the seed still shows WIN / LOSS (plus the odds). TV-only: REFRESH TVs.

## Dec 25 2026: WHAT'S ON THE LINE for any game on the matchup screen (late season)
- A game that isn't one of your teams' now shows WHAT'S ON THE LINE: for each team still alive whose win and loss land in different places, "SEAHAWKS  WIN #1 SEED  LOSS #6 SEED". If neither team has anything riding on it, there's no card.
- Only late in the season: the NFL's last 4 weeks (Weeks 15-18), and the last month of the NBA (from Mar 13), WNBA (from Aug 12) and MLB (from Aug 28) regular seasons.
- Your own teams keep the full WHAT'S AT STAKE card as before. TV-only: REFRESH TVs.

## Dec 25 2026: cold games on the matchup screen
- When an outdoor game feels like 32 degrees or colder (the temperature, or the wind chill when that's lower), the matchup screen gets:
  - frost growing in from the four corners, bigger the colder it is
  - icicles along the top edge that drip now and then
  - a FEELS LIKE badge (bottom left) with a thermometer, plus the real temperature and wind
  - frosty breath puffing from both helmets' face masks every few seconds
- Football and baseball, never domes. TV-only: REFRESH TVs.

## Dec 25 2026: fix: NFL timeouts showing one too many
- Packers at Bears, late 4th: the screens showed GB with 1 timeout left when it had 0. Two fixes:
  - A numbered NFL timeout ("Timeout #3 by GB") always counts. It's never taken for a TV break, even at the same clock as a punt, score or turnover.
  - In the NFL, the screens show the lower of the play-by-play count and ESPN's scoreboard.
- Both the score cards and the matchup screen use this count. TV-only: REFRESH TVs.

## Dec 25 2026: fix: the bar screen stuck on TOUCHDOWN BEARS
- The touchdown video comes from the tablet. With the tablet's Wi-Fi down, the video stalled, the 15-second timer cleared it, and the stalled video's failure then put up the TOUCHDOWN card with nothing to take it down. Now a failure after the celebration has ended is ignored, and the fallback card always leaves after 7 seconds. TV-only: REFRESH TVs.

## Dec 25 2026: THE ICEMAN
- A Bears touchdown in the 4th quarter or overtime that Caleb Williams threw or ran (his nickname: the Iceman, for his late comebacks) brings a big snowman in a navy Bears cap and orange scarf onto the matchup screen beside the touchdown package, "THE ICEMAN" under him: he slides up, takes a bow and melts. Any game, not just Christmas. TV-only: REFRESH TVs.

## Dec 25 2026: the elf takes every Christmas turnover
- Fumbles now get the mischievous elf too (he cartwheels in, scoops up the loose present, tongue out, hops off), in place of the snowman. TV-only: REFRESH TVs.

## Dec 25 2026: the mischievous elf takes Christmas interceptions
- On Christmas Eve and Christmas, an interception on the matchup field now brings out a mischievous elf (green elf outfit, pointy hat with a bell, striped stockings, curly shoes; an original drawing): he cartwheels in, catches the present, sticks his tongue out and hops off with it. Fumbles keep the sneaky snowman. TV-only: REFRESH TVs.

## Dec 25 2026: Matchup Stats in fewer pages
- During and after a game the stats screen now has two pages instead of five:
  - GAME CENTER: team stats beside each team's top three performers, with a game photo (the next one every 45 seconds).
  - SCORING: the line score, the scoring plays with their pictures, and the win probability chart.
- The IN PICTURES page is gone: its photos show on GAME CENTER and by the scoring plays.
- At halftime and after the final, THE TAPE and around-the-league follow. Before kickoff it's unchanged. `?statcore=0` brings back the old rotation. TV-only: REFRESH TVs.

## Dec 25 2026: the sneaky snowman steals the present on Christmas turnovers
- On Christmas Eve and Christmas, an interception or fumble on the matchup field brings out a sneaky snowman (red stocking cap, green scarf, carrot nose, stick arms): he slides in under the play, catches the thrown present (or scoops up the loose one), holds it over his head, glides off with it and melts away. Original drawing. The PRESENT STOLEN banner stays. TV-only: REFRESH TVs.

## Dec 25 2026: snow on the helmets when it's snowing at the game
- On the matchup screen, when a game's weather is snow or flurries (Open-Meteo's reading, or ESPN's own game weather), both helmets wear a snowcap drawn to the helmet pictures' outline (mirrored for the home helmet). A team logo (a school without a helmet picture) gets a small drift on top. Not for dome games. TV-only: REFRESH TVs.

## Dec 25 2026: a live game beats another game's pregame; the held game survives a restart
- 11:30 today: the Bears' pregame fade-in took the glow from the live Spurs game (the restart at 11:16 had forgotten the remote's hold, and football ranks first), and the bar lights fell back to a leftover green. Now a game being played always wins over another game's pregame, and the remote's held game is saved, so a restart mid-game keeps it. Tablet update.

## Dec 25 2026: the bar lights wear your team's colors in non-football games
- The bar lights follow "the team with the ball" in football. Basketball, hockey and baseball have none, so during the Spurs game they kept a leftover color (green) while the strip glowed Spurs. Now in those sports the bar lights wear your team's colors for the game (half the glow brightness), and go back to how they were at the final. Tablet update.

## Dec 25 2026: Christmas games: the ball is a present, a turnover turns it to coal
- On Christmas Eve and Christmas, the football in the big-play and turnover animations is a wrapped present (red box, gold ribbon and bow), and the little possession and field ball icons are tiny presents.
- On an interception or fumble, the present the defense takes turns into a lump of coal, and the banner says PRESENT STOLEN. All original drawings, no characters. TV-only: REFRESH TVs.

## Dec 25 2026: Open the bar always turns the lights on
- Opening the bar (remote, Alexa, the bar switch) now turns the lights back on even if they were switched off with the remote's Lights off, not only when Close turned them off. They come back the way they were before Lights off. Tablet update.
- Stars job: the extra QB is only added when the team's QB isn't already among its top six.

## Dec 25 2026: STAR MATCHUP: QB vs QB when both QBs are in their team's top three
- If each team's quarterback is among its three highest-rated players, the star matchup is QB vs QB (Jordan Love vs Caleb Williams, not Love vs Jeffery Simmons). Whether the card shows (marquee) still comes from each team's top star.
- The team's QB is always rated, even when missed games keep his season totals out of the team's top six.

## Dec 25 2026: lights hold on through blips; a Wi-Fi signal check
- From Jamie's log (Dec 24 evening): no Wi-Fi drop on the tablet. Two light problems:
  - The light strip (.101) timed out every 20-40 minutes.
  - Bar lights 1 and 3 (.52, .77) got a stale-session reply ("not a KLAP message ... 200 OK") in the same second.
  - Two misses in a row benched a light for 10 minutes, so a 2-second blip looked like a dead light.
- Now a stale reply gets one retry on a fresh connection right away (no log line if that works). A light is left out only after 3 misses in a row, and for 2 minutes, not 10.
- New: `python fancave_lights.py signal` prints each light's (and the bar switch's) Wi-Fi strength. Tablet update.

## Dec 24 2026: ON THE CALENDAR pulls the day's games from ESPN
- Christmas Eve NFL, NFL on Christmas and NBA on Christmas now load that date's whole slate from ESPN's scoreboard (every hour), so all five NBA Christmas games are there, yours first, then by start time. The lead game's own time shows. The games typed in the calendar are only a fallback until ESPN answers.
- The "then" line fits what it can and counts the rest ("THEN HEAT at CELTICS + 3 MORE"). TV-only: REFRESH TVs.

## Dec 24 2026: ON THE CALENDAR leads with the games
- A date with games now shows the matchup as the headline: both team logos and names big ("PACKERS at BEARS"), the other games that day under it ("THEN BILLS at BRONCOS · RAMS at SEAHAWKS"), and the countdown, time and channel along the bottom. The event name moves to a small gold line at the top.
- Playoff rounds use the real matchups from ESPN's bowl schedule once the teams are set, your team's game first, with that game's own date, time and bowl. Until then the card looks as before.
- Dates without games (the transfer portal, signing day) keep the big countdown. TV-only: REFRESH TVs.

## Dec 24 2026: boxing results added by hand
- data/fights.json holds results for cards TheSportsDB never posts one for. The ticker checks it every 10 minutes and shows the winner ("DOUMBE WINS · RD 6 (2:59)"), with the loser dimmed like any final.
- First entry: Cedric Doumbe over Jake Paul, round 6, Dubai, Dec 24 (Max Boxing, Bloody Elbow, Yahoo Sports). TV-only: REFRESH TVs.

## Dec 24 2026: fix: a boxing card no longer says UNDERWAY all night
- Boxing comes from TheSportsDB's free listings, which often post no result. A card past its start time used to say UNDERWAY until midnight (Paul vs Doumbe ended about 4:45 PM CT and still said UNDERWAY at 8 PM).
- Now a card with no result shows ENDED 6 hours after its listed start (WWE/AEW shows: 4 hours). A result, when posted, still shows as before.

## Dec 24 2026: Kwanzaa joins the holiday look
- Dec 26-30: Kwanzaa in red, black and green (the header strip, drifting flames, HAPPY KWANZAA by the clock). The greeting card shows a kinara with that night's candles lit, in the official order (black first, then left to right), and the day's principle: Umoja, Kujichagulia, Ujima, Ujamaa, Nia.
- Christmas Day's card adds "KWANZAA BEGINS TOMORROW". New Year's Eve and Day stay New Year's, with the Kwanzaa principle on the card (Kuumba, Imani).
- Preview: ?holiday=kwanzaa. TV-only: REFRESH TVs.

## Dec 24 2026: Game mode: kickoff alert on the matchup screen
- While Game mode is on, the matchup screen shows a banner over the marquee 5 minutes before a game starts: any of your teams in any sport, every NFL game, and every college football game.
  - It counts down (KICKOFF / TIP-OFF / PUCK DROP / FIRST PITCH IN 4:59) with both teams and their colors. Games starting at the same time share one banner, yours first, with the others listed as "ALSO …".
- When the banner first shows, the lights give one soft pulse in that team's color (tablet update), then go back to the Game mode vibe.
- At kickoff, only the matchup screen leaves Game mode and switches to the game; the other screens stay on the marquee. A REFRESH TVs keeps it on the game.

## Dec 24 2026: Weekly fun fact
- Spurs: Gregg Popovich won 1,390 regular-season games coaching the Spurs (170 playoff wins, 5 NBA titles, 29 seasons). Source: Basketball Reference.

## Dec 24 2026: the bar stays quiet while a game is on
- While a game is on, the bar screen only shows the drinks (specials and menu), then a quick 10-second look at the scores (same picks as before), then the logo page for 30 seconds, and repeats.
- No race, fun facts or bar board until the game ends. The touchdown celebration still plays.

## Dec 24 2026: eliminated teams drop out of every race
- Once a team is out of the playoffs (ESPN's eliminated flag, or for the NFL, seven conference teams already past what it can reach by winning out), it leaves every race:
  - Matchup screen: no WHAT'S AT STAKE card for its game (no more "win or lose: out").
  - Playoff picture: off the IN THE HUNT list.
  - Bar: THE RACE goes away if the Bears are out; the Bears/Eagles record fact drops its "if it ended today" row.
  - Main ticker: no clinch lines or this-week scenarios, and no rooting guide.

## Dec 23 2026: Two-color lights alternate in the order they hang

- Stanford's red and white came out white-red-red across three ceiling lights, because the colors alternated in the order of the tablet's list, not the room. New `python fancave_lights.py order`: each light blinks green in turn and you type its place, left to right (Enter skips one); it's kept as light_order. Two-color splits (a team's colors, game mode) then alternate across the room, so with three lights the middle one is the odd one (red-white-red).

## Dec 23 2026: Stanford's touchdown run is its own logo, not a cardinal bird

- Stanford's "Cardinal" is the color, not the bird, and its mark is the S with the redwood. A Stanford touchdown now sends Stanford's own logo (the S and the tree, from ESPN) leaping across, like the Chiefs' arrowhead, instead of the red bird. Louisville and Ball State (real Cardinals) keep the bird.

## Dec 23 2026: Highlight clips set aside (the touchdown video stays)

- The highlight test failed on the TVs ("the video wouldn't load"), and Jamie decided to drop video beyond the touchdown celebration. The test button, the tablet's ESPN clip pass-through (/hub/clip) and the on-TV test note are removed. The Bears touchdown video is unchanged. Remote build back to its own new number (2026-12-23c).

## Dec 23 2026: A Wi-Fi drop no longer benches every light for 10 minutes

- Twice that night the tablet's own Wi-Fi dropped for about a minute; every bulb failed at once, and each was left out of the shows for 10 minutes (only one light flashed for the touchdown test). Now when every light fails at the same moment, it's taken as the tablet's Wi-Fi, not the bulbs: they rest 30 seconds and come back as soon as the Wi-Fi does. A single bulb that keeps failing still rests 10 minutes.

## Dec 23 2026: A highlight test, through the tablet

- ESPN's highlight clips were retired in November (BrowseHere popped every video into its own player), but the Bears touchdown video now plays on every TV. That video comes from the tablet, the page's own address, muted. To see if that's the difference, the tablet can now pass an ESPN clip through itself (/hub/clip: only ESPN's video files, byte ranges passed along, nothing kept).
- New **TEST A HIGHLIGHT** button on the remote (next to the touchdown video's TEST IT): the main ticker and Matchup Stats each play the newest ESPN clip of a live or recent NFL / college football game that way, muted, full screen with a HIGHLIGHT bar, up to 30 seconds, then go back to normal. Each screen's line in the remote's list says what happened for 3 minutes (PLAYED, or FAILED and why).
- Remote build 2026-12-23b.

## Dec 23 2026: No half-cut rows in a game card's scoring list

- The scoring list under LAST PLAY showed its last row cut in half at the bottom of the card. A row that doesn't fit whole is now hidden (checked every second and whenever the card flips faces), so the card shows only complete rows; if none fit, the SCORING heading is hidden too.

## Dec 23 2026: Game mode

- New **Game mode** button on the remote, next to Movie night. Like movie night it's quiet: no light shows, glow or sounds for 4 hours (or until you turn it off), and the bar screen keeps doing its job.
- The lights go to a low glow in two colors that slowly trade places. Pick a vibe: **Sports** (the team you're playing as: one-tap recent teams, Bears first, or search any NFL team or college school, colors from ESPN's team lists; recent picks are kept on the phone), **Neon** (purple and cyan), **Stealth** (dim teal and khaki) or **Battle** (low amber-red). Switching vibes or teams while it's on just changes the colors.
- The main ticker, the matchup screen and Matchup Stats show a GAME NIGHT marquee led by the bar's own mark (from the tablet), in the vibe's or the team's colors (a dark team color is brightened so it reads, and the brighter one leads), with a small controller drawn for this (no console logos). Matchup Stats keeps THE BAR IS OPEN and what's pouring. `?game=neon|stealth|battle|sports` shows it for a look.
- Remote build 2026-12-23a.

## Dec 23 2026: The bar's board no longer says NO GAMES right after a refresh

- Right after a refresh, the board said "NO GAMES ON DECK, none of your teams play in the next three weeks" until your teams' schedules finished loading. Now the bar remembers the last list and shows it right away, and until it has something (or the schedules have loaded) the board page is skipped. It only says there are no games once it has actually checked.

## Dec 23 2026: Opening a Chromecast checks that BrowseHere is really in front

- The bar's Chromecast reported "page open" but its screen stayed black, and afterwards Google TV's home screen was in front. Opening now checks what's actually on screen a few seconds later; if it isn't BrowseHere, it wakes it and opens the page once more, and the log says what it found ("page open (checked)", "on the second try: ... was in front", or what's in front instead).

## Dec 23 2026: One Open / Close at a time

- "Close the bar" then "Open the bar" while the close was still going (it takes a minute or two, screen by screen) ran both at once, so screens went on, then off, then on again, and some came up blank. Now one runs at a time: a command that comes in meanwhile waits, and only the last one asked for runs after it.

## Dec 23 2026: The bar switch always opens / closes

- "Alexa, open the bar" switched the plug on but nothing opened: the tablet only opened the bar if it thought the bar was closed, and a restart had made it forget. Now Alexa or the Kasa app switching it on always opens the bar, off always closes it (the remote's own change to keep the plug in step is still ignored), and whether the bar is closed is kept across restarts.

## Dec 23 2026: Open and close the bar with Alexa (the bar switch)

- A spare Kasa plug can stand for the bar: `python fancave_lights.py barswitch "The Bar"` finds it on the Wi-Fi by its Kasa name and keeps it. Alexa already controls Kasa plugs, so "Alexa, turn on the bar" / "turn off the bar" (or a routine with any phrase) switches it, and the tablet (checking it every 3 seconds) runs Open the bar / Close the bar.
- The remote's buttons set the plug to match, so Alexa, the Kasa app and the remote always agree. Only a change counts: restarting the tablet never opens or closes anything.
- The switch is never treated as one of the lights (shows, glow, Lights off leave it alone). `barswitch` shows it, `barswitch off` removes it.

## Dec 22 2026: A new fun fact every week

- A weekly scheduled task researches one new history fact about a random one of Jamie's teams (Bears, Eagles, USC, Wisconsin football or basketball, Spurs, Bulls, White Sox, Blackhawks) by hand on the matching Sports Reference site and adds it to data/facts.json, with the date it was added and its source.
- The bar shows the newest facts first, and each fact credits its own source (Basketball Reference for the Bulls, and so on).

## Dec 22 2026: The fact pack (Bears and Eagles history) on the bar's FUN FACTS

- data/facts.json: 24 Bears and Eagles history facts (titles, the 1985 run, franchise leaders, best seasons, the Eagles' Super Bowls, the 1979 Bears-Eagles playoff game...), researched by hand on Pro Football Reference and written up as facts. Nothing in the ticker or on the TVs ever contacts their site: their rules don't allow tools built on data scraped from it, and they block automated traffic. Facts themselves can be reused, so the pack is refreshed by hand on request.
- The bar's FUN FACTS page now alternates: a live fact (record watch, Wemby, standings), then one from the pack, in order, with "Source: Pro Football Reference" at the bottom. Longer facts get a smaller headline.

## Dec 21 2026: THE RACE on the bar shows only games still to come

- It was listing Sunday's finished games under ROOT FOR. Now ROOT FOR is only games still to come or on now. Once all of the week's games that matter are played, the page shows HOW IT WENT instead: each one with the final score, "Went your way" / "Didn't go your way" and why it mattered. A game that ends between the ticker's check-ins drops off ROOT FOR right away.

## Dec 21 2026: The Samsung opens its browser, not Netflix

- My mistake: the list of browser app IDs had 3201907018807 in it, which is Netflix. That's why the Samsung kept opening Netflix (and why it came back 20 seconds later, when the tablet brought "the browser" back to the front). The list is now the built-in browser (org.tizen.browser) and Samsung Internet (3202010022079); Netflix is never kept as the browser, and a tablet that already kept it forgets it.

## Dec 21 2026: The Samsung keeps the browser in front after waking

- About 20 seconds after it wakes, the M5 monitor started Netflix over the matchup page. For the first minute after waking, the tablet now brings the browser back to the front at 25, 45 and 65 seconds (the same page, no reload).
- Open the bar does the Samsung last, so that minute doesn't hold up the bar screen.

## Dec 21 2026: The Samsung opens its browser on the matchup page

- It woke up on Netflix: the old launch call isn't taken by the M5 monitor. Open the bar now finds the browser in the Samsung's own app list (kept as samsung_browser in lights.json), opens it over the paired connection and hands it the matchup link.
- The warning about the Samsung's own certificate no longer prints when it opens.
- Asking the Samsung for its app list gives up after 12 seconds (it hung on the M5 monitor), and the browser it accepts is kept, so it isn't asked again.
- New `screens apps matchup` (lists its apps) and `screens browser matchup <appId>` (picks the browser by hand) in case it finds the wrong one.

## Dec 21 2026: Team reds show as real red on the lights

- The Chiefs' red came out pinkish on the light strip: an LED's blue is so strong that the bit of blue in a team red reads as pink. Reds (the Chiefs, Bulls, Patriots' red, Alabama's crimson...) now go to pure red, and strong colors to full strength so less white gets in. Whites and softer colors are unchanged.

## Dec 21 2026: Samsung pairing that sticks

- New `python fancave_lights.py screens pair matchup`: waits up to 60 seconds for Allow on the Samsung and keeps the key it hands back on the tablet (samsung-token.txt), so it stops asking.
- Turning the Samsung off now waits 30 seconds for Allow (was 10), and falls back to its plain port (8001) if the secure one won't connect. Errors print what went wrong.

## Dec 21 2026: Open the bar also asks each Chromecast's TV to turn on

- After waking a Chromecast, the tablet sends it CEC "one touch play", so a TV that stayed off when the Chromecast woke turns on and switches to it.

## Dec 21 2026: Open the bar / Close the bar
- Two buttons at the top of the remote. **Close the bar** (tap twice): each TV the tablet can reach turns off, every light goes off, and any screen not set up yet goes black on its own page. **Open the bar**: the TVs come back on with their pages already open, the lights come back as they were (if Close turned them off), and the black screens clear. A line under the buttons says what each TV did.
- How: the three Chromecasts with Google TV (left Vizio, right Vizio, bar monitor) over the network with adb (wake + open the page in BrowseHere; sleep, which turns the TV off over HDMI-CEC). The Samsung: Wake-on-LAN + its browser (start page = matchup link); off over its remote-control connection (samsungtvws).
- Setup on the tablet: `pkg install android-tools`, `pip install samsungtvws`, then `python fancave_lights.py screens add main|stats|bar|matchup <address>` and `screens test <name> open|close` (the first time, accept "Allow USB debugging" / "Allow" on each TV). Pairing keys stay on the tablet. Tablet update needed.

## Dec 21 2026: the bar's drink pages in black and gold
- Jamie: the drink and menu pages no longer turn the team's color (the Bulls' red background). They're always the sign's black with gold lettering; on a team's day only the lettering takes the team's color (Bulls red, Bears orange; black-and-silver teams like the Spurs stay gold), lightened when needed so it reads on black. Drink names in light gold.
- The bar's own mark a bit larger again (1.6x the top hat's size). TV-only: REFRESH TVs.

## Dec 21 2026: the bar's own mark a little larger
- Jamie's own mark (from the tablet) is drawn about a third larger on the bar sign, behind the bar pages and on the movie-night marquee. The top hat keeps its size. TV-only: REFRESH TVs.

## Dec 21 2026: fix: the bar screen's background kept the old mark until a refresh
- The faded name and mark behind every bar page were only redrawn when the bar's name changed, so a newly loaded mark showed on the sign but not behind the other pages until REFRESH TVs. Now a new mark redraws it right away.

## Dec 21 2026: fix: the remote said the mark was loaded when the tablet hadn't kept it
- A tablet without today's update answers OK and ignores the mark, so the remote said "loaded" while the bar screen kept the top hat. Now it checks the tablet's answer and says to update the tablet first.

## Dec 21 2026: the bar lights follow the ball, the TV lights the score
- Jamie's call during Monday Night Football: the bar lights now show the team with the ball for the whole drive, not just inside the 20 (steady, split between its two colors, a bit brighter in the red zone). The TV string lights keep the score: the leader's colors in a premier game (tied: both teams trading), your team's glow in your games. Before, a red zone in a premier game took both. At halftime and after the final, the bar lights go back to the home colors. Your teams' games: the bar lights show the Bears (or Eagles…) on their drives and the other team on theirs.
- `"bar_possession": false` in lights.json goes back to the red zone only. Tablet update needed.

## Dec 21 2026: the bar's own mark, kept on the tablet
- The bar's mark can now be a drawing of Jamie's own (Dec 21: a personal outline drawing). It's personal, so it's never in this repo: the remote's Bar menu has "The bar's mark" with Load a mark file (a small .json drawing, sent in chat) and Use the top hat. The tablet keeps it in bar.json (only path drawing commands get through), and the bar screen (sign and background) and the movie-night marquee draw it from there. Without one, the top hat and monocle.
- Tablet update needed (the tablet keeps the mark), then REFRESH TVs, then load the file from the remote.

## Dec 21 2026: the bar's mark: just a top hat and a monocle
- No lips or finger anymore: a tipped top hat (gold band) over a monocle with a dotted chain. Drawn for this (no character or mascot). Same on the bar sign, the bar's background and the movie-night marquee. TV-only: REFRESH TVs.

## Dec 21 2026: the shh mark: a top hat and a monocle
- The mark is now a gentleman saying shh: a top hat (gold band), one eye closed, a monocle with a dotted chain over the other, the nose, and the off-center finger over the lips. Drawn for this (no character or mascot). Same on the bar sign, the bar's background and the movie-night marquee. TV-only: REFRESH TVs.

## Dec 21 2026: the shh mark: back to the original, finger off center, a nose
- Back to the original mark (the side-on finger over the lips), with the finger moved left of center and a little lower, and a simple nose above the lips so it reads as a face. Same on the bar sign, the bar's background and the movie-night marquee. TV-only: REFRESH TVs.

## Dec 21 2026: the shh mark: bigger lips
- The lips are bigger and fuller (taller upper lip with a deeper bow, a fuller lower lip, a little more color) and are the focus; the finger is slimmer and sits just over them. The mark is also a bit larger on the bar sign, the bar's background and the movie-night marquee. TV-only: REFRESH TVs.

## Dec 21 2026: the shh mark redrawn
- Jamie: the lips wider and the finger lower. The lips are now wide, with the upper lip's bow showing and a fuller lower lip. The finger is side-on, tipped a little, rising just above the upper lip and ending at the bottom of the lower lip (no long shaft below). Same mark on the bar screen (sign and background) and the movie-night marquee. TV-only: REFRESH TVs.

## Dec 21 2026: the playoff race: who to root for
- **Rooting guide** (main ticker, NFL weeks 12-18, right after the standings): this week's games that matter to the Bears and Eagles, who to root for and why ("Root for the Vikings: the Packers are a game back of the Bears in the North"), green while it's going your way, red when it isn't, then WENT / DIDN'T GO YOUR WAY. How it decides: a team matters when it can still swap places with yours (worst case) in a race that counts: your division until you clinch it, the top seeds (the No. 1 seed's bye first) when you lead your division (division leaders and the teams that can still catch theirs), a wild card when you don't. Root against the closer threat, the division first. The Bears and Eagles share one list: the same pick shows once ("helps the Eagles too"), opposite picks show as a split. Never against one of your own teams; your own games stay on the scores pages. No tiebreakers counted.
- **Out-of-town scoreboard** (Matchup Stats, any Sunday with games that matter): the same games as live tiles, outlined green or red; every other pass while a game is on, and in place of "No game on the matchup screen".
- **The race** (bar screen, Bears only): the seed, this week's clinching line, the first-round matchup if it ended today, and the top three games to root for with live scores. In the rotation after the featured drinks. The main ticker works it out and passes it along in its check-in, so it shows when the main ticker is on.
- **If it ended today**: the playoff picture's notes add each team's Wild Card game ("Bears (2) host the Lions (7)"), and the matchup screen's WHAT'S AT STAKE adds FIRST ROUND (with a win): HOST GB / AT PHI / BYE.
- `?root=0` on a TV link turns it all off. TV-only: REFRESH TVs.

## Dec 21 2026: smoked cocktails on the bar screen
- You have a smoker with cherry, apple, pecan and oak chips, so every drink that suits smoke gets a wood. Pecan goes with coffee, caramel and dessert drinks (Espresso Martini, Brown Butter Old Fashioned, Peach Cobbler). Apple goes with cider, pear, honey and the Whiskey Sour. Cherry goes with the Old Fashioned and Manhattan family. Oak goes with the rest of the brown spirits (rye, scotch, cognac, mezcal, a neat pour). Bright, fizzy, minty, fruity and frozen drinks, beer and wine stay unsmoked.
- The menu marks those drinks with a colored dot, with the key (SMOKED TO ORDER · cherry · apple · pecan · oak) up top. The bottle strip says "ask for it smoked · oak". The drink cards say "Try it smoked · cherry wood". New drinks you add get a wood the same way.
- TV-only: REFRESH TVs.

## Dec 21 2026: fix: the bar screen said none of your teams play in the next three weeks
- With the Bears playing this week and the Bulls tonight. It loaded the next games from each league's whole three-week scoreboard, big enough to time out on the Chromecast, and one bad load wiped the list. Now it reads each of your teams' own schedules (small; regular season and postseason). A team whose schedule doesn't load keeps the game it had, and an empty list looks again in 5 minutes instead of 30. This is the same list behind the scoreboard's NEXT footer, which went missing in a photo before.
- TV-only: REFRESH TVs.

## Dec 21 2026: the bar screen's scoreboard, a quick look
- The bar screen is about the bar now, with a quick look at what's on. Its scoreboard shows football while there's football that day: every NFL game, plus the major college games (your teams, the playoff and New Year's Six bowls, ranked vs ranked). Minor bowls don't count.
- On a day without football: only the big basketball and hockey games, and baseball's in summer. That means your teams (Spurs, Bulls, Blackhawks, White Sox), the playoffs, the play-in and the NBA Cup knockouts, rivalries (Bulls-Pistons, Blackhawks-Blues, Celtics-Lakers…), two of the league's best (both winning 62%+), the late-season race (March-April, both .500+), and major college hoops (both ranked, the tournament, USC and Wisconsin).
- One page per league (6 games; yours first, then live), two leagues at most. With a game on, the rotation is now scores, the menu, the featured drinks, one more look at the score, the sign, a fact. With no game on, the scoreboard comes last.
- TV-only: REFRESH TVs.

## Dec 21 2026: movie night, theater style
- Movie night now dims the house like a theater: every light eases down over 10 seconds to a faint warm gold (6%; the bar lights 14% so you can see to pour). Lights that were off come on to the gold. When it ends (4 hours, or tap it off) they ease back to exactly how they were. A restart in the middle puts them back too. Settings in lights.json: movie_gold (on), movie_brightness, movie_bar_brightness, movie_fade (seconds).
- The main ticker, the matchup screen and Matchup Stats go to a dim gold marquee with the bar's shh mark: NOW SHOWING · Quiet please on the main ticker, the bar's name on the matchup screen, THE BAR IS OPEN · Now pouring (what the bar screen is pouring) on Matchup Stats. The mark drifts a little every 4 minutes so nothing sits in one spot. Scores keep updating underneath. No touchdown videos or sound on those screens during the movie. A screen that starts mid-movie picks it up from the tablet. Preview: add &movie=1 to a TV link.
- The bar screen is unchanged: scores still show. No light shows, glow, home colors or sounds during the movie (as before).
- Remote: the Movie night messages say what it does now. The bar screen's check-in now includes what's pouring.
- Tablet update needed for the gold lights; TVs: REFRESH TVs.

## Dec 20 2026: the shh finger turned sideways
- The finger in the shh mark is now side-on, the way someone saying shh actually holds it: rounded pad toward the front, nail along the back edge near the tip. TV-only: REFRESH TVs.

## Dec 20 2026: the shh mark
- The bar has a mark: a finger over the lips ("shh"), in line art drawn for this (nobody's logo). It's gold at the top of the sign, in place of the diamonds, and part of the faded name behind every page. TV-only: REFRESH TVs.

## Dec 20 2026: the bar's name pressed into the background
- The faded name now sits behind each page instead of over it, so it never dims the scores or the text and can be much stronger. On the green scoreboard it's pressed in dark (light letters washed out on the bar monitor's green); on the dark pages it's a soft white. The drink cards and the menu's bottom boxes are see-through so the name shows behind them too. TV-only: REFRESH TVs.

## Dec 20 2026: the bar's name a little stronger
- The faded name behind the bar screen's pages is easier to see: about 8% on the dark pages (was 4.5%) and 13% in cream on the green scoreboard, where the lighter green swallowed it. TV-only: REFRESH TVs.

## Dec 20 2026: the bar's name in the background
- Once the bar has a name, it's faded into the back of every bar screen page (scoreboard, bar board, fun facts, drink pages): the sign's layout (diamonds, THE, the big middle word, the "on ..." line) in white at about 5%, so the page reads right through it. Not on the sign page itself, and a touchdown celebration covers it. `?wm=0` on the bar screen's link turns it off. TV-only: REFRESH TVs.

## Dec 20 2026: the bar's name
- The remote's Bar menu section has **The bar's name**. It's kept on the tablet with the menu (never in the public repo). Once set, the bar screen shows it:
  - a sign between pages, speakeasy style: black and gold, a double frame, "THE" small above the big middle word and the "on ..." part below (split on its own), with today's game and what's pouring under it;
  - the drink pages' headline ("TODAY AT" / "TONIGHT AT" over the name) and the full menu's corner;
  - the scoreboard's bottom-right corner.
- Needs the tablet update (it stores the name); then REFRESH TVs.

## Dec 20 2026: drinks that fit the city (and the season)
- The bar screen's drink of the day and the other team's drink now come from what the team's city drinks, not the team's colors: Chicago drinks bourbon (Old Fashioned first), Wisconsin an Old Fashioned or a cold one, Kentucky bourbon, Miami Cuban (rum, mint, lime), New Orleans the classics, Texas and the Southwest tequila with heat, the Bay Area the Lemon Drop, New York the Manhattan, Detroit gin and ginger, Atlanta peaches and sweet tea, the Northwest coffee and orchards, Canada rye and maple, and so on: 31 city profiles covering every NFL, NBA, NHL and MLB team and about 60 colleges. Teams with no profile still go by their colors.
- Every drink on the menu is read for what's in it (spirit, fruit, mint, coffee, heat...), including bottles, beers, wine and canned cocktails added from the remote: known brands are recognized (Blanton's is bourbon, Spotted Cow is beer, Jeppson's is Malort, Bacardi is rum). Add a Mojito or a bottle of rum and Miami picks it up; add Spotted Cow and Wisconsin does.
- Summer (late May to early September): citrus, mint, tropical, tea, beer, seltzers, tequila, rum and gin count more; coffee and cozy drinks less; holiday pods are left out. The holidays (late November to Jan 6) lean a little cozy. Outside the holidays, holiday pods are left out.
- The card says why: "Chicago drinks bourbon.", "The Manhattan is New York's own.", "Born in San Francisco in the 1970s.", "A nod to Little Havana." When the menu has nothing that really fits (Miami with no rum), it says "The best match on the menu for Miami." With no game of yours, the drink of the day is a Chicago pick. TV-only: REFRESH TVs.

## Dec 20 2026: the bar's drink pages in your team's colors, through the day
- The bar screen's drink pages (the specials and the full menu) now wear the colors of the game of yours the bar is on: that team's main color, darkened, as the background, its other color for the headings and labels (a lighter main color when the other one is white or silver). No game of yours today, or all done: the house browns.
- Which game changes through the day: one of yours that's live (your order breaks a tie), then the one that just ended for 90 minutes (unless the next one starts within 90 minutes), then the next one today. So a Bears noon game and a Spurs 7 PM game give a navy-and-orange BEAR DOWN menu through the afternoon and a black-and-silver GO SPURS GO menu in the evening.
- The heading says TODAY AT THE BAR before 4 PM, TONIGHT after. TV-only: REFRESH TVs.

## Dec 20 2026: hold the bar screen on the drinks
- The remote's Bar menu section has **Hold the bar screen on the drinks**: 15 min, 1 hour, Until I say, Let go. While held, the bar screen only takes turns between TONIGHT AT THE BAR and the full menu (a touchdown celebration still plays). It lasts through a refresh; BACK TO NORMAL lets go too. Now showing says "Drink menu (held)" with HELD. No tablet update needed.

## Dec 20 2026: the bar screen
- New page for the 20-inch monitor behind the bar: `bar.html?remote=<code>` (from the tablet: `http://<tablet>:8080/bar.html?remote=<code>`; `&city=` for the weather, Chicago if not given; `&name=` like the TVs). Everything is sized to read from 2 to 5 feet away and fits any screen.
- Four kinds of page, taking turns. While games are on: the scoreboard most of the time, with the drink specials, a fun fact and the menu between. Otherwise: the bar board, the drinks, a fact, then today's scores.
  - **Ballpark scoreboard**: a classic green board, quarter-by-quarter (inning-by-inning with R/H/E for baseball) tiles, 6 football games a page (4 baseball), live first, your teams in gold, the next game of yours along the bottom. NFL, college football (yours, the Top 25, bowls), MLB, NBA and NHL when in season.
  - **Bar board**: a big countdown to the Bears' or Eagles' next game (ON NOW with the score while it's on), the weather, the game day special (typed on the remote) or the drink of the day, and countdowns to your next two other games (bowls included).
  - **Fun facts**, one per visit: Bears record chases, Wembanyama's and Bedard's next milestones, Ronaldo's count to 1,000, the Bears' and Eagles' record and playoff seed.
  - **The drinks**: TONIGHT AT THE BAR with three featured drinks (the drink of the day with your team's slogan on game day, e.g. BEAR DOWN BROWN BUTTER OLD FASHIONED; one for the other team, picked by its colors; a Chicago classic), then the full menu by section, with what's out crossed off, and bottom sections (Refreshers, the shelf; wine and cans can be added).
- The menu lives on the tablet only (`~/fancave-lights/bar.json`, never in the public repo) and is changed from the remote's new **Bar menu** section: the special, the drink of the day (automatic or your pick), tap a drink when it runs out, add drinks/bottles/wine/cans (new sections too), remove drinks, and load a whole menu file.
- Your team's touchdown on the bar screen too: your video from the tablet if there is one, else a TOUCHDOWN card in the team's colors. It checks in with the remote (Now showing: "Bar") and the health check, and REFRESH TVs reloads it.
- Tablet: `GET /hub/bar` (the menu), `POST /hub/bar?code=` (a change; tells the bar screen and the remote to look again). Needs the tablet update.

## Dec 20 2026: softer white
- White and silver in a team's colors (the Jets, Cowboys, Lions, Colts, Raiders...) now play at a third of the brightness the colors get, everywhere the lights use team colors: the bar lights' red zone, home colors, the game glow and the light shows (white strobes included). On a bulb, white is far brighter than a color at the same setting, so a Jets glow flooded the room. The colors themselves are unchanged. Tune with `"white_dim": 33` in lights.json (percent; higher = brighter white). Your lights' own normal setting, put back after a show, is never dimmed. Needs the tablet update.

## Dec 20 2026: Sunday picks (the lights on a Sunday without the Bears or Eagles)
- On a Sunday the Bears and Eagles don't play, the lights pick one afternoon game at a time (kickoffs before 6 PM; Sunday night keeps its prime-time glow):
  - **Rooting game first**: a game with a division rival (Packers, Lions, Vikings; Cowboys, Giants, Commanders) or an NFC team in the playoff race (within .150 of the Bears or Eagles, or in the top 10 seeds). The lights take the side your teams need to win: its colors, brighter ahead and faint behind like one of your teams, its touchdowns' shows, its kickoff, and a win show if it wins. Your teams that are eliminated don't count. Standings from ESPN every 3 hours.
  - **Else the game of the day**: the best matchup on the field (both teams' records), in the leader's colors.
  - The pick stays until its game ends; a rooting game that kicks off takes over from a game of the day right away.
  - **Closest finish**: in the last 5:00 of the 4th or overtime, within 8, if the pick isn't that close, the glow jumps to the tightest such game (and its scores get shows) until it ends.
- Every other game's touchdowns: the matchup screen's soft flash. The old rule that gave every 3 PM game full shows on those days is off when Sunday picks are on.
- The remote's lights line says the pick ("Rooting: NYG vs GB (for the Bears)", "Game of the day: KC @ BUF", "· closest finish now"). A game held with the remote (Lights only too) still wins. Off: `"sunday_picks": false` in lights.json. Needs the tablet update.

## Dec 20 2026: the matchup screen's touchdowns reach the lights
- When the matchup screen shows a touchdown (its red zone breaking away to it, or the game it's on), it tells the tablet. If the lights aren't already following that game, they give a short, softer flash in the scoring team's colors (about 2.5 seconds at 70%), then go straight back to what they were doing. The lights stay on your main game (your team, a game sent with Lights only, a big game); a game they already follow gets its usual full show instead. Skipped in movie night, lights off and on hold; dropped if it would come more than 15 seconds late. Off: `"matchup_flash": false` in lights.json. Needs the tablet update.

## Dec 20 2026: lights only
- The game panel's Send to has **Lights only**: the lights follow that game (its scores, its glow, plus your teams) while every TV stays as it is, so the matchup screen can keep its red zone. The Lights section shows "Following KC @ DEN: let go" to put the lights back on your teams and big games without touching the TVs. Remote-only change; the lights already took any game the remote sent.

## Dec 20 2026: a cleaner remote
- **Now showing** is at the top: one line per TV and one for the lights, with BACK TO NORMAL right under it. Refresh TVs is the small link beside the heading; the round arrow asks the screens again.
- **Health** stays out of the way: a red (or yellow) bar shows up at the top only when something needs a look. Tap it, or the gear, for the full list.
- **Tapping a game** opens a small panel: where it goes (every screen, main TV, both side TVs, the matchup screen, or Stats) and for how long (1, 5 or 15 minutes, until the final, or until you say). Your last picks are remembered.
- **Your teams**: the Bears, USC and Badgers buttons show up only on their game days, inside Your teams.
- **Quick**: Wire Wrap and Recruiting are always there (recruiting runs all year; it gets a SIGNING PERIOD or SIGNING DAY tag in early December and early February). College Saturday shows only while college football is on.
- **Red zone**: a sport's chip shows while its games are live or start within the hour, with the count (or CRUNCH for close basketball late), so you never have to wait for crunch time for the button to appear. Auto and Off are always there.
- **Lights** have their own folded section: Lights off and Movie night on its header, the rest (game glow, home colors, hold, quiet hours, sound) one tap away.
- **Behind the gear**: the health list, Test flash, the Bears touchdown video, and the screen links.
- **Today's games** are grouped by sport, sports with live games first; a sport with nothing live folds to one line (tap to open), and finished games fold into Finals (N) at the bottom.

## Dec 19 2026: the W and the record, side by side
- On a finished fight the winner's W sat right on top of the records. Now both records move left of the W, lined up with each other; on the 4:3 screens the fighters' name tags are a little smaller so a long name doesn't run into the record.

## Dec 19 2026: Worlds End is AEW's
- The fight listings filed AEW Worlds End under WWE, so the COMBAT tab called it a WWE event. AEW's own pay-per-view names (Revolution, Dynasty, Double or Nothing, Forbidden Door, All In, All Out, WrestleDream, Full Gear, Worlds End...) now count as AEW whatever the listing says, without the "WWE" in front, and AEW shows list HBO Max / Prime Video.

## Dec 19 2026: college basketball waits for football season to end (the lights)
- From Aug 20 to Feb 15 the lights leave college basketball alone, Wisconsin included, unless you're holding the game with the remote; then it gets the usual glow and shows. After Feb 15 it's back to Wisconsin, a held game and March Madness. Same football-season dates the screens use to hold hockey and basketball back. `"cbb_wait_for_football": false` in lights.json for the old way. Needs the tablet update.

## Dec 19 2026: fighters' records, and AEW
- Fight cards on the COMBAT tab show each fighter's record (W-L, or W-L-D) at the right of their row. UFC and PFL records come from ESPN (they were already in the data but the fight cards hid that spot); boxers' records come from the Infobox boxer on their Wikipedia page, kept a day. Wrestling cards never show one. `?fightrec=0` off.
- AEW pay-per-views (Worlds End, Revolution, Double or Nothing, All In, Full Gear...) join WWE's premium live events on the COMBAT tab, with the match card from Wikipedia like WWE's. The weekly shows (Dynamite, Collision, Rampage) are left out. `?aew=0` off.

## Dec 19 2026: Matchup Stats sticks to the game while it's being played
- While the ball is in play, Matchup Stats shows the game itself: TEAM STATS, BOX SCORE and SCORING every time through, and IN PICTURES every third time. THE TAPE and AROUND COLLEGE FOOTBALL / AROUND THE NFL wait for halftime (hockey: the intermissions), when everything comes back. The end of the 1st and 3rd quarters still counts as play. Before the game and after the final: unchanged, everything. The NEW HIGHLIGHT corner still pops up the moment ESPN posts a clip. `?statplay=0` for the old way, `?statpicsevery=4` to change how often the pictures come up.

## Dec 18 2026: NFL power rankings, the playoff picture first
- ESPN's FPI alone ranks teams by how good they are going forward, not by record, so a 7-6 Rams team sat in the top five. Now the 14 teams in playoff position (7 per conference, from ESPN's standings) are on top by record, each with its seed (NFC 1, AFC 2...), then a PLAYOFF LINE, then everyone else by their chance to get in. Ties go to playoff chance, then FPI; the REC, FPI and PLAYOFF columns stay. With the line, the rows are a bit shorter so all 32 still fit. The +/- column starts over (it compared with last week's FPI order). If ESPN's standings have no seeds, it falls back to FPI order.

## Dec 18 2026: the usual football screens again
- The bowl-season video-game look is off at Jamie's request: college games use the normal football screens on all three TVs. It's all still there: `?gameskin=1` on a TV turns it back on.

## Dec 17 2026: quicker looks during a live game
- The matchup screen and Matchup Stats (the game itself on screen) check ESPN every 5 seconds instead of 10 (`?fastside=10` for the old pace); the lights check every 5 instead of 8 (`"live_poll_sec"` in lights.json). Both ask for a fresh copy, not a cached one. ESPN's own feed still trails the broadcast; this only stops us adding to it.

## Dec 17 2026: one trigger for turnovers too
- The lights found turnovers only in ESPN's scoreboard (its "last play"), which can trail the play-by-play by a minute or more; the TVs read the play-by-play, so the interception banner came well before the lights (Thursday night, 49ers at Chargers). Now the screen that shows a turnover tells the tablet right away and the lights go with it, like scores since Dec 14. The tablet takes the first TV's word, skips the others, and doesn't play it again when the scoreboard catches up; with no TV on that game, the scoreboard still does it. Needs the tablet update and REFRESH SCREENS.

## Dec 16 2026: a restart in the middle of a game glow
- Restarting the lights while a game glowed made the new run take the glowing game's colors for "how the lights were", so when the game ended the TV lights went back to Fresno State red instead of the home colors. How the lights were before the glow (and before a red zone took the bar lights) is now kept in a file (before-glow.json, before-bar.json, 12 hours at most), so a restart picks up the real one. Needs the tablet update.

## Dec 16 2026: a song over the Bears video, the lights on its beat
- The Bears touchdown video can carry a song (Jamie's, mixed into the same nfl-CHI-td.mp4, kept on the tablet only). One TV plays the sound, the matchup screen by default (two would echo); the others stay silent. `?clipsound=1` / `0` on a TV picks it. A browser that won't start sound by itself plays the video silent instead.
- The lights now follow the song's sung beats (30 in 7.7 s): a color swap on each, a white blink on the 4 big ones, then the team colors. The timings are in CLIP_HITS; a media/nfl-CHI-td.json with "hits" overrides them for a new song.

## Dec 16 2026: your own Bears touchdown video
- A video of yours plays full screen on every Bears touchdown, in place of the run (main TV, matchup screen, Matchup Stats), and the lights flash to its beat: the dark color on each TOUCHDOWN hold, a color swap on each flicker, every 1.45 s, then the team colors. The package plays after it as before.
- The video lives only on the lights tablet (media/nfl-CHI-td.mp4), never in the public repo (it shows the team's logo). It's sent from the phone remote's new **Bears touchdown video** card (only when the remote is opened from the tablet's address; needs the remote code). **TEST IT** plays it on every screen with the lights.
- No video on the tablet, or one a TV can't play: the usual run. `?clips=0` on a TV turns it off; `"clips": false` in lights.json turns off the lights' beat.
- Also: the run now shows on Matchup Stats too (it was hidden there).

## Dec 16 2026: no red zone at halftime
- A team inside the 20 when the half ended kept the bar lights in its colors through halftime (San Juan Bowl: South Alabama, blue and white). At halftime and between quarters there's no red zone now, so the bars go back to the home colors until play starts again. Needs the tablet update.

## Dec 16 2026: swapping a bulb
- `python fancave_lights.py swap 53 60` puts a new bulb in an old one's place (same spot in the shows, glow or bar), without redoing setup. The Kasa app name doesn't matter; the lights go by address.

## Dec 15 2026: Lights off then Lights on, quickly
- Tonight Lights off and Lights on were pressed 2 seconds apart; the "off" was still saving how the lights were (slowed by bulb .53 not answering) when the "on" ran, so the "off" finished last: the bulbs went dark while the tablet thought they were on. The presses now take turns (each finishes before the next starts), and a Lights on when they're already on just brings every light back to soft warm white. Needs the tablet update.

## Dec 15 2026: bowl season, video-game style
- From Dec 13 through Jan 31, college football game screens (main TV, matchup screen, Matchup Stats) take on a college football video game look:
  - GAME DAY intro before kickoff: the bowl's name on a gold banner, the two schools on a diagonal split in their colors, records, OFF / DEF / ST ratings with bars, VS, and a kickoff countdown.
  - Live skin: big slanted score panels with possession arrow, quarter and clock, a MOMENTUM bar (win probability, needle), a score bug with down and distance and timeouts, the current drive, the last play, and (on the matchup screen) a team stats strip: yards, passing, rushing, first downs, turnovers.
  - SCORING DRIVE card after each touchdown package: plays, yards and time of the drive, for about 6 seconds.
- Ratings are ESPN's FPI efficiencies (offense, defense, special teams) turned into a 60-99 game-style number; teams without one just show no bars.
- Font: Anton (SIL Open Font License, in fonts/). Scores, turnovers, the touchdown run and the lights work exactly as before on top of it. `?gameskin=0` turns it off.

## Dec 15 2026: a pick-six is a touchdown
- An interception or fumble returned for a touchdown now gets just the touchdown: the lights skip the turnover flash and play the touchdown show (the fight song), and the TVs skip the INTERCEPTION! banner (and the main TV's turnover jump) and play the touchdown run / package. A plain interception or fumble is unchanged. Needs the tablet update for the lights.

## Dec 15 2026: no more late light shows from a failing bulb
- Tonight's flash was a North Texas turnover in their bowl game: seen at 8:09:39, played at 8:10:53, because the shows before it were held up by bulb 192.168.1.53, which kept answering with a web page instead of a bulb's reply (and every show ended with three tries to put it back). The NHL goals and the Buffalo kickoff behind it waited too long and were skipped.
- A bulb that fails twice in a row now rests 10 minutes (the others carry on, and no put-back tries for it), with a note in the log to check its address.
- Other teams' quick moments (turnovers, kickoffs, goals, field goals, safeties, quick shows) are skipped if they'd play more than 30 seconds late (was 90); your teams' shows always play. Needs the tablet update.

## Dec 15 2026: no second light show minutes after a score
- The lights flashed tonight minutes after the last score. Likely cause: the lights' copy of ESPN's scoreboard runs behind; when a TV sent a score first (one trigger), the lights used it for 4 minutes, and if their copy was still behind after that it went back down and then up again, so the same score set the lights off twice. Scores now never go back down in a live game (the lights keep the higher one), a TV's score is used for 15 minutes, the TVs hold a score the tablet sent for 15 minutes too, and the same play arriving again from ESPN isn't taken for a new turnover. Needs the tablet update.

## Dec 15 2026: your teams' touchdowns get the run every time
- The touchdown run (the team's animal, or helmet, pulling a curtain in its colors across the screen, then sweeping it away; Tulsa's is a tornado) used to play only when a touchdown pulled the main TV over from another screen. Now every touchdown by one of your teams plays it first, even when the game's already on the screen, on the main TV, the matchup screen and Matchup Stats; the touchdown package follows as the curtain clears (about 3 seconds later). Other teams' touchdowns are as before. `?tdrunmine=0` turns it off.

## Dec 15 2026: awards: the coaches' photos
- ESPN has no photos of coaches, so the Coach of the Year and Teevens cards were empty. Coaches now get the picture from their Wikipedia article (only an article about a football coach counts), filling the frame. Any winner whose photo won't load falls back to the next one, then to the school's logo, big, so no card is ever blank. The saved list refreshes itself on the next look.

## Dec 14 2026: the playoffs instead of the regular season
- Once a league's postseason starts, its regular-season screens go: standings, the Playoff Picture, the Top 25, the CFP chances, the NFL power rankings, the stat leaders, the NBA Cup. Its playoff screens stay or take their place:
  - College football (from Selection Day): the CFP bracket and the bowl schedule (the conference standings and the Top 25 are gone now). The awards and Heisman screens stay.
  - March Madness: its bracket (as before).
  - NFL: a new PLAYOFF BRACKET: AFC on the left, NFC on the right, seeds 1-7 from the final standings, the No. 1 seed's bye, the wild card games, the divisional round re-seeded (No. 1 plays the lowest seed left), the conference title games and the Super Bowl in the middle; scores, LIVE, times and channels, winners moving on, your teams outlined in gold.
  - NBA, NHL, MLB, WNBA: a new THE PLAYOFFS screen: every series in the rounds being played, both teams in their colors with their wins, "BOS leads series 3-1 · TUE 7:00 PM" under each, the loser faded when it's over.
- From ESPN's postseason scoreboard (every 20 minutes, every 2 while a game is on). `?postonly=0` brings the old screens back.

## Dec 14 2026: Matchup Stats plays the moments too
- The Matchup Stats TV now plays the same moments as the matchup screen, over its stats: the touchdown / field goal / safety package, the win celebration at the final, reviews, turnovers, big plays, the red zone alert. The matchup screen's own picture stays hidden; only what plays on top of it shows. Same timing as the matchup screen (one trigger).

## Dec 14 2026: college football awards
- December and January, in the college rotation: the season's award winners from ESPN's awards list, with each winner's ESPN photo and school. THE BIG WINNERS first (everyone with two or more: Jeremiah Smith's Heisman, Maxwell, Walter Camp and Biletnikoff; the Heisman winner gets the Heisman-night photo when there is one), then the rest, 8 to a screen: Davey O'Brien, Doak Walker, Mackey, Rimington, Outland, Lombardi, Bednarik, Nagurski, Butkus, Thorpe, Lott, Unitas, Hornung, Groza, Ray Guy, Burlsworth, Campbell, Wuerffel, Home Depot Coach of the Year, Teevens. Each award in a gold plate with a plain trophy symbol (no award logos). Shows once 8 or more are in; read twice a day. `?awards=0` turns it off.

## Dec 14 2026: one trigger for the screens and the lights
- Each TV used to find out about a score on its own (every 30 seconds, each on its own clock) and the lights on theirs, so on MNF the two TVs went off far apart and the lights a minute later. Now whoever sees a football score first tells everyone through the tablet: the lights send each score the moment they see it (they look every 8 seconds during your games and big games), and a TV that sees one first sends it too.
- Every TV puts the new score on the game right away and does what it always does with it (the touchdown / field goal / safety package, the jump to the game, the red zone switch). The score is held until that TV's own feed catches up (4 minutes at most), so an older copy of the feed can't take it back or set the package off twice.
- The lights wait 0.8 s after telling the TVs (`screen_sync_sec` in lights.json) so the show lands with the package; when a TV saw it first, the lights put that score on the game at their next look (within ~2 s) instead of waiting for their copy of ESPN.
- Only through the tablet, never ntfy.sh. `?hubscores=0` (TVs) / `"hub_scores": false` (lights.json) turn it off. Needs the tablet update.
- The tablet's log no longer fills with "BrokenPipeError" reports (a TV stopping a download halfway, harmless).

## Dec 14 2026: health check
- Every screen's check-in (now every 2 minutes, through the tablet) carries its health: how old its scores are, whether loads keep failing, page errors in the last hour, how long since it heard the tablet, its size.
- The tablet puts that together with its own checks at `/hub/report/<channel>`: each light (lights that haven't been used in 10 minutes are asked if they're there every 15 minutes, without changing them), the scores feed (ESPN), how long it's been running and its last update check.
- The remote has a new HEALTH card above Screens: "All good" or "N things to look at", then a green / yellow / red line for each TV, the lights, the scores feed and the tablet. A TV that's just off shows grey ("last seen 3 hr ago") unless one of your teams is playing or 30 minutes out.
- Pre-game check: 30 minutes before each of your teams' games the tablet checks every light and writes the result to its log; the remote's card says "pre-game check". If something's red then (or during the game), the main TV's bottom line shows it in red ("⚠ Matchup screen: no check-in for 15 min · see the remote"). Nothing shows when everything's fine.
- Needs the tablet update.

## Dec 14 2026: Super Bowl night, and the NFL playoffs named
- NFL playoff games are labeled WILD CARD, DIVISIONAL, AFC / NFC CHAMP and SUPER BOWL (the Super Bowl was "Sunday Night Football" before), and every playoff game is a premier game: the matchup screen holds it. The lights treat every playoff game as a big game (kickoff, scores, the leader's glow), whatever time it starts.
- Super Bowl night (3 hours before kickoff to an hour after the final), the main TV stays on the Super Bowl: before kickoff a Super Bowl screen (both helmets, records, a live kickoff countdown, the stadium, the channel, the halftime show) in turn with the game screen; the game screen all game; at halftime a HALFTIME screen (score, the halftime show) in turn with it; after the final SUPER BOWL LXI CHAMPIONS in the winner's colors with confetti. Every score in the game gets the touchdown package with gold confetti and the Super Bowl's name stamped across. The lights: the victory show for the champions. The remote's pick still wins; the nightly Wrap waits until the hour is up. `?sbparty=0` turns it off. The halftime show is set by year in `CONFIG.sbHalftime` (2027: Jay-Z).

## Dec 14 2026: NFL clinching updates as games end, and this week's scenarios
- The standings are only re-read before a slate and after it ends, so on a Sunday the noon finals weren't counted until the night games were over. Now the week's games come from ESPN's scoreboard (every 3 minutes while games are on) and a final counts the moment it's over: in the clinching lines ("CLINCHING · TODAY'S FINALS COUNTED") and in the Playoff Picture.
- New "this week" lines: the fewest results this week that clinch the division or a playoff spot, e.g. "Bears also clinch a playoff spot this week with a Packers loss + a Rams loss" (on top of "1 more win clinches a playoff spot"). Worst case for everything else and no tiebreakers counted, so they're always true; there can be more ways. They update as games end.

## Dec 14 2026: the CFP bracket on the matchup screen
- On a Playoff day, while no football is on, the matchup screen shows the CFP bracket between the Playoff games, with the next game's teams, time and channel. For 45 minutes after each Playoff game it comes up first with the winner sliding into its next game, glowing ("INDIANA MOVES ON · FINAL · INDIANA 31, BYU 24 · NEXT: VS #1 GEORGIA · PEACH BOWL · FRI JAN 1 3:00 PM"), the loser fading. Never while a game is live, never over the remote's pick. `?mucfp=0` turns it off.

## Dec 14 2026: field goals and safeties get their own scoring screens and light shows
- Field goal (football, matchup screen and main ticker): the goal posts rise, the ball tumbles end over end through the uprights, the posts flash and IT'S GOOD! stamps between them; then the usual FIELD GOAL banner with the kicker and, when the play says it, the distance (42 YARDS). A +3 badge fills three pips.
- Safety: the scoring team's helmet and the other team's charge in from the sides and collide at center: a white flash, a shockwave ring in the team's color, sparks, and the screen shakes for half a second; the other team's helmet flies off. Then the SAFETY banner with the team and 2 POINTS AND THE BALL, and a +2 badge.
- The usual mascot leap is left out of these two so the play gets the stage. Touchdowns are unchanged. The banner comes in 1.2 s (field goal) / 0.9 s (safety) later than a touchdown's so the play runs first.
- Lights: a field goal now runs a gold sweep across the lights (bar bulbs then strip), a bright flash as it goes through, then three flashes in the team's colors and a settle (about 5 s). A safety runs a white-red strobe (the hit), then the team's colors and a settle (about 4.3 s). A two-point conversion still gets the quick show. Test: `python fancave_lights.py test bears fg` / `test bears safety`.

## Dec 14 2026: premier games hold the matchup screen
- During a premier football game the matchup screen stays on it: MNF, SNF, TNF and the other NFL showcase nights (Thanksgiving, Christmas, Saturday showcases, overseas games), the Saturday ABC night game, the College Football Playoff and title game, the big bowls, conference championship games, and USC / Wisconsin. No red zone hopping and no jumping to another game for a light show. The remote still wins: a game sent from it, or picking the red zone (or NBA / college hoops crunch time), turns the hopping back on until Auto or Back to normal. Your own team's game still goes to the big TV while other football is on, as before. Two premier games at once: the bigger one, and it stays put. `?premier=0` turns it off.

## Dec 14 2026: a sound sample pack to choose from
- Round 2: Jamie liked Michael without the radio treatment but found him a little stiff, so four livelier Michael versions (faster; faster and brighter with a PA presence; blended with Kokoro's Puck; blended with Fenrir), with livelier wording, are at the top of samples.html.
- `samples.html`: three open-source voices (Kokoro, Apache-2.0: Michael, Onyx, George) calling touchdowns, scores, field goals, interceptions, a hockey goal, the red zone and the final, with an old-radio treatment (AM band, warmth, stadium echo, a crowd underneath); and original music on real-instrument sounds (FluidR3 sound font, MIT): ballpark organ and brass band touchdowns, field goal, hockey goal with a horn and our own goal anthem, ballgame, red zone, close finish, a crowd. Made by tools/sound/make_samples.py; the voices come from the "Sound samples" GitHub job (the model is downloaded there, never stored). Nothing plays on the screens yet.

## Dec 14 2026: a sound test page for the matchup TV
- Added a YouTube test: BEAR DOWN · YOUTUBE plays the real "Bear Down, Chicago Bears" through YouTube's own embedded player (visible, at least 200 x 200, per YouTube's rules) and reports whether the TV plays it, whether the owner allows playing outside YouTube, and whether an ad seems to come first.
- `sound.html` (http://192.168.1.100:8080/sound.html on the Samsung): plays the planned sound effects through the TV's own speakers, all made in the browser (no recordings): touchdown (crowd swell, drums, horn hits), field goal, goal horn, final buzzer, crowd roar, red zone alert, close-finish heartbeat, a spoken call, volume, stop, test tone. It also shows what the TV's browser supports and whether it lets a page start sound without a click (the matchup screen needs that to play sound on scores by itself). Works with the TV remote's arrows and OK. Nothing on the screens changes yet.

## Dec 14 2026: the game's weather on the matchup screen
- Outdoor games now show their weather falling across the matchup screen, from the same reading as the weather line (now during the game, the kickoff forecast before it): light snow (drifting), heavy snow, drizzle, rain, heavy rain, a thunderstorm (heavy rain and a soft flash now and then) and fog drifting by. Wind of 20 mph or more slants the rain and snow, and on a dry windy day sends wisps across the screen (30+ mph: faster). Never for domes, basketball or hockey, finals, Matchup Stats or the Nightcap. Drawn as a few sliding see-through layers, light enough for the TV browsers, and the score reads through it. `?wxfx=0` turns it off.

## Dec 14 2026: HEAD TO HEAD goes back as far as it takes
- Matchup Stats' HEAD TO HEAD now shows the last 3 times the two teams met, however long ago (it only looked at this season and last). It walks back through the away team's past seasons, regular season and playoffs/bowls, one season at a time, until it has 3: up to 20 seasons for football, 6 for basketball and hockey. Old seasons are looked up once a day per matchup. Example: Steelers at Jaguars finds Oct 2023, Nov 2020 and the Jan 2018 playoff game.

## Dec 14 2026: KEY PLAYERS skips players who are gone
- Matchup Stats' KEY PLAYERS for Steelers at Jaguars (MNF) listed Aaron Rodgers: it shows ESPN's season leaders, and he still leads the Steelers in passing after being cut. The same fix as the star matchups (Dec 6), now on the TVs: KEY PLAYERS and the matchup screen's team leaders skip anyone not on the team's current NFL roster or out for the season (IR, suspended, PUP), and take the next leader ESPN lists, or leave that line out. The roster is read once every 12 hours a team.

## Dec 13 2026: full code review
- Checked every file: the ticker's script is still plain ES5 with no undefined names, the remote, help and forwarding pages parse, the Python jobs and the lights program compile, every data file and workflow is valid, the TV safety check passes on all screens and sizes, and about 150 saved screen tests ran with no page errors. No keys, passwords or remote code in the repo; the only pictures stored here are credited Wikimedia Commons photos and our own art.
- Fixed: one setting name did two jobs. `?injury=0` (the INJURY tag during a live stoppage) also switched off the injury reports. They're separate now (`?injury=0` the tag, `?injuries=0` the reports).
- Fixed for next season: the matchup screen's red zone mode was set to end for good on Feb 15, 2027. It now follows the football calendar every year (college's Week 0 to the Super Bowl). The side screens' Nightcap football window uses the same calendar.
- Fixed for next season: the Heisman screen was pinned to Dec 12, 2026. From August on it moves itself to the second Saturday of December (time and channel still read from ESPN's headlines that week).
- Remote: Your teams' next game skips games already played (ESPN's bowl weeks come back whole), so USC and Wisconsin show their bowl dates.
- Lights: a Test flash or a celebration sent from the remote now wakes the lights right away (it went into the show line from the remote's thread and could sit there until the next tick).
- README: new name, the Lights row, the star jobs, and a short list of the few things to update once a season.

## Dec 13 2026: the Heisman winner gets his picture
- The Heisman winner screen now shows ESPN's news photo of the winner (best pick: one whose caption mentions the Heisman or the trophy, so usually him holding it), with his headshot and school beside his name. No photo yet: his headshot in a big circle. Nothing found: the words alone, as before. Pictures are linked from ESPN, not copied; the trophy is never drawn.

## Dec 13 2026: the remote's Today's games shows only today
- ESPN hands back the whole bowl season (and an FCS playoff round) when asked for one day, so Today's games was listing USC–Ole Miss (Dec 31), Wisconsin–Oklahoma (Jan 2) and other future bowls as if they were today, with just a time. It now keeps only games on today's date (plus any still live). The USC / Wisconsin buttons say "not today" until their bowl day; Your teams shows them as their next game.
- The remote's top bar stays below the iPad's clock and battery when you scroll.

## Dec 13 2026: the REMOTE tag moves off the top scorers
- On the matchup screen the yellow REMOTE tag (shown while the remote holds a game) sat over the bottom-left scorer card. It now sits small in the top right corner, clear of the helmets, the scorers and the holiday tag. On Matchup Stats it moves into the tab row (REMOTE 6 min, where FOLLOWING MATCHUP usually is), so it never sits over the stats either. The main TV keeps it where it was.

## Dec 7 2026: Lights off on the remote
- A **Lights off** button leads the remote's Lights row. It turns every FanCave light off (the bar lights and the TV string lights; not the porch light or the plugs) and nothing turns them back on: no shows, glow, home colors or postgame, even after the tablet restarts or updates itself. The button turns red (LIGHTS OFF: tap to turn on). Tap it again and the lights come back the way they were (any that were already off: soft warm white), then the usual rules take over.
- Hold lights now also lasts through a restart or an update (it used to drop, and the home colors would paint again).
- Fixed: the remote's sound Test button (it could fail to start).

## Dec 7 2026: the side screens' Nightcap sticks to football in football season
- From Aug 20 to Feb 15, Tonight's Finals (matchup screen) and The Night in Numbers (Matchup Stats) leave out hockey and basketball, except games with your teams (Bulls, Blackhawks, Spurs...). That covers the finals, top performers, tomorrow's games and the news. The main TV's Wrap is unchanged. `?wrapsidefb=0` turns it off.

## Dec 6 2026: Edwards' Sports Wire
- The name is your last name, Edwards, so the ticker now reads EDWARDS' SPORTS WIRE (it said EDWARD'S): top left of every screen, the browser tabs, the halftime show, the settings page and the remote's home-screen name.

## Dec 6 2026: the Nightcap on all three TVs
- When the Wire Wrap comes on at the end of the night, the side screens join it instead of lingering on a finished game. The matchup screen (corner monitor) shows TONIGHT'S FINALS: one final at a time, your teams first and then the biggest games, with both helmets facing each other, the score, a line on how it was won, the player of the game and what's next. Matchup Stats (right TV) shows THE NIGHT IN NUMBERS: top performers, your teams' results, tomorrow's games and around the leagues (a panel you've pinned still sticks).
- The remote's WIRE WRAP button now reaches all three TVs (it was the main TV only). A side screen goes back to its games when the Wrap ends. `?wrapsides=0` keeps a side screen out of it.

## Dec 6 2026: Steelers and Raiders left-facing helmets redone
- The left-facing Steelers helmet's logo was turned the wrong way (its oval leaned toward the back, crowding the shell's edge and losing part of its gray ring), and the Raiders' shield the same. The Steelers now keep the mirrored oval with its full ring, with the logo inside put back the right way round (Steelers reading right); the Raiders shield is turned back as drawn. Pictures are `?v=3`.

## Dec 6 2026: FINAL stamp in the clock's place
- On the matchup screen the red FINAL stamp sat at the bottom of the score area, right over the betting line row (HOU -2.5 · O/U 38.5 · PIT covered). It now stamps down just under the score, where the clock was (the clock hides at the final), clear of everything else, at every screen size.

## Dec 6 2026: Edward's Sports Wire
- The ticker is now EDWARD'S SPORTS WIRE (top left of every screen, the browser tab, the halftime show, the settings page), and the phone remote SPORTS WIRE REMOTE (its home-screen name: Sports Wire). The tablet program, the repo and the links are unchanged, so nothing needs re-pointing. TVs on the old version still recognize the new one and reload into it.

## Dec 6 2026: white only when it's really the team's color
- A bulb can't show black, gray or silver, so those came out white (Steelers gold and white, Bengals orange and white, Eagles green and white...). Now white is used only when it's really one of the team's colors: ESPN's own white (a red-and-white school), or a team whose silver / gray is a main color (Lions, Raiders, Cowboys, Colts, Jets, Rams, Spurs, White Sox...). Otherwise the team's other real color stands in (Steelers blue, Jaguars gold, Buccaneers orange, Patriots red, Seahawks green, Ravens gold), or the team's one color (Bengals orange, Eagles green, Bulls red, Falcons red...). The touchdown dance's quick white pops are part of the show and stay.

## Dec 6 2026: Steelers lights: gold and blue
- The Steelers' colors on the lights were gold and white (their black can't show on a bulb, so it came out white). Now gold and the blue from their logo, in the glow, red zones, shows and fight song.

## Dec 6 2026: red zone bar lights hold still
- During a red zone the bar lights no longer flip back and forth every 2 seconds: they're set once, split between the driving team's two colors (two bulbs one color, one the other), steady, and go back to the home colors when the drive ends. The TV lights still do the faint red pulse on your team's drive.

## Dec 6 2026: Matchup Stats panels stay up longer
- Each Matchup Stats panel now stays 20 seconds (was 15), with the pictures and league news in the rotation; IN PICTURES and AROUND THE NFL change pictures every 10 seconds (two per visit). `?statsec=` still sets it.

## Dec 6 2026: AROUND THE NFL on Matchup Stats
- The league's other news that rides along in a game's feed now has its own panel at the end of the Matchup Stats rotation: AROUND THE NFL (AROUND COLLEGE FOOTBALL, THE NBA, THE NHL...), with a blue LEAGUE NEWS · NOT FROM THIS GAME tag, in a darker frame than the game's own panels: the story's photo, headline, summary and time, a new one every 7.5 seconds (up to 6). Stories about this game's two teams stay out of it (they belong to the game). `?statleague=0` off.

## Dec 6 2026: home colors, and Hold lights
- The room rests in the season's team colors, soft and steady (40%), split between the team's two colors across the bulbs: the bar lights always, and the TV lights whenever no game is glowing (a game's glow, red zones and shows still take them as before, and the home colors come back after). Whose colors: the Bears on a Bears game day; the White Sox in the playoffs (never over a Bears game); on a college day USC and Wisconsin by the clock (whoever's playing now, else whoever plays next; same kickoff: USC; both done: on to the default); otherwise the season's: the Bears from September through the Super Bowl, then the Bulls (a Spurs or Blackhawks game day without a Bulls game: theirs; basketball waits for football to end), and the White Sox from late March through August.
- Only from 8 AM to 11 PM (`home_start` / `home_end`); at night, when switched off, or on movie night the lights go back to how they were before the team colors that day.
- A change you make in the Kasa app stays until something in a game changes the lights (a show, the end of a red zone drive, the end of a game's glow, the next team's turn); then the home colors come back.
- Remote, Lights row: **Home colors** (on / off; shows whose colors are up) and **Hold lights**: while held nothing changes the lights at all (no shows, no glow, no home colors), up to 12 hours or until you tap it again. `"home_colors": false` and `"home_brightness"` in lights.json.

## Dec 6 2026: only this game's pictures
- Halftime of Texans-Steelers showed a 49ers photo: ESPN's game feed also carries the league's news, and its photos were treated as the game's. Now a story's photos count only if it names one of the two teams (the game's own story always counts), and a highlight clip only if its title names one of the teams or a player in this game. Same for the halftime top play, IN PICTURES and the scoring pictures.

## Dec 6 2026: pictures on Matchup Stats
- IN PICTURES: a new panel in the Matchup Stats rotation (after SCORING; before kickoff, last), once ESPN has pictures for the game: the newest highlight clip stills first (with a play mark), then the photos on ESPN's stories for the game, one big at a time with its caption, a new one every 7.5 seconds, up to 8. Pictures are linked from ESPN, never copied. `?statpics=0` off.
- SCORING with pictures: each scoring play gets a small picture: its highlight clip's still (matched by the scorer's last name in the clip's title), or the scorer's ESPN headshot until the clip is posted.
- NEW HIGHLIGHT: when ESPN posts a clip for the game while it's on, its still and title slide into the bottom-right corner for 20 seconds over whatever panel is up (not the ones already posted when the game came on, nor any older than 30 minutes). `?stathl=0` off.

## Dec 6 2026: hockey goals
- Matchup screen: when the hockey game on it matters (the Blackhawks, a national-TV game, the playoffs and the Stanley Cup Final, or one you picked with the remote), each goal gets a ~7-second package: the puck slides into the net, a goal light spins in the scoring team's colors with its beams sweeping the screen and GOAL! slams down, then who scored (his ESPN photo, which goal of the season, the assists, power play / shorthanded / empty net) over the new score. An overtime goal is OVERTIME WINNER!, a player's third goal of the game is HAT TRICK! with hats falling (about 9.5 seconds). A POWER PLAY banner drops in when one starts, and EMPTY NET when a team pulls its goalie (only if ESPN's play-by-play lists it). From ESPN's game feed, so it lands within about 10 seconds of the goal. `?hkgoal=0` turns it off; `hkGoalTest()` / `hkGoalTest('ot')` / `hkGoalTest('hat')` in the console plays one.
- Lights: a hockey goal is now the goal lamp: a red strobe, a red light spinning around the room over the team's color (the Blackhawks: over their gold), then the team's colors, about 7 seconds. Blackhawks goals always; every goal in NHL playoff games and national-TV games too, unless football is on (football first). Test: `python fancave_lights.py test blackhawks goal`.

## Dec 6 2026: REFRESH SCREENS on the remote
- A new button under BACK TO NORMAL: REFRESH SCREENS reloads every TV's page at once (a second or two apart), as if you'd pressed refresh on each: the newest version and a fresh line to the tablet. The Screens list fills back in about 10 seconds later. A refresh that arrives late (a screen catching up after its line came back) is ignored if it's more than 3 minutes old.

## Dec 6 2026: screens notice a dead line to the tablet and reconnect
- Sunday night the remote reached the tablet (the lights took the Blackhawks pick) but none of the TVs: their lines to the tablet looked open but had quietly died (a Wi-Fi blip can do that), and nothing noticed until each page was reloaded. The tablet now sends a keepalive every 25 seconds that the pages can see (like ntfy.sh's). A TV that hears nothing, not even that, for 70 seconds (ntfy.sh: 150) opens its line again and asks for what it missed in between (`?since=`, the last 2 minutes at most), so a remote tap during the gap still lands. The remote does the same for its screen list. Needs the tablet update; until then the pages behave as before.

## Dec 6 2026: football first for the game glow
- While football is on (one of your teams, or a premier game like Sunday Night Football), the glow stays on it: your other sports (the Blackhawks, the Bulls, the Spurs...) no longer take the lights over. A game you pick with the remote still wins, whatever the sport. With no football on, your other teams' games glow as before. (Sunday night the Blackhawks' red took the string lights instead of the Texans–Steelers tie.)

## Dec 6 2026: star matchups only use players on the team now
- The matchup screen's STAR MATCHUP for Texans at Steelers (Sunday night) showed Aaron Rodgers, who was cut by the Steelers weeks ago: the stars come from the season's stat leaders, and he still led the team in passing. Each side's star now has to be on the team's current ESPN roster and not out for the game (injured reserve, out, suspended); otherwise the next one is picked (tools/stars/stars.py).

## Dec 6 2026: the bar lights show who's in the red zone
- One rule per set of lights. The bar lights show whoever is inside the 20: your team's colors on your drive, the other team's colors on theirs (Arizona red and white driving on the Eagles). The TV lights pulse (faint red) only on your team's drive; on the other team's they stay on your steady glow (or the close-finish pulse). The amber warning is gone: it read like a team color (gold) and wasn't one. With every light glowing (no glow_lights), the other team's drive shows their colors back and forth instead of amber. Premier games: the bar lights show whoever's driving, the TV lights pulse red.

## Dec 6 2026: lights that drop out of a show get put back
- During a Bills touchdown show (a close game), bar light .52 stopped answering for a moment ("not a KLAP message") and missed being put back, so it could stay on a show color. Now a light that drops out during a show is put back after the show (up to 3 tries, a few seconds apart), and one that doesn't answer before the show is asked again so it can be put back. The log says when it happens.
- The log now says what the game glow is doing each time it changes (ahead / behind / tied, red zone, the other team inside your 20, close finish), so it's easy to tell why the lights look the way they do.

## Dec 6 2026: the BOWL SCHEDULE screen
- Bowl season (from Selection Day to the title game), in the main loop: BOWL SCHEDULE, every FBS bowl and Playoff game coming up, in order, 8 to a screen, 2 screens (the next 16 games). Each row: the day and time (live: LIVE and the clock; then FINAL and the score, the winner in gold, until 4 AM), the bowl with the sponsor dropped ("Union Home Mortgage Gasparilla Bowl" -> "Gasparilla Bowl"; Playoff games say the round: CFP FIRST ROUND, CFP QUARTERFINAL · Fiesta Bowl...), the city, both teams with logo, ranking and record, and the channel. A Playoff quarterfinal's open spot says whose winner fills it (e.g. "Winner Indiana / BYU" against Georgia). Your teams' games in gold with a YOUR TEAM tag. The header says the dates on the screen and how many games are left. From ESPN's postseason scoreboard, every 20 minutes (every minute while one is on). The CFP BRACKET screen is unchanged. `?bowlsched=0` turns it off.

## Dec 6 2026: crunch time, a red zone for basketball
- The remote's Red zone row has two new buttons, **NBA** and **College hoops** (next to Football, Off and Auto). Either one turns the matchup screen (and Matchup Stats) into a whip-around of the close games late, like the football red zone: a game is in crunch time in the last 5:00 of the 4th quarter (college: the 2nd half) or overtime, within 8; at the wire in the last minute within 3, or in overtime. The screen stays on a game while it's in crunch time, jumps to one at the wire elsewhere, moves on after 90 s if another is close late, and gives a game that ends or pulls away 25 s for the result. Nothing late and close: the closest game in its last period (within 10), else the best game on, else the next tip-off; that league done for the day: the usual picks. The whole slate (college: every D-I game) is checked every 15 s. Off / Auto / Football / Back to normal end it. It's remembered on the TV across reloads.
- On the remote, live NBA and college games in crunch time get a red CRUNCH tag, and the line under the Red zone row says how many are in crunch time right now. The chips show what the matchup screen is actually doing.
- Basketball on the matchup screen: the channel moved up to the top right corner (it was pushing the line score into the LAST SHOT heading since the channel line was added).

## Dec 6 2026: red zone split between the two sets of lights
- Faint red (same day): the string lights' red zone pulse is soft and slow now, about 21% down to 7% brightness with a 1.9-second fade (it was 60% down to 15%). `"rz_pulse"` in lights.json sets how bright it gets (0.35 of glow_brightness by default; 0.6 for brighter).
- The touchdown in sync: after a score from the red zone, the red zone pulse carries on until the score's light show has played (after delay_sec and anything ahead of it in line), so the lights never give the score away before the TV shows it. The show takes every light (string and bar) together, then all of them settle: the string lights to the steady glow, the bar lights back to how they were. The extra point after the touchdown doesn't restart the pulse.
- When the team being followed is in the red zone (your team, or the team with the ball in a premier game), the lights near the TVs (`glow_lights`, the string lights) pulse red, and the other lights (the bar lights) trade the team's two colors. When the drive ends, the bar lights go back to how they were (2-second fade) and the TV lights go back to the normal glow. The amber "other team near your end zone" glow stays on the TV lights only. With no `glow_lights` set (every light glows), nothing changes: the team's colors, as before. `"rz_split": false` in lights.json turns it off.

## Dec 6 2026: helmets face each other, lettering always reads right
- The matchup screen mirrors the home helmet so the two face each other. A helmet with lettering or a letter logo (the Packers' G, the Bears' C, the Giants' ny, the Chiefs, Raiders, Steelers, 49ers, Jets, Commanders, the Ravens' B, and 79 college helmets: Alabama's 14, Georgia's G, Cal, Gators, Tulsa, STATE, ...) used to stay facing the same way as the away helmet so its words wouldn't read backwards. Each now has its own left-facing picture (img/helmet/l/): the helmet mirrored, with the logo turned back so it reads right, the way the right side of a real helmet looks. The Ravens keep the bird facing forward with the B reading right. Kent State is the one exception (its K runs into the facemask in the picture), so it still faces the same way as the away helmet.
- Fix (same day): the turned-back logos kept the original's lean, so on the left-facing helmet they leaned toward the back (the Packers' G oval, the Chiefs' arrowhead, the 49ers' oval, Georgia's G, the Jets' wordmark looked off). Each one now leans the mirrored way, like the other side of a real helmet: tilted logos are measured from their shape (long ovals, wordmarks) or set by hand (Bears C 10°, Raiders 15°, Steelers 10°, Giants 10°, Commanders 8°), turned the other way, and on the flat NFL helmets only the logo's own pixels move (the shell around it is filled in, no seams). Pictures are `?v=2`.
- The scoring package's two sliding helmets face in the same way (the right one uses the left-facing picture, or a mirrored one when there's no lettering).

## Dec 6 2026: no red zone glow after a score
- After a touchdown (or a field goal from close in), ESPN's feed keeps the scoring team's ball at the try spot (the 15 or the 2) through the extra point, the commercial and the kickoff. The game glow read that as the red zone and flashed the team's two colors through the whole break (a Bears touchdown today). Now the red zone glow, and the amber for the other team near your end zone, wait from a score until the kickoff: the ball changing hands, the ball out past the 20 (an onside kick the scoring team kept), or 15 minutes. The glow stays on the steady lead / tie / behind color in between. Same for premier games.

## Dec 6 2026: the Commanders helmet gets the sticker edge
- WSH was the only NFL helmet without the sticker look: the set's Washington helmet still has the old logo, so it uses its own picture of the current burgundy W. It now has the same white sticker edge and dark outline as the other 31 (the college sticker treatment). A fully flat cartoon version came out blotchy because of the photo's dark shading, so the helmet keeps its picture inside the edge. The NFL helmet links moved to `?v=3` so the TVs fetch the new picture.

## Dec 5 2026: college timeouts from ESPN's own count
- The matchup screen and score cards counted college timeouts from the play-by-play, which lists some twice or ones that weren't charged (UCLA at Indiana, Big Ten title game: the plays showed five Indiana timeouts in the first half, and the screen showed Indiana with 2 left in the 3rd when ESPN had 1). College now uses ESPN's scoreboard count, and the play-by-play only when that's blank or reads 0 for both mid-half. A play-by-play with more than 3 in a half is never used. The NFL keeps the numbered play-by-play first ("Timeout #2 by CHI"), since the scoreboard can lag a play behind.

## Dec 5 2026: TVs find the tablet again right after it restarts
- When the tablet restarts (./start.sh, an update), each TV's line to it dropped, and a TV that gave up waited longer each time (up to 15 minutes, a rule meant for ntfy.sh's limits). Through the tablet it now tries again within a minute, says "here" to the remote after every reconnect, and the 5-minute check-in reopens a line that's down. Before this, the remote could show a TV as not heard from for 15 minutes or more after a restart.

## Dec 5 2026: the glow follows the game you hold with the remote
- Any game you hold with the remote gets the leader-color glow, even one that isn't a premier game (a close finish, an upset, a regular-season game), and it comes ahead of your teams' games while you hold it. When the hold ends, the glow goes back to your team's game or the premier game.

## Dec 5 2026: pick which lights glow
- New setting glow_lights: the lights that do the game glow (your teams, premier games, pregame and postgame). The rest do only the shows (touchdowns and fight songs, scores, wins, milestones). Empty = every light, as before.
- Set it on the tablet: python fancave_lights.py glowlights 192.168.1.101  (the last number works too: glowlights 101; back to all: glowlights all), then ./start.sh.

## Dec 5 2026: the game glow follows premier games
- When none of your teams is playing, the game glow follows a premier game in the colors of the team in the lead, and switches the moment the other team goes ahead. Premier games: the game you hold with the remote, NFL prime time (Thursday, Sunday and Monday night), bowls and the Playoff, conference title games, and title series (NBA Finals, Stanley Cup Final, World Series).
- Tied: both teams' colors trading slowly. A team in the red zone: its colors back and forth. A close finish: the leader's color pulsing faster (tied: both colors, faster).
- Your teams still come first; with several premier games on, the glow takes the game you hold, then the biggest (prime time, the Playoff, a title game), then the closest score. The remote's Game glow button turns both off; "glow_big_games": false in lights.json turns off just this part.

## Dec 5 2026: Kasa light strips join the shows
- A Kasa light strip (KL400 / KL420 / KL430) that the bulb library takes for a plain bulb (its firmware leaves out the strip length it looks for) failed every change with "module not support". The lights now send it the strip's own commands, so it plays the shows with the bulbs.

## Dec 5 2026: lights setup won't save a login Kasa turns down
- If the color lights all turn down the email / password during setup, setup says so and saves nothing (the lights keep the login they had). It used to save it anyway, and every bulb then failed with "Device response did not match our challenge".
- The setup list marks those lights "(wrong Kasa email / password?)", and the pick question says to leave out a porch or outdoor light.

## Dec 5 2026: touchdowns to the fight song
- NFL and college touchdowns now play to the scoring team's fight song instead of the standard dance: the song's opening line, then its beat (tempo and feel: march, hoedown, waltz, swing, rock, drum, chant, HBCU band swing), then the finish, about 11 to 15 seconds.
- Fight songs published in 1930 or before are in the public domain, and those play their opening line's rhythm: Michigan, Notre Dame, Wisconsin, USC, Michigan State, Ohio State, Minnesota, Purdue, Oklahoma, Navy, Army, Texas A&M, Georgia Tech, Georgia, Alabama, Tiger Rag (LSU, Clemson, Memphis), Texas, Illinois, Northwestern, Indiana, Nebraska, Washington, California, and the Saints. Newer songs (Bear Down, Fly Eagles Fly, Rocky Top and others) get their tempo and feel only. Fan chants: E-A-G-L-E-S, J-E-T-S, Who dey, Bear down, the Hog Call, the Skol clap.
- All 32 NFL teams and about 90 schools (Power 4, Notre Dame, the service academies, HBCUs) are listed; any other school gets a standard fight-song march in its own colors. Ronaldo's goals keep the dance. Turn it off with "fight_songs": false in lights.json.
- Try one: python ~/fancave-lights/fancave_lights.py test fight michigan  (or: test fight bears, test fight nfl MIN)

## Dec 5 2026: the channel stays up during live games
- The remote's Today's games shows the channel under the clock while a game is live, not only before it starts. The Bears / USC / Badgers buttons show it too ("live · FOX").

## Dec 5 2026: the SWAC title game and the Celebration Bowl
- The FCS · D-II tab gets an HBCU FOOTBALL section: the SWAC Championship and the Celebration Bowl (the SWAC champion vs. the MEAC champion), with score pages and a crawl stretch, the same as the FCS playoffs. Any other FCS game in December that isn't a playoff game counts too (those are the only two), so it works even if ESPN's game note is worded differently. The MEAC has no title game; its champion plays in the Celebration Bowl.
- The tab names the divisions that have games up (today: FCS · HBCU).
- Red zone includes them: the matchup screen's red-zone mode (and its pick of the best football game on) looks at the FCS playoff games, the SWAC title game and the Celebration Bowl too, refreshed every 20 seconds like the FBS games, and their cards get the red-zone tag.
- The remote's Today's games lists FCS playoff games and these HBCU games (tagged FCS / HBCU), and tapping one puts it on the TVs (the TVs look in ESPN's FCS scoreboard for a pick they can't find in the FBS one).

## Dec 5 2026: your teams at the top of the remote
- A YOUR TEAMS card opens the remote: your teams' games today, live first, then upcoming, then finals (green for a win, red for a loss). Each shows the score, the clock and the channel; in football, who has the ball, down and distance, and a RED ZONE tag; Wembanyama's line in Spurs games and Bedard's in Blackhawks games (every minute while live); Ronaldo's goals in Al Nassr games.
- The game on the TVs (held by the remote) shows ON SCREENS. Tap a game to put it on the screens picked below; tap the one that's on to put every screen back to normal. Al Nassr games are listed but can't be sent to the TVs.
- Teams without a game today show their next game this week (one scoreboard fetch per league every 15 minutes), and in-season teams with no game in the next 7 days are listed in one line. The card hides itself when none of your teams plays this week.
- Wisconsin basketball is gold on the remote now too, the same as on the TVs.

## Dec 5 2026: screens check-in on the remote
- Through the tablet, every TV and the lights check in every 5 minutes, and the tablet keeps each one's last check-in (GET /hub/status/<channel>).
- The remote lists every screen as soon as it opens, even one that's off, one entry per screen (a reloaded TV no longer shows twice). A screen it hasn't heard from in 12 minutes turns red: "Last heard from 2 hr ago. Check that it's on and showing the ticker." For the lights it adds the start.sh tip.

## Dec 5 2026: milestone light shows
- Wembanyama: 10 blocks, a triple-double, or a round-number career mark (every 100 blocks, 1,000 points, 500 rebounds) in a game: about 10 seconds of white "swats", ten strikes and a silver chase. Two at once play as one show.
- A Bears franchise single-season record broken during a game (passing, rushing, receiving yards, sacks): about 13 seconds of gold and Bears colors.
- Ronaldo's 1,000th career goal: the once-ever show, about 75 seconds (gold pulses, a white SIUUU strobe, Al Nassr yellow and blue, a Portugal wave, gold rain, a long gold glow). Every other Ronaldo goal still gets the touchdown dance.
- The lights read the career and season numbers from data/trackers.json (through the hub) and the live box score every 30 seconds while the Spurs or the Bears play. Each milestone plays once (kept in milestones-done.json); movie night and quiet hours apply. Try them: `python ~/fancave-lights/fancave_lights.py test wemby` (or `bearsrec`, `cr7k`). Off with "milestones": false.

## Dec 5 2026: Wemby Watch
- On Spurs game days (6 hours before to 3 hours after), a WEMBY WATCH screen joins the main ticker's loop: his live line tonight (points, rebounds, blocks, assists, from the box score every minute), what he's close to (a double-double, a triple-double, 10 blocks, the next career milestone), his career milestones with tonight added, and his season averages. Along the bottom: Bedard (this season, the next career goal milestone), and a Bears record watch only when a Bear is on pace for a franchise single-season record (passing, rushing and receiving yards, sacks).
- From a new job, tools/trackers.py (every 2 hours, data/trackers.json): ESPN for Wembanyama and the Bears, the NHL's own stats for Bedard, and Ronaldo's goal count for the lights. `?wemby=0` turns the screen off; `?wemby=1` shows it any day.

## Dec 5 2026: pregame, postgame, and light controls on the remote
- Pregame: 30 minutes before your team's game the bulbs fade (over 20 seconds) into a soft glow in its colors, then the kickoff show and the game glow take over. Off with "pregame": false.
- Postgame: after a win (once the win show has played) the bulbs go full team color, then ease back to normal over a minute; after a loss, one slow fade back. Off with "postgame": false.
- The remote's Lights row has Movie night (no shows or glow for 4 hours, or until you turn it off), Quiet 11PM-7AM (everything plays at 35% brightness overnight; on by default), and Test flash (the touchdown dance in Bears colors), next to Game glow.

## Dec 5 2026: the Heisman time, by itself
- The Heisman card now has the time: Saturday, Dec 12, 7 p.m. ET (6 p.m. on the TVs' clock) on ABC.
- From now on the ticker reads the start time and channel from ESPN's college football headlines during Heisman week ("...Saturday at 7 p.m. ET on ABC"), so it updates itself if it's announced or changes, without anyone typing it in.

## Dec 5 2026: the touchdown dance (lights)
- Every touchdown the lights show (your teams, the big games, and the game you're holding with the remote) and Ronaldo's goals now make the bulbs dance instead of flashing together, each bulb its own part, about 15 seconds: a white pop, your team's color chasing from bulb to bulb, neighbors trading colors, big slow fades, a faster bounce, and a white-and-color finish. Field goals, home runs and other quick scores keep the quick flash. Try it: `python ~/fancave-lights/fancave_lights.py test bears dance`. Off with "dance": false in lights.json.

## Dec 5 2026: lights fix
- The game-glow change broke every light show (a missing line: "name 'Module' is not defined"), from when the tablet picked it up this morning until this fix. Fixed and tested with a stand-in for the bulbs.
- A Kasa device that isn't a light (a plug, a switch) is now left alone quietly instead of filling the log with errors; a test flash closes its connections when it's done.

## Dec 5 2026: the tablet is the hub
- The remote, the TVs and the lights stopped working through ntfy.sh this morning: the free service limits each internet address, and it kept refusing the house. Now the lights tablet carries the messages itself, on the home Wi-Fi: nothing outside can limit it.
- The tablet also serves the ticker to the TVs: http://<tablet's address>:8080/index.html (matchup.html, stats.html, remote.html the same way). It keeps a copy of every page and picture from the GitHub site (pages re-checked every minute, data every 20 seconds, pictures weekly), so a TV keeps working through an internet blip. Scores still come straight from ESPN.
- Pages opened from the tablet use it for messages automatically; opened from GitHub, they still use ntfy.sh. The lights log says the addresses when it starts ("hub: on ..."). Off with "hub": false in lights.json; another port with "hub_port".

## Dec 5 2026: the remote updates itself
- The phone remote kept showing its old page when saved to the home screen. It now checks for a newer version when it opens, when you come back to it, and every 10 minutes, and reloads itself into the new one (your code is kept).

## Dec 5 2026: the year in review
- New Year's Day (and the morning of Jan 2), two screens lead the loop: 2026 IN REVIEW · THE YEAR'S CHAMPIONS (Indiana, the Seahawks, Michigan, the Knicks over your Spurs, the Hurricanes, Spain, the Brewers, the Valkyries; your team's final in gold), and YOUR TEAMS' YEAR: each favorite's record in every game it played in 2026 (both seasons for the leagues that cross New Year's), its postseason, and its biggest win.
- Your teams' year comes from ESPN's team schedules, read once that morning and kept for the day. The champions list is written in each year. `?review=0` turns it off; `?review=1` shows it any day.

## Dec 5 2026: what's at stake (matchup screen)
- Your team's game on the matchup screen gets a strip across the top, before and during the game: the seed as it stands right now (every game on today counted as if it ended now), the seed with a win and with a loss, and ESPN's playoff chances (FPI). For example: AS IT STANDS 6 SEED · WITH A WIN 2 SEED · WITH A LOSS 6 SEED · PLAYOFF CHANCES 81%.
- The NFL from week 9; the NBA, MLB and WNBA once their playoff picture is up; college football shows ESPN's Playoff chances in the regular season. Seeds by record, with ESPN's order breaking ties. `?stakes=0` turns it off.

## Dec 5 2026: transfer portal tracker
- Recruiting gets a portal screen for USC and Wisconsin: who's coming in (stars, position, eligibility, the school he's leaving), who's leaving (and the school he lands at, once he picks one), the counts, and the latest portal moves. It runs from mid-December through February whenever anyone's moving, even when the other recruiting screens are off; the remote's RECRUITING button shows it too.
- The recruiting feed (and each class screen's LATEST) now includes PORTAL IN, PORTAL OUT and LANDS moves for your teams.
- From CollegeFootballData.com's portal list, in the same job as the recruiting data (every 30 minutes during the Jan 4 window, every 6 hours otherwise; it needs the CFBD_API_KEY secret). The window's opening is also on the calendar screen.

## Dec 5 2026: On the Calendar
- A new screen once a loop: the next six big dates within 75 days, each with a countdown (days, then hours on the day), the date and time on your TV's clock, and the channel. Your teams' dates are gold (Texans at Eagles on Christmas Eve, Packers at Bears and Spurs at Knicks on Christmas Day), and the Playoff rounds too once USC or Wisconsin is in the field.
- This season: the CFP first round (Dec 18-19), quarterfinals (Dec 30 and Jan 1), semifinals (Jan 14-15) and the title game (Jan 25, Las Vegas); NFL and NBA Christmas; the Winter Classic (Dec 31, Avalanche at Mammoth, Salt Lake City); February signing day (Feb 3); Super Bowl LXI (Feb 14, SoFi Stadium). Times as announced; the Winter Classic and the Super Bowl show the date only until a time is set. `?calendar=0` turns it off.

## Dec 5 2026: remote scenes
- BEARS GAME, USC GAME and the new BADGERS GAME now set up the whole room in one tap: every screen on that game until the final (each screen goes back to normal by itself 15 minutes after it ends; the lights' hold ends then too). The Send to / For choices are for picking other games.
- COLLEGE SATURDAY: the main TV back on its usual rotation, the side TVs on USC or Wisconsin while one is playing (until the final), or on the red zone when neither is.
- BACK TO NORMAL is unchanged: every screen and the lights back to everything.

## Dec 5 2026: game glow (lights)
- While one of your teams plays, the bulbs glow low in its colors: brighter ahead, softer tied, dim behind. Football: its two colors trade back and forth in the red zone; amber breathes when the other team is in your red zone. A close finish (last 2 minutes, or overtime / extra innings) pulses. Shows still play on top, and the glow comes back after.
- When the game ends, the bulbs go back to exactly how they were. Two of your teams at once: the one you're holding with the remote, else the NFL first.
- The phone remote's Lights row has a Game glow ON/OFF button (saved on the tablet). `glow_brightness` in lights.json sets how bright it gets (60 by default).

## Dec 5 2026: live playoff picture and clinching lines
- Playoff Picture (NFL, NBA, WNBA, MLB): while games are on, it re-seeds as if the current scores were final ("LIVE if current scores hold"). Teams that are playing show their score (green ahead, red behind); arrows show who moved up or down, and IN / OUT who moved into or out of the playoff spots. A tie on record keeps ESPN's order (its tiebreakers).
- NFL: a CLINCHING section for your teams (Bears, Eagles): the division magic number (your wins + the rival's losses) and how many more wins lock up a playoff spot with no help. Worst case, with no tiebreakers counted, so the real number can be smaller; ESPN's clinch marks win when it has them.

## Dec 5 2026: Illinois schools
- Any Division I school in Illinois in the college football or basketball Top 25 (Illinois, Northwestern, Northern Illinois, Illinois State, Loyola Chicago, DePaul, Bradley…) counts as one of your teams while it's ranked, on the screens (`?illinois=0` off) and the lights.
- Lights: Illinois and Northwestern in any bowl or Playoff game get the your-team show (their scores and the win), ranked or not.

## Dec 5 2026: championship weekend, Selection Day, bowls, the Heisman; more for the lights
- CFP bracket: once a conference title game is played, its winner gets the automatic bid (an unranked champion too, seeded last, NR), not just the league's highest-ranked team. After the committee's final ranking it says "The field · Selection Day".
- Selection Day: when one of your college teams is in the field, the main TV gives it a 15-second full-screen moment (IN THE PLAYOFF, the seed, the first game) once, and tells the lights (through the phone remote's channel) to play a show in its colors.
- Your bowl / Playoff game: a card in the rotation (December and January) from when it's set to kickoff: the bowl or round, the opponent, when, where, the channel, a countdown. `?bowl=0` off.
- The Heisman: Heisman week, the ceremony (Sat Dec 12, ABC; start time to be confirmed) and the finalists from ESPN's headlines; then the winner for a day. `?heisman=0` off.
- Wisconsin basketball is a favorite now: its games are always in the college basketball feed (ranked or not) and get the gold treatment.
- Lights: Ronaldo's goals for Al Nassr (yellow and blue); UFC main events and a title co-main (the winner, a knockout or submission bigger) and boxing main events when the result is posted; a game you hold with the remote in the WNBA, Premier League or Champions League; Top 10 vs Top 10 college football games; Wisconsin basketball (a win); the Selection Day show. WWE has no live results feed, so it stays off the lights.

## Dec 4 2026: the lights and conference title games; is the remote connected to the lights?
- Lights: every college football conference championship game now counts as a big game (kickoff and scores flash, either team), like bowls.
- The phone remote's Screens list says when the lights aren't connected to it (no `remote_code` in the tablet's lights.json), since then a game you hold won't flash; the lights program also says so in its log at start.

## Dec 4 2026: every college football game on the phone remote
- A remote pick outside the Top 25 now keeps its score live on every screen it's sent to (main, matchup, stats): each screen follows the game on its own, refreshed with the scores (every 30 seconds while it's on). Before, the screens used the bottom bar's all-college list, which only refreshes every 2 minutes, so the side TVs looked stuck.
- The remote listed only Top 25 college football games and yours. Every other FBS game is now under **More college football** (live first; open by itself on a light day), like college basketball. The screens fetch any of them when picked.

## Dec 4 2026: where to watch fights; SIUUU!
- Fights show where to watch too: UFC from ESPN's listing (Paramount+), boxing when the event's write-up names the service (DAZN, Prime Video, Netflix, Paramount+, ESPN+…), WWE premium live events on ESPN and Saturday Night's Main Event on Peacock. On the fight cards, the bottom bar and the Star Matchup tale of the tape.
- Ronaldo's goal celebration says SIUUU! and uses his celebration from your photos (img/cr7/): the jump and landing one visit, the roar the next (`?c7siu=0` for the plain version).

## Dec 4 2026: a goal celebration on the Chase to 1K board
- When Ronaldo (or Messi) has scored in the last 24 hours, his board opens with a celebration each time it comes up: GOAL slams in over light rays and confetti in his colors, the count ticks over to the new number, then the goal's details (number, opponent, minute, day) and how many to go, about 7 seconds before the board shows. Through 72 hours the new pip glows gold and a "GOAL! #988 · Dec 4" badge stays up. Based on when he scored, so a TV reload doesn't lose it. `?c7celebrate=0` turns it off.

## Dec 4 2026: ESPN's playoff chances moved
- The real reason USC stayed in: ESPN's college team list sometimes comes without the header that lets a TV's browser read it, and the playoff chances needed it for team names, so they came up empty. Names now come from the conference standings when that list is blocked, so the chances (and Boise's spot) don't depend on it.
- ESPN moved its Football Power Index numbers (playoff chances, FPI) to a new spot in its feed, so the CFP Chances screen, the NFL power rankings and the bracket's Group of Six pick had gone empty. All three read the new spot now, so Boise State takes the 12th seed and USC is bumped.

## Dec 3 2026: CFP bracket, the Group of Six bid when none is ranked
- 2026 rules: the four Power Four champions and the best Group of Six team get automatic bids, seeded straight by ranking. When no Group of Six team is in the Top 25 (Boise State after its second loss), the bracket now still gives that bid to the Group of Six team with the best playoff chance (ESPN FPI), as the last seed, marked NR, bumping the 12th-ranked team (USC this week).
- Dec 4: STAR MATCHUP turned on (`?stars=0` turns it off on a screen). The matchup screen's STAR MATCHUP is fed by a daily job (tools/stars/stars.py) that picks each game's stars and finds freely licensed standing photos.

## Dec 3 2026: every college basketball game on the phone remote
- The remote's game list now has a **More college basketball** section under the Top 25 and your teams: every Division I game today, live ones first (open by itself on a light day, a tap to open otherwise).
- A screen can now put up any game you pick, not just the ones it already carries: it finds it in the bottom bar's all-of-college list or fetches it from ESPN, and keeps its score fresh while your pick holds.

## Dec 3 2026: where to watch, and flags only while you're watching
- Upcoming games show their channel or streaming service from ESPN: on the game cards ("12:00 PM · FOX"), in the bottom bar, on the big screens and matchup screen (as before), on the stats screen, in the Wire Wrap's next-game lines, in the CR7 / Messi next match, on UFC cards and in the phone remote's game list. Up to two national ones ("ESPN / ABC", "CHSN / ESPN+"); a local channel only for your own team (a Detroit station is no help in Chicago). `?tv=0` turns it off.
- Penalty flags: a flag drops only when the penalty happens while that game is on screen. Coming back to a game no longer replays the last flag thrown while it was away.

## Dec 3 2026: the halftime show
- At halftime of an NFL or college football game, the matchup screen turns into a halftime show that loops until the second half: a title card (score, records, a one-line story of the half, a countdown to the 2nd half), SCORING DRIVES (each scoring drive, with a replay of one drive on the field, play by play), TOP PLAY (the play that moved the win probability most, the player's photo or an ESPN clip photo, the half's other big plays), STAR OF THE HALF (best line of the half, with who else stood out) and WHAT TO WATCH (who gets the ball, the half in numbers, on-pace numbers and the key stat).
- All from ESPN's game summary; the countdown runs from the last first-half play (about 13 minutes in the NFL, 20 in college). `?htshow=0` turns it off; `?htshow=test` shows it for any football game. Basketball and hockey versions are next.

## Dec 3 2026: CR7 / Messi tab only around a match
- The Ronaldo / Messi tab and its screens show only when one of them has a match in the next 24 hours, is playing now, or kicked off in the last 14 hours (the match plus 12); a goal keeps that player up for 72 hours. Each player's own screen follows his own schedule; the race, career replay and trophy case show while either one is up. The bottom bar still carries both counts every day. `?cr7=always` brings back the every-day tab.

## Dec 2 2026: hockey on the matchup screen
- During and after a hockey game the matchup screen shows three panels under the score (and a period-by-period line score under the clock), all from ESPN's play-by-play, which places every play on the rink:
  - SITUATION: a POWER PLAY box in the team's colors counting down the advantage (from the penalties' times; a power-play goal ends a minor), 5 ON 4 / 5 ON 3, who's in the box and for what; 4 ON 4 or EVEN STRENGTH otherwise; shots on goal; each goalie's saves and save %.
  - THE RINK: this period's shots on goal (dots), misses and blocked shots (rings) and goals (G), in team colors, the newest one pulsing, each team's attacking end marked (the teams switch ends every period); under it the latest shot, goal or penalty with the time left.
  - SHOT ATTEMPTS by period (team-color bars) and in the last 5:00, then faceoff %, hits and power plays.
- `?hockey=0` turns it off. Not shown: a pulled goalie (ESPN's feed doesn't say until an empty-net goal).

## Dec 1 2026: remote focus for the lights, and a big screen for your pick
- A game sent from the remote to the main TV gets a full big screen with its own YOUR PICK tab (plays, stats and leaders loaded like any big screen), even a game that normally only has a card; it goes away when the hold ends or you tap BACK TO NORMAL.
- The lights follow the remote: with `"remote_code"` in `lights.json`, the lights program listens to the remote's channel too. While a game is held, it flashes only for that game (watched even if it normally isn't: any league, both teams) plus your own teams' games (`"focus_keep_my_teams": false` for only the pick); everything else is skipped until the hold ends or BACK TO NORMAL. The lights answer the remote's Refresh and show up in its Screens list ("Only KC @ DEN + your teams" / "Your teams + big games").

## Dec 1 2026: phone remote
- `remote.html`, a home-screen web app: today's games (NFL, college football with ranked teams and yours, NBA, men's college basketball, NHL, MLB in season; live first, your teams in gold) to put on every screen, the main TV or the side TVs for 1 / 5 / 15 minutes or until you say; Bears and USC game buttons; the Wire Wrap or RECRUITING on the main TV; red zone on / off / auto for the matchup screen; BACK TO NORMAL; and a live list of the screens listening, what each shows and whether it's held.
- The TVs listen on a private ntfy.sh channel (`fancave-remote-<code>`), turned on by `&remote=<code>` in a TV's link and remembered on that TV; the code is never in the repo. One connection carries both the lights' channel and the remote's. While the remote holds a screen, kickoff jumps, crunch time, touchdown jumps and the lights wait; a small REMOTE tag shows how long is left. Old notes replayed after a reconnect are judged by ntfy's clock, so a TV with a wrong clock still works.

## Dec 1 2026 cleanup
- Safety net: the TVs check that a new version's script parses before they reload to it (a broken edit can't black them out; they keep the version they have), and a GitHub check (`.github/workflows/check.yml`, `tools/check/smoke.js`) loads every screen in a real browser after each change and emails the repo owner if one throws an error.
- Retired: highlight clips (paused since Nov 8: no TV browser here played them well) and sound. The big screen still borrows a new ESPN clip's photo and headline (`?panelphoto=0` off).
- `help.html` (or `?help`): every option with what it does and its default, read live from index.html, plus a box that explains any TV's link.
- README split: this file keeps the history; the README is a short guide. The old `mockups/` folder is gone (the NFL Draft mockup is in the history, see Ideas).
- The matchup and stats screens no longer download the high school and recruiting data they never show.

## Features, as built

Full-screen live sports scoreboard, shown on an HP monitor through a Chromecast (and works on TVs and other screens too).

Live page: https://justright21-ace.github.io/sports-ticker/

Data (both free, no API key):
- ESPN scoreboard feed (main source for every league)
- SportsBlaze: backup for NFL, NBA, MLB, WNBA if ESPN can't be reached
- ESPN scoreboard feed: NCAA football, UFC + PFL main card fights for the COMBAT tab (also NCAA men's basketball and NHL), the Premier League and Champions League, and the PGA Tour
- TheSportsDB (free key): major boxing cards on the COMBAT tab (scheduled time and result; no live round-by-round)

Each card also shows the opening spread and over/under (DraftKings, via ESPN) when available.

Options go on the end of the address:
- Favorites are set per league in the CONFIG block (Bears, Eagles, USC, Wisconsin, Spurs, Bulls, White Sox, Blackhawks)
- Every USC or Wisconsin football game gets the primetime-style game-day screen and its own tab, kept 30 minutes after the final (`?gameday=0` turns it off, `?gamedayafter=45` changes the minutes)
- Bears and USC games are must-watch: always a big screen (Bears even on a primetime Sunday), held 5 minutes at a time while live (30 seconds at halftime), with the score, plays and stats re-checked every 10 seconds instead of 30. Animations always finish before a refresh redraws the screen. `?fast=0` goes back to 30-second updates
- One-game NFL nights (a lone Monday or Thursday night game): the game shows only on its primetime screen, and the NFL tab shows the AFC/NFC standings and the NFL league leaders, top 5 in each, on two screens: passing & rushing (passing yards, passing TD, QBR, rushing yards, rushing TD) and receiving & defense (receiving yards, receiving TD, sacks, interceptions). QBR comes from ESPN's QBR table; if that can't be reached, passer rating stands in. The leaders refresh every 30 minutes and right after any NFL game goes final; the heading shows the time they were fetched ("as of 10:52 PM"). Days with more than one game, Thanksgiving included, are unchanged. `?onegame=0` turns it off
- Primetime inactives: in the 3 hours before an SNF/MNF/TNF kickoff, the primetime tab plays a 30-second sequence: a title card with both teams, then each team's logo panel and its inactive players (number, position, name). Uses the official inactive list when ESPN's game feed has it (about 90 minutes before kickoff); before that it shows the players ruled OUT on the injury report, labeled RULED OUT. `?inactives=0` turns it off
- Video review: when the newest play says a play is under review (booth review, coach's challenge, instant replay, hockey video review, baseball challenge) and there's no result yet, the game gets a pulsing yellow REVIEW tag on its score card and VIDEO REVIEW next to the clock on its big screen and the matchup screen, until the next play (a timeout during the review doesn't end it). The result still gets its own banner. Only as good as what ESPN's play-by-play says. `?review=0` off
- Buzzer beater (NBA, WNBA, men's and women's college basketball): when the last basket of a quarter, half, or the game goes in with 0.5 seconds or less left (free throws don't count), the game's score card, its big screen and the matchup screen show a BUZZER BEATER animation (red 0.0 clock, flashing rays, the shooter's photo) for 90 seconds; GAME-WINNING when the shot won it. Checked from ESPN's play-by-play in the last 35 seconds of a period and the few minutes after it ends. `?buzzer=0` off
- Game-winning field goal (NFL and college football): when the game's last score is a field goal that put the kicking team ahead, kicked with 5 seconds or less on the 4th-quarter clock, or a walk-off kick in overtime, the card, the big screen and the matchup screen show GAME-WINNING FIELD GOAL (red 0:00 or OT clock, rays, kicker, distance, the kicker's photo) for 90 seconds. On the big screen and the matchup screen it opens with the kick itself: the ball tumbles end over end through the uprights, the posts flash and IT'S GOOD! slams in, then the banner. Only game-winners; checked from ESPN's scoring plays right after the game goes final. Same `?buzzer=0` switch (`?motion=0` skips the kick). Missed field goal that loses the game: if the game's last field goal try is missed or blocked with 10 seconds or less in the 4th quarter (or in overtime), the kick would have tied or won it, nobody scores after, and the kicking team loses, the same screens show the kick going wide right/left, short, off the upright (the post shakes) or blocked, then NO GOOD! (or BLOCKED!) and NO GOOD! <winner> WINS! — no kicker photo. A miss with the game tied that just sends it to overtime doesn't count. Both celebrations play once per visit to the screen; a data refresh while it's on doesn't restart them
- When no primetime game (SNF/MNF/TNF, World Series) is on the board that day, your other teams (Bears, Eagles, Spurs, Bulls, Blackhawks, White Sox) get their own tab and big screen too, with basketball and hockey versions (leaders, team stats, periods, GOAL! banners). `?favscreen=0` turns it off The Eagles (`CONFIG.alwaysScreen`) keep their big screen on primetime days too, like the Bears, but without taking over the way the Bears do.
- The Blackhawks have to earn their own tab and big screen: only once they're above .500 (more wins than regulation losses) or after the NHL All-Star break (the date in `CONFIG.playoffPictureFrom.nhl`), whichever comes first. Until then their games just show with the other NHL games. `?hawksgate=0` turns the rule off
- Injury reports: each team's side panel on the big screens lists who's out / doubtful / questionable (day-to-day in NBA/NHL) before the game and who's out during it (trimmed to fit the screen), and the bottom bar has an INJURIES segment for your teams' games today. Injured reserve is left off. `?injuries=0` turns it off
- League logos in the bottom bar: league logos replace the league names in the bottom bar's labels (e.g. just the NFL logo, or [logo] INJURIES) and next to each headline, on a small light disc so dark logos show. College football and basketball use the NCAA football / basketball logos saved in `img/` plus CFB or CBB (if a file can't load, a drawn football / basketball icon shows instead); COMBAT (UFC + PFL + boxing) keeps its name. Logos come from ESPN like the team logos; if one doesn't load, the league's name shows instead. `?leaguelogos=0` goes back to names only
- League logos in the top bar too: the league tabs show logos instead of names (the primetime tab like MNF stays as text). The COMBAT logo follows what's on: an octagon marked UFC or PFL for MMA, a boxing glove for boxing, a wrestling ring for WWE (live event first, else the next one)
- WWE on the COMBAT tab: premium live events only (Survivor Series, Royal Rumble, WrestleMania, NXT's PLEs…) plus Saturday Night's Main Event, from TheSportsDB like the boxing cards. Weekly shows (Raw, SmackDown, NXT, Main Event, Speed) are skipped
- WWE match card: for each WWE premium live event within two days, the COMBAT tab adds a screen listing the matches on the card (stipulation in gold, sides split by a red "vs."), read from the event's Wikipedia page. Finished matches turn into "Winner def. Loser" with the match time and a gold edge, and the heading counts how many are done. Checked every 10 minutes on the day, every 3 hours before. `?wwecard=0` turns it off
- Matchup screen, timeouts and challenges: live football games show each team's TIMEOUTS (the bars plus the number) and CHALLENGES left under the team name. Challenges follow the 2026 rules (NFL and college alike): 2 a game, a 3rd for winning either of the first two, counted from ESPN's play-by-play ("CHI challenged ... REVERSED"). The challenge count dims when a team can't challenge right now (no timeouts left, or the NFL's last 2 minutes of a half / overtime, booth reviews only). Basketball's timeout dots get the number too
- Matchup screen, red zone for the rest of the football season (Nov 29 to the Super Bowl, Feb 14 2027): whenever NFL or college football is live, the matchup screen works like the RedZone channel: whoever's inside the 20 (closest to the goal line first), staying through the drive and ~25 s after for the score, then the next. Nobody inside the 20: the best live football game, the Bears / USC first, staying on it until a drive gets close. No football on: the usual picks. A one-day switch (MU_ONCE) still wins. `?redzone=0` off
- THE WIRE WRAP (on since Nov 29): a rundown in place of the normal rotation. Morning Wrap (6-10 AM, the last 24 hours; an NFL game or one of your teams' games interrupts it) and Nightcap (after the night's last game till 2 AM, just tonight). Screens: the night in numbers (games, upsets, overtimes, records / close finishes, your teams' results) -> your teams, always first, win or lose (score in team colors or a toned-down FINAL, the headline, their best stat line, streak, standings or poll spot, ESPN's recap line, next game) -> around the leagues (each sport that played: a label like CHAOS / SHAKE-UP / CHALK / STATUS QUO / LEADERS STUMBLE / UPSET SUNDAY / PLAYOFF RACE / EXTRA TIME, a headline and 2-3 sentences written from the results, the results behind it, plus rankings movement after a new poll, streaks or the NFL wild-card race) -> Top 5 moments counted down (upsets by spread or ranking, overtime, nail-biters, postseason) -> big performances (300-yard / 4-TD passers, 150-yard rushers and receivers, 35-point and triple-double nights, hat tricks) -> news (firings, season-ending injuries, trades, records) -> today's must-watch games with the lines. All from ESPN (scoreboards, standings, polls, news). On the schedule on every main-ticker TV (not the matchup screen); `?wrap=0` turns it off on one TV, `?wrap=morning` / `?wrap=night` previews one any time
- Quiet sports drop off (Nov 29): a sport with nothing live, nothing starting in the next 72 hours and no result from the last 12 hours gets no tab at all, not even its standings / rankings screens (the UFC tab between events, college football early in a week with no games till the weekend). It comes back on its own 72 hours before its next game. `?idlehide=0` off (or `?idlehide=48` for a different window)
- Cyber Monday theme (`?theme=cyber`, on Nov 30): a neon storefront. Navy with a faint cyan grid, cyan / magenta glitch lettering, score cards as little browser windows (fancave.wire/deals), live games glowing magenta, a red-zone trip a flashing FLASH SALE tag, finals "order confirmed", a CYBER MONDAY badge by the clock, a striped loading bar, ADD TO CART on touchdowns, a pixel shopping cart in the matchup screen's corner. All original art
- Kickoff alert: a game with its own big screen (NFL primetime and special days, your teams' game days, featured / pinned games, bowls, title-series games) about to start. 5 minutes out the ticker switches to its screen and stays through the start; the start time in the score band becomes a flashing countdown and a gold frame pulses around the screen (flashing gold / red in the last minute). The last 10 seconds count down in big numbers, then KICKOFF (TIP-OFF, PUCK DROP, FIRST PITCH) slams on over both teams' colors with the channel and stadium, a ball flying across. Two games at the same time get theirs one after the other (the Bears / USC first). The matchup screen does the same on its own game. `?kickoff=0` off, `?kickoffmin=10` starts it 10 minutes out
- Record alert: ESPN's news for the NFL, college football and basketball, NBA, WNBA, MLB, NHL, Premier League and Champions League is checked every 10 minutes. A story saying a record was just broken or tied (league, national, conference or all-time: "sets NFL record", "breaks Big Ten single-season TD record", "most goals in NHL history") flashes a full-screen RECORD BROKEN / RECORD TIED / HISTORY MADE screen for 14 seconds, with the player's photo and the headline, once per story. It then stays in a RECORD BOOK stretch of the bottom bar for the day. Team / school / franchise records only count for your teams. Previews and "could break", "on pace", "chasing" stories, win-loss records and record contracts / crowds are skipped. `?records=0` off, `?rectest=ncaaf|<headline>|<name>` previews one
- Kasa lights (home box, `tools/lights/`): a small program for an always-on Linux computer at home (the Pixelbook's Linux) that watches ESPN and flashes the Kasa color bulbs (KL125) in team colors: touchdowns get the long show; field goals, safeties, two-pointers, hockey goals, White Sox home runs and Bulls / Spurs wins get a quick blast. Your teams' games (only your team's scores; `"opponents": true` for both) plus the NFL's prime-time and special-day games (both teams). Talks to the bulbs over the home Wi-Fi, so it's seconds behind the play; each bulb goes back to how it was after. Install: in the Linux terminal, `curl -fsSL https://raw.githubusercontent.com/justright21-ACE/sports-ticker/main/tools/lights/setup.sh | bash` (asks for the Kasa login, which stays in `~/fancave-lights/lights.json` on that computer only; finds the bulbs; test flash; runs in the background from then on). `"delay_sec"` holds the flash back if the TV is behind. Android tablet instead (the Samsung): install Termux and Termux:Boot from F-Droid, then in Termux `yes | pkg upgrade && curl -fsSL https://raw.githubusercontent.com/justright21-ACE/sports-ticker/main/tools/lights/setup-android.sh | bash` (keeps itself awake with Termux's wake lock, restarts if it stops, starts again at power-on; log in `~/fancave-lights/lights.log`)
- Kasa lights, NFL late window (Nov 29): a day the Bears and Eagles don't play, every NFL game kicking off at 3 PM or later counts too, either team (`"nfl_late_window"`).
- Kasa lights, more (Nov 29): besides your teams' scores, the lights now also do the ticker's big games, either team (NFL prime time / special days, bowls and the CFP, World Series / NBA Finals / Stanley Cup Final, March Madness, close finishes: NFL and Top 25 college football within 8 in the 4th, national-TV NBA within 5 in the last 5 minutes; upsets: a Top 25 team or an NFL favorite losing in the 2nd half). New moments: your team winning (a white strobe, then 12 team-color changes, every sport), kickoff / tip-off (a slow pulse in both teams' colors), your defense taking the ball away (interception / fumble), a game-winner in the last 10 seconds / overtime / walk-off (a fast strobe then 14 changes), and record alerts (gold and white). Your teams always go first; a big-game show that has waited 90 seconds behind others is skipped. Each can be turned off in `lights.json` (`big_games`, `moments`). The program now updates itself from GitHub every 6 hours. `test usc win`, `test gw`, `test kick`... shows any of them
- Kasa lights → screens (Nov 30): when the lights put on a show for a game, the TVs put that game up. As each game show starts, the lights program posts a short note (league, ESPN game id, teams, what happened) to the ntfy.sh channel `fancave-wire-lights-q7m2x9`; every screen listens. The main screen jumps to the game's big screen (or the page with its card) for 40 s, then carries on; the matchup screen (and the Matchup Stats screen that follows it) switches to that game for 60 s, then back to its usual pick. Only games the ticker has count, a game in crunch time keeps the screen, and a matchup screen pinned with `?team=` stays put. `?lightsfollow=0` turns it off for one screen; `"screen_follow": false` in `lights.json` stops the notes. The channel name is public, so anyone could post to it; the worst a stray note can do is move a screen to a real game on its list.
- Any NFL game, and any college football game with a Top 25 team or a team from the SEC, Big Ten, Big 12 or ACC (or Notre Dame), within one score (8 pts) in the 4th quarter or overtime gets its own CLOSE screen, 45 seconds a time. Unranked major-conference games aren't in the Top 25 college feed, so during the season the ticker also checks every FBS game (every 20 min, every 2 min once games are on, every 30 s while one is close); those games only get CLOSE screens, they don't join the NCAAF scores tab. `?closemajor=0` goes back to Top 25 only, `?close=0` turns CLOSE screens off
- Big-screen animations (primetime, game day, CLOSE, World Series): team-color wipe as the screen arrives, the ball glides on the field, red-zone pulse, scoring banners (TOUCHDOWN / FIELD GOAL / SAFETY, lead changes, ties) with a flipping score, a two-minute-warning pulse, a FINAL stamp, and 15+ yard plays (a runner sprinting across, or a ball flying into a pair of hands). A 15+ yard play or a turnover (INTERCEPTION! / FUMBLE! / TURNOVER ON DOWNS, with a loose-ball and possession-swap animation) in a live big-screen game (sacks get their own SACK! animation too). Red zone: game cards glow red with a RED ZONE tag; big screens flash a RED ZONE badge under the team with the ball and sweep a RED ZONE alert across when a team gets inside the 20 (`?redzone=0` off), or any score in a CLOSE game, jumps the rotation straight to that game (a score that breaks a game open keeps its CLOSE screen 3 more minutes). `?motion=0` turns animations off, `?jump=0` turns off the jump
- Red-zone alert slides in and out smoothly and stays solid (it used to blink see-through, so the score flickered behind it); a light sheen glides across instead, and the RED ZONE tags breathe gently rather than blink
- Win celebrations: when the Bears, USC or Wisconsin win, their big screen jumps up at the final and plays a full-screen celebration in team colors after the FINAL stamp (again each time that final screen comes up): BEARS WIN! BEARS WIN! (navy and orange); TROJANS WIN! FIGHT ON! with the Trojan V hand sign pumping on each side (cardinal and gold); BADGERS WIN! ON, WISCONSIN! with the letters jumping around (red and white). Logo spins in, confetti falls, final score underneath; it stays up 15 seconds (confetti and chants keep going the whole time). `?celebratesec=20` changes how long, `?celebrate=0` turns it off
- UP NEXT screen: when nothing's on in the next 24 hours, instead of an empty screen it lists the Bears, USC, Wisconsin, Bulls and Blackhawks: record and standing, last result (W/L and score), and the next game (opponent, day, time, TV) with a countdown, soonest first. From ESPN's team schedules, checked hourly. `?idle=0` turns it off
- Win-probability bar along the bottom of the big screens' score band: away team's color from the left, home team's from the right, with each side's chance to win; it glides as the game swings. Before kickoff it shows ESPN's projection; it's hidden once the game is final. `?winprob=0` turns it off
- Halftime stat battle: at halftime (football and basketball) the big screen's panels give way to a first-half comparison, a bar per stat in team colors with the better number in white: total yards, passing, rushing, 3rd downs, turnovers, time of possession (basketball: FG %, 3-point %, rebounds, assists, turnovers, points in the paint). `?halftime=0` turns it off
- Player headshots (ESPN photos, small and round) on the NFL league leaders, the primetime inactives and the bottom bar's injury lists; a missing photo leaves an empty circle so the names stay lined up. `?headshots=0` turns them off
- Timeouts on the big screens: the three bars under each team are counted from ESPN's play-by-play for the current half (official/TV timeouts don't count). If there's no play-by-play, the scoreboard's numbers are used, except when they say neither team has a timeout left outside the last 3 minutes of a half (ESPN has sent 0/0 by mistake): then the bars are hidden instead of wrong. Hidden at halftime too, when both teams reset to 3
- One-off big screens: `CONFIG.pinGames` gives a game its own tab and primetime-style screen (90 s, back after every three sports while it's on) on one date, e.g. `{ date: '2026-11-07', lg: 'ncaaf', teams: ['ND', 'MIA'], tab: 'ND·MIA' }`
- College football rivalries: about 60 named rivalry and trophy games are built in (The Game, Iron Bowl, Holy War, Catholics vs. Convicts, Red River, Crosstown Showdown and the Victory Bell, Paul Bunyan's Axe, Old Oaken Bucket, Little Brown Jug, Apple Cup...). Their score cards get a gold border, a faded trophy across the card, and the line under the scores takes turns between "RIVALRY · name" and "FOR · trophy" ("WIS WINS · Paul Bunyan's Axe" after the final). On a big screen the name is in the heading, and before kickoff / after the final the middle panel shows the trophy and who takes it home. Trophy pictures: your own photos first (put them in `img/trophies/` and list them in `CONFIG.trophyImages`), else a photo from the trophy's own Wikipedia article (looked up by the screen, kept 30 days; only the trophy's own article, never a logo), else a drawn icon (cup, axe, bucket, bell, jug, cannon, hat, boot, egg, shillelagh, crossed swords). All-time series record ("Michigan leads 62–51–6"): from the rivalry's Wikipedia page (the series line in its info box, kept a week); it takes a turn on the card ("SERIES · MICH leads 62–51–6") and shows on the big screen (in the trophy box before kickoff / after the final, under the score table during the game). `?rivalry=0` turns it all off, `?trophyphoto=0` keeps the drawn icons, `?series=0` hides the records
- NFL upsets: a team favored by more than 2.5 points (the closing betting line, else the opening one) that's trailing at halftime or later gets the same UPSET screen: its own tab, 90 seconds a time, the UPSET ALERT banner ("LIONS (-6.5) TRAIL THE PACKERS BY 4"), and 15 minutes after the final if it holds. Primetime and your teams' games stay on their own screens. ESPN's scoreboard drops the line at kickoff, so a screen that came on mid-game looks the line up in that game's ESPN summary instead. `?nflupset=0` turns it off
- Highlight photo on the big screen: when ESPN posts a new clip for a football game that's on a big screen (primetime, your teams, close games, upsets), the middle panel swaps the field graphic for the clip's photo with its headline ("Josh Allen 22-yard TD run") for 15 seconds, then the field comes back. The score, both leaders panels and the quarter table stay up. Just a picture, so it works in any browser (BrowseHere too). Clips already posted when the screen first sees the game, or older than 12 hours, are skipped. `?panelphoto=0` turns it off
- Highlights: **paused** (Nov 8 2026) until a better TV browser is found; `?highlights=1` turns them on for a screen. Notes: froze on an iPad, plays on a phone / Chrome, BrowseHere pops videos out. The clip stays invisible until the video is actually moving, so the first-second stutter isn't seen. Some browsers won't start video by themselves until the page has been tapped / clicked once; then a small "HIGHLIGHTS tap or click the screen once" note shows, the screens keep rotating, and one tap lets that clip (and every later one, until the page reloads) play on its own. How it works: when ESPN posts a new highlight clip for a Bears, Eagles, USC, Wisconsin or primetime NFL game, it plays full screen with a HIGHLIGHT bar (teams + the clip's title), muted unless sound is on, up to 90 seconds; the rotation waits and carries on after. Clips play from kickoff until 12 hours after the game ends (it keeps checking the game's page for recaps after the final, every 3 minutes), and a clip posted more than 12 hours ago never plays. Clips already posted when the screen first sees a game are skipped. Only the newest 3 wait in line; a clip that won't play is skipped. Picture cards instead of video: BrowseHere (TCL / Google TV) opens every video in its own pop-up player, so by default a new clip shows as a full-screen card for 10 seconds instead: the clip's photo, HIGHLIGHT, its headline, and the teams with the score; `?hlvideo=1` plays the video instead (phones, Chrome). `?hd=1` uses the 720p files. `?hltest=1` plays the newest clip right after the page loads (your teams' games first, else any NFL / college game today), once, to see how it looks. ESPN posts clips a few minutes after the play, not every game has them, and ESPN can change or block this feed
- Sound (off unless the address has `?sound=1`, so you choose which screen makes noise): a two-tone horn when a game newly goes on UPSET ALERT, a chime for a score in a close football game, a fanfare for a Bears touchdown, and a longer fanfare when any of your teams wins. Browsers only allow sound after someone clicks, taps or presses a key on the page (a TV remote's OK works), once each time the page loads, so a small "SOUND click or press OK" note shows until then. `?volume=` 0-100 (70), quiet from 11pm to 8am (`?quiet=23-8`, `?quiet=0` never quiet), never two sounds within 6 seconds
- The field (football big screens): an angled field with alternating stripes, end zones in team colors, goalposts and yard numbers; a pin over the ball on the blue line of scrimmage, the yellow line to gain, and the last play drawn as an arc from where it started (black dot) to where it ended (a dot in the offense's color), drawing itself in. Above it a CURRENT DRIVE row: the offense's logo, Down, Start, Ball On, Plays. Drawn as one picture so it looks the same in every browser. `?field3d=0` brings back the flat field with the big down & distance
- Replay reviews: when a review reverses something that matters (a touchdown, interception, fumble, catch, a spot / first down) a red OVERTURNED banner with a replay monitor shows what changed ("TOUCHDOWN OVERTURNED · BOOTH REVIEW", "INTERCEPTION OVERTURNED · CHALLENGED BY BEARS"); a coach's challenge that fails shows CALL STANDS ("LIONS LOSE A TIMEOUT"); a booth review that just confirms the call shows nothing. A score that goes back down also gets OVERTURNED. The reversed call doesn't set off its own banner (no INTERCEPTION for a pick that was overturned), and LAST PLAY shows what stood ("After review: …"). `?reviews=0` turns it off
- Injury stoppages: while the newest play says a player was hurt ("J.Johnson was injured during the play"), the game shows a white INJURY tag with a red cross until the next snap. A timeout called during the stoppage doesn't end it. On a score card the tag takes the place of LIVE, and a small cross sits next to the injured player's team. On a big screen the tag sits under that team: "INJURY · JAYLON JOHNSON". If the team can't be told, it sits next to the clock instead. Mostly football: the basketball and hockey feeds rarely mention injuries. `?injury=0` turns it off
- Scores not updating: if nothing has refreshed for 10 minutes (Wi-Fi down, ESPN not answering, or the refresh got stuck), a yellow SCORES NOT UPDATING bar covers the bottom bar with the time of the last good update. It goes away by itself on the next good refresh. `?stale=0` turns it off, `?stale=15` changes the minutes
- New versions load by themselves: every 5 minutes the ticker checks for a new version of itself. Once the new version has shown up twice in a row, it reloads at the next screen change (never in the middle of a banner). A screen whose scores have been stuck for 15 minutes, while the page itself can still be reached, also gets a fresh start (at most once every 30 minutes). `?autoreload=0` turns it off
- Breaking news for your teams (Bears, Eagles, USC, Wisconsin, Bulls, Spurs, White Sox, Blackhawks): every 10 minutes it checks ESPN's news for each team. A story from the last 3 hours about a trade, signing, release, waiver, big injury (torn ACL, out for the season, injured reserve, surgery), suspension, transfer portal move, or a coach fired, hired or resigning slides a BREAKING banner over the top of the screen for 20 seconds: the team in its colors, the time it was posted and the headline. Fantasy, odds, previews, takeaways and other filler are skipped. Each story shows once, even after a reload. `?breaking=0` turns it off
- Bowl season: every bowl game is on the NCAAF scores screens (not just ranked teams'), labeled with its bowl ("POP-TARTS BOWL", "ROSE · CFP QTR"). College Football Playoff games get a CFP big screen (90 s while live, back after every other screen). New Year's Six bowls and bowls with a Top 25 team get a BOWLS big screen (45 s). The heading carries the full name: "NCAAF · ROSE BOWL · CFP QUARTERFINAL". USC and Wisconsin bowls keep their own game-day screens. On a live card the round or bowl tag uses its short form, so it doesn't run into the clock; squarer screens leave it off live cards. `?bowls=0` turns it off
- COMBAT icons follow the card on screen: on a night with both a UFC and a PFL card, the top-bar octagon says UFC while the UFC card is up and PFL while the PFL card is up (it used to show whichever event started first, so a UFC card could sit under a PFL icon). The bottom bar gives each promotion (and boxing) its own label. Each feed also keeps only its own promotion's events, in case ESPN's PFL list ever includes a UFC card
- COMBAT screens are titled with the event itself: "UFC 334" over "Gane vs. Hokit · Main card · Tonight", "PFL DUBAI" over "Nemkov vs. Bilostenniy · …", a boxing card by its fight ("CANELO VS MAYWEATHER", last names when the full names run long; Canelo by his one name), a WWE event by its name. The bottom bar labels each event the same way, next to its icon
- Fighter photos and flags on COMBAT cards: each fighter's photo sits in the circle next to his name, with his country's flag on its corner. UFC and PFL fighters use ESPN's headshots and flags; boxers are looked up on TheSportsDB (photo and nationality, a couple of names per refresh, remembered for 30 days), with flags from flagcdn.com. No photo: just the flag; neither: the name alone. `?fighterpics=0` turns it off
- NFL power rankings: a screen in the NFL rotation (25 s) ranking all 32 teams by ESPN's Football Power Index, ESPN's numbers-based power ranking, which updates after every game. ESPN's weekly written power rankings aren't in a data feed. Each row has the team's record, its FPI rating (how many points better or worse than an average team on a neutral field), its move since about a week earlier, and its chance to make the playoffs (IN / OUT once clinched or eliminated). The Bears and Eagles rows are highlighted. The +/- column fills in after the ticker has seen a week of rankings. `?power=0` turns it off
- Soccer: the Premier League (EPL tab) and the Champions League (UCL tab) from ESPN. Score cards with the live minute ("67'"), HT / FT, and each club's W-D-L record; both are in the bottom bar. The EPL tab ends with the Premier League table (20 clubs: played, won, drawn, lost, goal difference, points; lines under the top 4 and above the bottom 3), August to May. A soccer tab only shows while it has a game in the next day (EPL: or the table in season). `?epltable=0` turns the table off
- Golf (PGA Tour, from ESPN): while a tournament is on (from the morning of round 1 to the morning after the final round) a GOLF tab shows the leaderboard, top 20: place (T for ties), player with flag, total to par (under par in red), today's round and holes played; the leaders are in the bottom bar too, labeled with the tournament's name in the corner (a major's full name), always without the sponsor's "presented by ..." ("Arnold Palmer Invitational presented by Mastercard" shows as ARNOLD PALMER INVITATIONAL, here and on the leaderboard screen). The majors (Masters, PGA Championship, U.S. Open, The Open) and the Ryder Cup take over the tab's name (MASTERS, PGA CHAMP, U.S. OPEN, THE OPEN, RYDER CUP), sit up front with the big games, and while play is on come back after every other screen. `?golf=0` turns it off
- Part-year leagues come and go by month (`CONFIG.leagueMonths`): men's college basketball November to April, the WNBA May to October
- WNBA: during the regular season there's no WNBA tab, cards or bottom bar; a game within 5 points in the last 5 minutes of the 4th quarter or in overtime gets a CLOSE big screen (25 s, like the NBA ones, no TV rule). Once the playoffs start the whole league shows as usual. `?wnba=all` shows the regular season too
- NFL special games: any NFL game that isn't part of the Sunday afternoon slate gets the primetime treatment (its own tab and big screen, game-day pregame, inactives, 90 s while live): Sunday night, every Monday game, Thursday night, Thursday afternoon, and any Tuesday, Wednesday, Friday or Saturday game. Holidays get their own names: THANKSGIVING (all three Thanksgiving games share the tab: "Thanksgiving Football", the night game "Thanksgiving Night Football"), Thanksgiving Eve (WED), BLACK FRIDAY, CHRISTMAS (any day) and Christmas Eve. Late-season Saturday games show as SAT ("Saturday Football"). A Bears game is still must-watch (5 minutes a time). `?specialdays=0` goes back to just SNF / MNF / TNF
- Scoring package (on; `?tdfx=0` turns it off) for touchdowns, field goals and safeties (extra points and 2-point tries just flip the number; a 2-point try is no longer called a safety): on the big screen, the scoring team's animal (or helmet) leaps up out of the bottom, two helmets slide in from the sides, TOUCHDOWN drops in letter by letter in the team's colors over a glow, then the scorer's photo rises behind the word with the team logo on one side and his name on the other; about 7 seconds, in place of the flat banner
- Animal photos: the touchdown run and package use real cut-out photos of each animal (img/td/, about 570 KB in all; `?tdphotos=0` goes back to the drawings). Texans get a bull. Teams without an animal get their helmet
- College animals: the run and the scoring package use cut-out photos for college teams too, matched by the team's name (TD_COLLEGE: school-specific first, e.g. Tennessee → coonhound, Miami → ibis, SMU → pony, Arkansas → warthog, Texas A&M → steer; then the nickname, e.g. Bulldogs, Tigers, Eagles, Wildcats → bobcat). Schools without one (USC, Alabama, Ohio State, Florida…) get their helmet with the logo
- College figures: schools named for people or things get those too (Trojan, Spartan, knights, Viking, leprechaun, Cavalier, pirate, cowboy, Mountaineer, Sooner wagon, Commodore, Blue Devil, Sun Devil, Boilermaker train, cyclone, Green Wave / Crimson Tide wave …)
- College hoops tournaments (March 1 - April 12, `?tourney=0` off): the big-five conference championship games (ACC, Big East, Big Ten, Big 12, SEC) and every NCAA tournament game (First Four to the title game; not the NIT / women's / semifinals) get a big screen (MADNESS / FINAL FOUR / TITLE GAME / "ACC FINAL" tabs) and the winner's celebration: "DUKE WINS!" with the round ("SWEET 16 BOUND", "BIG TEN CHAMPIONS", "NATIONAL CHAMPIONS"), the school's animal or figure in the corners. The TV jumps to each winner once
- Holidays (`?holiday=0` off, `?holiday=juneteenth` / christmas / july4 / newyear / halloween / thanksgiving / bhm ... previews): New Year's Eve & Day, MLK Day, Black History Month (all February), Valentine's Day (hearts; takes Feb 14), Presidents' Day, St. Patrick's, Easter, Memorial Day, Juneteenth, July 4th, Labor Day, Halloween, Veterans Day, Thanksgiving, Christmas Eve & Day. A strip in the holiday's colors under the header, its name by the clock, a tint behind everything, things drifting at the edges (snow, leaves, bats, shamrocks, fireworks, stars), and a ~7 s greeting card every 15-60 min (never over a live big game or a celebration). Juneteenth: red-black-green strip, the Juneteenth flag's star and burst, fireworks, "FREEDOM DAY · JUNE 19, 1865"
- Clock check (football): ESPN's scoreboard clock sometimes jumps ahead (0:31 when it's 9:31). If it's more than ~1.5 min of game clock past the last snap in the play-by-play, the big screen and crawl use the play-by-play feed's clock, or the last snap's (`?clockcheck=0` off)
- Crunch time (every big screen: primetime, close games, upset alerts): the last 2:00 of a half / the game. Football and NBA: 2nd quarter, 4th, OT; college hoops: each half and OT; NHL: the 3rd period and OT. With only one live big-screen game the TV goes to it right away and stays until halftime / the final; with several, the normal rotation runs but a game in its last 2:00 holds 5 minutes like the Bears (`?crunch=0` off)
- NFL top performers (`?topperf=0` off): when the Sunday night game ends, a page in the NFL rotation shows the week's leaders from every finished game's box score (Thursday on): passing, rushing and receiving yards, receptions, touchdowns, tackles, interceptions, top 3 each with the leader's photo. It updates when Monday night ends and stays 24 hours after that; the next week starts over
- Red zone: the box, field glow, panels and RED ZONE alert use a checked red zone (the ball really inside the other 20, and nothing left over from a score until the next snap / kickoff), not ESPN's flag alone
- Big-screen leaders (football): each team's three best games so far, any position, scored roughly like fantasy points (yards, TDs, catches; tackles, sacks, takeaways; INTs thrown count against), with a stat line for what made the game (a QB's rushing, a back's catches when they add up). Before kickoff: season leaders as before
- Broadcast badges (`?badges=0` off): the NFL primetime / special tabs show a badge instead of the letters (img/badge/): Sunday, Monday and Thursday Night Football, Thanksgiving, Black Friday, Christmas (Day and Eve), International (a Sunday-morning kickoff, now its own special screen), and Kickoff & Specials (the season opener and the Tuesday / Wednesday / Friday / Saturday games)
- Badge watermark: the game's broadcast badge sits faintly across the NFL primetime / special screen (`?bgbadge=0` off, =2 stronger, =side)
- Time-left line (`?pbar=0` off): the rule over the bottom bar drains as the screen's time runs out. Holds of 45 s or less show it the whole time; longer holds (Bears, a game's last 2:00) only for the last 30 s; a screen locked in crunch time shows none
- Matchup view: [matchup.html](https://justright21-ace.github.io/sports-ticker/matchup.html) (= `index.html?view=matchup`) shows one football game full screen: the real helmets facing each other, the score, the clock and the field with the ball, plus every big-screen animation (touchdown / field goal / safety package, red zone, big plays, turnovers, sacks, penalties, reviews, the win). Shows the featured games: NFL primetime / special games (SNF, MNF, TNF, holidays, international...), the Bears, USC, Wisconsin, and the Saturday-night college game on ABC. Two or more on at once: 90 s each, and a game in its last 2:00 of a half takes the screen until halftime / the final (then 25 s for the result). Between games: one that just ended (45 min), else the next one with its kickoff time. With no featured football game on (or in the off-season): the game of the day from the other sports, picked once when the day's scores are in and then locked: (1) one of your teams in the postseason, (2) a title game (NBA Finals, Stanley Cup Final, World Series, Final Four / title game, a cup final), (3) one of your teams (Bulls, Spurs, Blackhawks, White Sox; USC / Wisconsin hoops), (4) any other playoff / tournament game, (5) the best matchup (ranked vs ranked, best records, national TV). Ties go to the sport ranked higher: `?sportrank=nba,ncaab,mlb,nhl,ucl,epl` (default NFL, college football, NBA, college hoops, MLB, NHL, Champions League, Premier League; a sport left out is never picked). When it's over (45 min after the final) the next one on the day's list takes over. `?gotdpin=duke` makes a team's game today's pick, `?gotd=0` goes back to the next football game. Logos in place of helmets; baseball gets the at-bat view, and after each ball in play a hit tracker until the next pitch: the ball's flight on an angled ballpark (seen from high behind home plate; a generic 330 / 400 ft park), where it landed, gold for a homer / green for a hit / red for an out, with exit velocity, launch angle, distance and MLB's description (`?mlbhit=0` off); basketball (NBA, college) gets the quarter-by-quarter (or half) line score under the clock, timeouts left and team fouls / BONUS under each team, the two top scorers a team with headshots, team stat bars (FG%, 3PT%, rebounds, turnovers, assists), and a full court with the last shot (the ball where it was taken, a line to the rim, the shooter, made or missed; free throws on the line, "free throw 1 of 2") and the shots before it: each team shoots at the basket on its logo's side. Who has the ball shows as a BALL tag by the team and an arrow on the court (worked out from the last play: a make, rebound or turnover). From ESPN's play-by-play (`?bbpanel=0` off). Every sport shows each team's record (or the playoff series) under its name. `?team=CHI` / `?team=wisconsin` pins a team instead
- Matchup Stats: [stats.html](https://justright21-ace.github.io/sports-ticker/stats.html) (= `index.html?view=stats`) is a third screen for the side TVs: the game the matchup screen is on, in detail. It runs the matchup screen's own game picking (red zone and all), and when the matchup screen has two or more games, both switch on the clock (every 90 s from the top of the hour), so the two TVs always show the same game. A header with both teams (record and place in the standings), the score and clock (or start time, venue and TV), then panels every 15 s (`?statsec=`; a gold bar under the panel names fills up until the next one): before the game TALE OF THE TAPE (season numbers side by side, the better one in gold, ESPN's league rank where it has one), FORM & HISTORY (each team's last 5 games with their dates, most recent first, the last meetings this season and last), CONTEXT (injuries, where each team stands, key players); during and after it TEAM STATS (live, side by side), BOX SCORE (top performers each team), SCORING (scoring plays or goal scorers, the line score, win probability: each team's side of the 50% line in its own color with the team named on its side, a split bar with both percentages, and which way the biggest swing went) and THE TAPE. Football, basketball and hockey, all from ESPN (the game every 30 s live, each team's season stats and schedule every 6 hours). Short panels (a box score, a line score, the scoring) grow to fill the screen, up to 1.5x, without cutting off any names (a box score goes one line a player when that comes out bigger); `?statsgrow=1` keeps them as drawn. No sound or highlight clips on this screen. `?statpanel=box` stays on one panel.
- Recruiting tracker (Dec 1 2026): a RECRUITING tab in the main rotation during the signing periods (Dec 1-8, Feb 1-8) and once the college football season is over, through February (`?recruit=1` always, `?recruit=0` never). Four screens, 18 s each: USC's class and Wisconsin's class (a team-color card with the national class rank, commits, points, average rating and the 5/4/3-star counts, its latest moves, and every commit with stars, position, height / weight, hometown and national rank), the national class rankings (top 25, your teams in gold, shown below the line if outside it), and TOP RECRUITS (the national top 14 and where each is committed) beside LATEST MOVES (new commits, flips and decommitments of 4- and 5-stars and anyone tied to your teams, with how long ago). Data: the 247Sports Composite through CollegeFootballData.com, written to `data/recruits.json` by a GitHub job (`tools/recruits.py`, `.github/workflows/recruits.yml`): every 30 minutes Dec 2-5 and Feb 3-5, every 6 hours otherwise. It needs the free CFBD key saved as the repo secret `CFBD_API_KEY` (never in the code); until then the tab stays hidden. The moves feed starts with the second run (it compares each run with the last).
- Game-time weather (`?weather=0` off): outdoor games only (NFL, college football, MLB, soccer; never basketball, hockey or fights, never a dome or a usually-closed roof). During the game the conditions there now, before it the forecast for kickoff / first pitch with the rain or snow chance: an icon, temperature, conditions and wind. On every big screen's header line and under the clock in the matchup view. From Open-Meteo (free, no key): the venue's city is looked up once and kept, the weather every 10 minutes
- Faster big screen: whatever game is live on the big screen right now (not just the Bears / USC) has its score, plays and stats re-checked every 10 s instead of 25-30 (`?fastscreen=0` back to normal)
- Bulls / Spurs / Blackhawks win: "BULLS WIN!", "SPURS WIN!" (GO SPURS GO!), "HAWKS WIN!" in team colors with their logos in the corners, but only on their own big screen (when they have one that day: not on an NFL primetime night, Hawks once above .500 / after the All-Star break). The TV goes to that screen once at the final; it never makes a screen for them
- Primetime winner: any NFL primetime / special-day game (SNF, MNF, TNF, Thanksgiving, Christmas, Saturdays...) gets the celebration at the final for whoever won, in their colors: big logo pop-out, "<TEAM> WIN!", their animal or figure in the corners (`?primewin=0` off). Your own teams keep their custom ones
- Win celebration: the team's animal or figure jumps up in both bottom corners and bounces while it plays
- NFL figures: Patriots (Revolutionary soldier), Jets (fighter jet), Giants (stone giant), Cowboys, Commanders, Vikings, Packers (packinghouse worker), Raiders (biker), Chargers (their bolt + wordmark logo), Broncos (rider in the snow), Browns (elf), Steelers (steelworker), Saints, Buccaneers. Ravens: their raven-head logo. Chiefs: the arrowhead logo itself leaps out (kind 'logo'). Lions keep the real lion
- Real helmets: the scoring package and helmet run use real NFL helmet pictures (img/helmet/, from github.com/ajreinhard/data-viz); 138 FBS college helmets too (img/helmet/c-*.png, matched by school name, longest match wins); Washington has its own current helmet picture; schools without one show their own logo instead of a drawing (`?helmets=0`: the drawings)
- Touchdown run: a touchdown in any game with its own big screen, while that screen isn't up, sends the scoring team across the screen pulling a curtain in its colors ("TOUCHDOWN", the logo, the team name); the curtain sweeps away onto that game's screen, where the touchdown banner plays. NFL teams with an animal get that animal, drawn plain (no costume, jersey or logo): a bear (Bears), tiger (Bengals), jaguar (Jaguars), panther (Panthers), lion (Lions), eagle (Eagles), falcon (Falcons), raven (Ravens), cardinal (Cardinals), hawk (Seahawks), horse (Broncos; a white one for the Colts), ram (Rams), bison (Bills), dolphin (Dolphins); birds fly with flapping wings, the dolphin leaps. Every other team (and every college team) sends its helmet across in its colors with its logo on the side. It never pulls the screen off a live Bears game. `?tdrun=0` turns it off; add `?tdtest=CHI` (or `?tdtest=PIT`, `?tdtest=ncaaf:USC`) to the link to watch one a few seconds after the page loads
- Plays on the field (matchup screen and the main ticker's big screens): a big play (the ball thrown, or the runner), a sack and a turnover happen on the drawn field instead of over the helmets / scoreboard, starting at the line of scrimmage and going the way the team is driving (the away team drives right, as the field is drawn), with the figures and the SACK! / INTERCEPTION! sign sized to the field. The player who made the play still pops up.
- Your team scores: when one of your football, baseball or hockey teams (Bears, Eagles, USC, Wisconsin, White Sox, Blackhawks) scores, the main screen goes straight to that game's big screen so the score banner plays, instead of waiting for its turn. Only when the game has a big screen up, so the Blackhawks still follow their own rule for getting one. A touchdown still gets the touchdown run first. Not on the matchup screen (one game only). `?favjump=0` turns it off
- Once a game is final its big screen (the Bears' too) stays up 20 seconds, once a loop, instead of coming back after every other screen; landing on it right after the win, it stays 35 seconds so the celebration plays out. `?finalhold=30` changes the 20
- Under the field on football big screens, the box takes turns every 8 seconds: the quarter-by-quarter scores, then SCORING (the last 3 scores, newest first: "Q2 0:21 · CHI · Odunze 34-yd pass from Williams · 7-10"), then, for NFL games, HEAD TO HEAD (the last meeting, e.g. "DET 24-20 · Week 3, Sep 2026", and this season's series). The last meeting comes from either team's schedule for this season and the two before (playoffs included) and also shows under the line before kickoff. `?scoring=0` / `?h2h=0` turn them off
- The line during the game: the big screen's header shows who's covering and by how much ("CHI covering by 6.5") and, once 10 minutes have been played, where the total is headed ("on pace for 39", or "over hit" once it's gone over). Score cards' O/U face shows the same ("now 37 · pace 39"). Basketball gets the pace too
- Timeouts on football score cards: in the last 5 minutes of the 4th quarter and in overtime, each team's row shows its timeouts left as small bars (gold = left, gray = used). `?cardtos=0` turns it off
- Penalties: each team's panel on a football big screen shows "PENALTIES 6 for 55 yds" (same size as the yards / turnovers line); the halftime stat battle has a PENALTIES bar (fewer yards = the bigger bar); and every penalty drops a yellow FLAG banner with the call ("FLAG · DEFENSIVE PASS INTERFERENCE · LIONS · K.JOSEPH · 32 YARDS", "FLAG · FALSE START · BEARS · T.JENKINS · 5 YARDS", "FLAG · HOLDING · SAINTS · DECLINED"), noting when one wipes out a touchdown or a play. A declined or offsetting flag gives way to a big play or a sack on the same snap. `?flags=0` turns the flag off. A long last play (penalty text) is cut to 2 lines so the score table stays on screen
- Player spotlight: with the TOUCHDOWN, FIELD GOAL (the kicker), INTERCEPTION, FUMBLE, SACK and BIG PLAY banners on a football big screen, a card pops in with the player's photo, number and name ("#15 ROME ODUNZE · 34-yard catch from Caleb Williams", "#31 KERBY JOSEPH · Interception"). The scorer comes from ESPN's scoring plays, or (when that list is behind, e.g. the extra point was already kicked) from the game's newest plays; if neither has it yet, the ticker asks ESPN again right away and the card pops in a few seconds late. The defender / runner / receiver comes from the play itself, and the photo and number from the game's box score; no photo (some college players) shows the number big in the team's color. Field goals have a backup: each live team's kicker is looked up ahead of time from ESPN's team roster (once a day per team), so the kicker's name and photo show even when the plays and box score haven't caught up or don't list him yet. `?spotlight=0` turns it off
- UPSET ALERT: a ranked college football team losing in the 2nd half (3rd quarter on) to an unranked or lower-ranked team, by any margin, gets the primetime treatment: its own big screen (tab UPSET), 90 seconds a time, back after every other screen while it's on (`?upsetsec=` to change). The screen jumps to it the moment it happens and a yellow-and-black UPSET ALERT banner sweeps across ("#2 OHIO STATE TRAILS PENN STATE BY 3"). If the upset holds, it stays in the rotation 15 minutes after the final as UPSET FINAL ("#5 OREGON FALLS TO WASHINGTON"). `?upset=0` turns it off

- CFP bracket: once the College Football Playoff rankings are out, the NCAAF tab opens with a 12-team bracket built from them ("if the season ended today"), then the Top 25. It follows the 2026-27 rules: the Big Ten, SEC, Big 12 and ACC champions plus the highest-ranked team from the American, C-USA, MAC, Mountain West, Pac-12 and Sun Belt get in automatically (before title games, each conference's highest-ranked team stands in as its champion, marked ★); Notre Dame is in if it's top 12; the rest are the highest-ranked teams left. Seeds go straight by ranking, top 4 get byes, and an automatic qualifier ranked below 12 takes the last seed (shown with its real rank, e.g. "Boise State #18"), bumping the 12th team (listed under the bracket). Drawn as TV-style score bars: each team in its own color with the seed in a white block; your teams get a gold outline. The CFP logo sits next to the heading and a faded CFP trophy with a gold glow sits behind the title game (your images in `img/cfp-logo.png` and `img/cfp-trophy.png`; if either is missing it just isn't shown). First round 12 at 5, 11 at 6, 10 at 7, 9 at 8; quarterfinals 1 v 8/9, 4 v 5/12, 2 v 7/10, 3 v 6/11. Conferences come from ESPN's FBS standings, checked twice a day. `?cfpbracket=0` turns it off
- College football, CFP chances: a screen after the Top 25 with the 25 teams most likely to make the College Football Playoff, from ESPN's Football Power Index playoff projection, with each team's CFP (or AP) ranking, record, FPI and a bar for the percent. The Group of Six team with the best chance gets a yellow G6 tag (in line for the guaranteed G6 spot: in 2026 the highest-ranked G6 team, champion or not); if it's outside the 25, a note names it. Refreshed every 3 hours; through the end of the season. `?cfpodds=0` off
- Bottom bar = everything, cards = the big games: the bottom bar carries every FBS football game and every Division I basketball game today (your teams and live games first), while the score cards on top stay with Top 25 games, your teams and good matchups. Fetched every 2 minutes while any are on, every 15 otherwise. Other leagues keep up to 10 games each in the bottom bar. `?crawlall=0` puts college back to the same games as the cards
- College basketball good matchups: besides the Top 25 games, the scores page adds games with a team receiving AP votes, and games on national TV (ESPN, ESPN2, ESPNU, ABC, FS1, FOX, CBS, NBC, TNT, truTV, TBS, SEC Network, ACC Network, Big Ten Network) where both teams have winning records (until both have played 6 games, national TV alone counts). Their cards say why on the line under the scores ("GOOD MATCHUP · AP votes" / "On CBS"). Found with one look at every Division I game every 30 minutes (15 while one is on); live scores for them come from just their conferences' feeds. `?cbbgood=0` turns it off
- College basketball close games: a game with a Top 25 team or a team from the ACC, Big East, Big Ten, Big 12 or SEC, within 5 points in the last 5 minutes or overtime, gets a CLOSE big screen. Basketball moves fast, so it stays up 25 seconds a time (upsets 45). Unranked major-conference games aren't in the Top 25 feed, so in season the ticker also checks those five conferences' games (every 20 min, every 2 min once games are on, every 30 s while one is close); they only get CLOSE screens, not the scores tab. `?cbbclose=0` turns it off, `?cbbsec=` changes the time
- NBA close games (national TV only): a game on ESPN, ESPN2, ABC, NBC, Peacock, Prime Video or NBA TV within 5 points in the last 5 minutes of the 4th quarter or in overtime gets a CLOSE big screen, 25 seconds a time, coming back after every other screen. The network shows at the top so you know where to find it. At most 2 at once (the closest score first, then the least time left). Local-only games never count, and Bulls / Spurs games stay on their own screens. The networks are listed in `nbaNationalTv`; `?nbaclose=0` turns it off, `?nbasec=` changes the time
- College basketball upset watch: in the 2nd half (or overtime), a ranked team trailing an unranked team, by any margin, gets an UPSET screen like football's, but 45 seconds a time since the game moves faster (15 minutes after the final); the display jumps to it the first time it happens, with an UPSET ALERT banner ("#3 KENTUCKY TRAILS FURMAN BY 2"). Two halves in the score table, "2ND HALF · 6:02" on the clock. `?cbbupset=0` turns it off
- Big screens shrink 3-digit basketball scores so "106 – 109" and the FINAL stamp never collide
- Favorite teams are held first (and on every screen of their league) only on game day, from that morning until the final; after that their game sorts in with the other finals, and on other days they're treated like any other game
- LINES screens: college football and basketball games that haven't started show sportsbook-style instead of score cards: start time, TV and stadium, then away over home with rank and record, and three boxes each: SPREAD (with its price), MONEY, TOTAL (O/U with its price). 4 games per screen; at kickoff a game goes back to a live card. Lines are DraftKings', from ESPN. `?lines=0` turns it off
- Playoff Picture: after a league's standings, one more screen shows who'd be in "if the season ended today", both conferences side by side, with the cut lines marked and the teams chasing shown with games back. NFL from week 9: 4 division leaders (seeds 1-4) and 3 wild cards, then in the hunt. NBA after the All-Star break: seeds 1-6, play-in 7-10. NHL after its All-Star break: the top 3 in each division plus 2 wild cards, with points. MLB after the All-Star break: 3 division winners and 3 wild cards. WNBA after its All-Star break: the top 8. Regular season only; ESPN's own seeds (with its tiebreakers) are used when the standings include them, and clinched teams get their x / y / z mark. The All-Star dates are in `CONFIG.playoffPictureFrom`. `?picture=0` turns it off
- Standings follow the season: they show from the day before opening day until the season is over (champion crowned or the playoffs' end date passed), and a finished league's tab drops off the top bar. MLB also shows spring training standings (Cactus and Grapefruit League) once camp games begin, about five weeks before opening day. Opening day and the playoff end come from ESPN's season calendar (checked twice a day); if that can't be reached, the old rule applies (hidden once a champion is seen)
- NBA Cup: from the first Cup night until the day after the championship, the NBA standings rotation adds an NBA CUP screen. Group stage: all six groups (W-L and point differential from the Cup games, ties broken by head-to-head, point differential, points), with the group leaders and each conference's wild card marked. Knockout rounds: the bracket with scores (quarterfinals, semifinals, the final), the winner tagged CUP CHAMPIONS. Then it goes away. The dates and groups are set each season in `CONFIG.nbaCup` (2026-27 filled in). `?nbacup=0` turns it off
- Big screens for games other than football (Bulls, Spurs, Blackhawks, White Sox) don't come up until 4 hours before the start; football keeps its all-day game-day screen, and so do championship series: every World Series, NBA Finals, Stanley Cup Final and WNBA Finals game gets a big screen all game day, favorite team or not (`CONFIG.bigScreenLeadHrs`)
- Top-bar order: after the big-screen tabs (primetime, your teams, close games), the league tabs go in the order their games are on: a league with a game on now first, then whichever league's next game starts soonest; leagues with nothing left today go last in their usual order. The screens rotate in the same order
## Ideas for later

- Highlight important games on the score cards (saved Nov 27 2026, user happy with the current look for now). Gold, three levels, nothing blinking: BIG GAME (both teams ranked, or a top-10 team) = thin gold stripe on top of the card + bolder gold ranks; MARQUEE (top 10 vs top 10, conference title, playoff game, real CFP stakes from ESPN's FPI) = the stripe + a small reason tag on the card's bottom line (TOP-10 MATCHUP, SEC TITLE, PLAYOFF IMPACT) + a soft shine across the card about every 20 s; MARQUEE + close late = slightly stronger gold glow. Keeps the white favorite border and the rivalry trophy line; the reason tag also shows in the crawl. Offer a mockup first.
- NFL Draft screen (build for the April 2027 draft). Mockup: removed from the repo in the Dec 1 2026 cleanup; still in the history: `git show 2c60b58:mockups/nfl-draft.html` (and `nfl-draft-clock.png`, `nfl-draft-pick.png`; open `nfl-draft.html#picked` for the pick card). A DRAFT tab only on the three draft days: ON THE CLOCK (team, record, pick number, countdown + bar, team needs), LATEST PICKS (newest highlighted, a star for USC / Wisconsin players), UP NEXT (next 5, your team in gold), YOUR TEAMS (Bears / Eagles picks, USC / Wisconsin players taken), every pick in the bottom bar, and a THE PICK IS IN card (Bears / Eagles: team-win sound + player spotlight). **While the draft is on, the screen stays on the draft: no rotating to other sports.** Data: ESPN's draft feed, to be checked once it's live for 2027.

- College basketball good matchups by ESPN's team ratings (BPI): add games where both teams are in the top 50, even if unranked. Most accurate sign of a good game; needs checking that ESPN's ratings feed can be read by the screen. Planned for later in the 2026-27 season.
- Screen care for older monitors: shift the header, bottom bar and its label a few pixels every few minutes and dim the screen overnight when nothing is live, to avoid burn-in
- A league drops off the top bar once its season is over (champion decided or ESPN says off-season), after the title game result has been up 12 hours; it comes back on its own next season (`?ended=1` keeps every tab) If the screen wasn't on for the clinching game (or ESPN's calendar still says postseason), it looks back over the last 30 days of playoff games every 6 hours until it finds the champion.
- `?fav=DAL,TEX` override favorites for every league
- `?leagues=nfl,ncaaf,nba` choose leagues (nfl, ncaaf, nba, mlb, wnba, ncaab, nhl)
- NHL tab with the Blackhawks as the favorite
- College football Top 25 screen switches to the College Football Playoff rankings once they are released (AP moves to the second column); ranks next to team names follow it
- Standings screens after each league, every day but only before that league's first game starts or after its last game is final (never mid-games): NFL, NBA and NHL by division (a screen per conference); college football for the SEC, Big Ten, Big 12, ACC, Pac-12, Mountain West and American (college basketball keeps just its Top 25 screen). `?standings=0` turns them off
- March Madness: the NCAAB tab shows the bracket in place of the Top 25 screen. Through the Sweet 16, one screen per region (16 teams down to the region winner) with a line through every eliminated team; once it is down to the last 8, one screen with the Elite Eight, Final Four, championship and champion. `?bracket=0` turns it off
- `?cfb=fbs` every FBS college football game instead of just ranked-team games
- `?rotate=20` seconds per screen
- Colors follow game days (`auto`): on days the Bears, USC or Wisconsin play, the whole screen goes to their colors. USC and Wisconsin keep theirs the whole game day (midnight to midnight, or an hour after the final if it runs late); the Bears from the morning until an hour after the final. USC and Wisconsin on the same day: always USC. Two others on one day: the game on now, then the next to start, then the one that just ended. After the Super Bowl, the Bulls or White Sox colors on their game days. Every other day: the house colors, navy and gold with the Bears orange lines under the header and above the bottom bar. `?theme=house`, `bears`, `usc`, `wis`, `sox`, `bulls` or `classic` (navy and gold, no orange) force one
- One-day themes (`THEME_DAYS` in index.html): Wednesday Nov 25, 2026 is "Sunset", a Miami crime-game-poster look (sunset sky, striped sun, palm silhouettes, tilted comic-panel cards with black outlines and pink / orange / cyan offset shadows, neon scores). All original art, no game logos. Preview any day with `?theme=sunset`.
- `?stats=0` / `?news=0` turn off key stats or headlines in the bottom bar
- Fits any screen: sideways screens from 5:4 to 21:9 fill the screen; anything else (phone or tablet held upright, super-wide monitors) runs in a correctly shaped frame centered on the screen. Phones with rounded corners or a notch keep clear of them automatically. `?inset=3` adds a 3% safety margin on every side for TVs that crop their edges
- `?demo=1` fake games to test the layout
- Fast loading (every screen): all leagues load at the same time, a league with nothing on today finds its last / next game day with one request for the whole week instead of one a day, a league whose season is over only checks today, and the extras (news, standings, rankings, details...) load side by side. On a slow connection the first screen went from about 50 s to about 4 s. Quick start: the last scores are kept on the TV, so a reload (or an update) comes up straight away with them (up to 3 hours old) while fresh ones load; nothing (alerts, sounds, jumps, touchdown banners) fires from the saved copy. `?quickstart=0` off.
- CR7 → 1,000: Cristiano Ronaldo's chase to 1,000 career goals. A CR7 screen in the rotation (the count, the last 20 goals as boxes up to 1,000, the progress bar, his last goal, Al Nassr's live or next match, the club-by-club breakdown), a CR7 line in the crawl, and when he scores the ticker jumps to his screen with GOAL! for 30 minutes. Counts from a checked total (987 goals in 1,345 games through 24 Nov 2026, in `CR7` in index.html) plus every Ronaldo goal ESPN records for Al Nassr since (Saudi league, King's Cup, Asian cups; he retired from Portugal on 5 Nov 2026). Stays up until a week after the 1,000th. `?cr7=0` off. His goal celebration shows faded in behind the page from `img/cr7-celebration.jpg` (a photo you add; without the file nothing shows; `?cr7bg=0` off).
- MESSI → 1,000: the same screen for Lionel Messi (sky-blue boxes), from a checked total (937 goals in 1,186 games through 23 Nov 2026, in `MESSI` in index.html) plus every Messi goal ESPN records since for Inter Miami (MLS and playoffs, Concacaf Champions Cup, Leagues Cup, US Open Cup) and Argentina (friendlies, qualifiers, Copa América). Own MESSI tab and crawl line; the ticker jumps to his screen when he scores. Breakdown: Barcelona 672 · PSG 32 · Inter Miami · Argentina. `?messi=0` off; `messiBg` in CONFIG for a celebration photo behind it.
- THE RACE TO 1,000: between the CR7 and MESSI screens, both of them on one track from 900 to the checkered finish at 1,000 — who leads and by how many, goals to go, each one's 2026 pace and the month that pace gets him to 1,000, last goal and next match. Both the CR7 and MESSI tabs light up on it.
- Games played and goals per game on the CR7, MESSI and race screens (like ESPN's goal tracker): the checked games total plus every match since in which he started or came on, from ESPN's lineups. ESPN no longer accepts date ranges on its scoreboards, so both trackers look matches up a month at a time.
- Illinois high school (IHSA): a screen and a crawl line for the IHSA state playoffs, Chicago schools in gold. Games in the next 7 days, in progress, and results for 36 hours. Scores come from IHSA's own playoff pages (posted after each game, not live), read every 10 minutes by a GitHub job (`tools/hs_scores.py`, `.github/workflows/hs-scores.yml`) into `data/hs.json`; that file changing never makes the TV reload. Football playoffs (all classes) in November (turned off Nov 29, 2026 after the season: `?hsfb=1` brings them back; the GitHub job only runs Feb 15 - Mar 31 now); boys basketball state series (late February to March): Chicago schools every round, everyone from the super-sectionals on. `?hs=0` off
- Matchup screen, hockey last: while football is in season (until the day after the Super Bowl), the game of the day and the best-game picker take any other game, any sport, over a hockey game, the Blackhawks included. From then to college Week 0 hockey ranks as usual. `?hockeylast=0` off.
- Matchup screen, football first: any live football game (NFL or college, featured or not) comes before every other sport, your Bulls / Spurs games included; the best of them by your teams, rankings and how good the game is. Football later today also beats the game of the day (unless that game is live and kickoff is more than an hour away).
- Big screens whose game isn't live (before it, at halftime, after the final) stay up at most `idleBigHoldSec` (20 s; `?idlehold=`) so the loop keeps moving — still longer than a page of score cards (12 s). Live games keep their longer holds; jumps (a win, a score) keep theirs too.
- The big-screen header line now stops with … before the right side (win chance, line, weather) instead of running underneath it.
- Tab queue: the sport tabs at the top line up in the order their screens come up. The sport on now is first; when its screens are done its tab slips out of the front and slides back in at the end, so the first tab is always what's next. The big-game tabs (primetime / featured badge, CLOSE, UPSET, a golf major) stay put up front. `?tabq=0` for the old fixed order.
- While a big game (primetime / CLOSE / UPSET) is live, the big screens come back after every three sports — all of a sport's screens count as one (NBA with 5 pages = 1), and CR7 / the race / MESSI count as one (`bigEvery`, `?bigevery=`); before and after the game, once per loop.
- NBA league leaders: from the start of the NFL playoffs (the first NFL postseason game on the board, or Jan 16 at the latest) to the end of the NBA season, one screen in the NBA rotation (after the score pages, before standings) with the per-game top 5 in points, rebounds, assists, 3-pointers made, steals and blocks, the leader big with his photo, your teams' players highlighted. From ESPN's core leaders feed, fresh every hour. `?nbaleaders=0` off.
- CAREER GOALS replay: after the race screen, both careers replayed as a bar race — red Ronaldo and blue Messi bars grow on a 0 to 1,000 scale while the year counts up from 2002 and a marker runs along the timeline (about half a second a year), then it settles on today's totals with who leads and by how many. Year-by-year goals (club and country): Ronaldo from cr7counter.com, Messi from the commonly cited calendar-year counts (2025 set so the total matches 896 at the end of 2025); this year comes from the live trackers. Plays once per visit; a data refresh doesn't restart it. `?replay=0` off.
- Turnovers on the field (matchup and main big screens): on an INTERCEPTION the pass flies in from the other team's side, a defender in his team's color leaps and snags it, then runs it back the other way; on a FUMBLE the loose ball squirts out and a defender dives on it with a little burst. The banner moves to the end of the field away from the play. Other turnovers (on downs) keep the bouncing ball.
- Ronaldo's photo: ESPN has no headshot for him (common for Saudi league players), so the CR7, race and replay screens use `img/cr7-head.jpg`, cropped from "Cristiano Ronaldo, Al-Nassr 19 Sep 2023 (cropped).jpg" on Wikimedia Commons by M. Reza Abbasi / Foad Ashtari (Mehr News), CC BY 4.0 — credited in small print on those screens, as the license asks. Shown in a round gold frame.
- TOUCHDOWN / FIELD GOAL package: the team's jumper (animal, logo or helmet) now leaps out and stays on screen, bobbing, until the whole package fades (about 6.5 s) instead of flying off. On the matchup screen it settles between the score and the player's photo; on the main big screen it settles above the scoring team's helmet so the score stays visible.
- Holidays on the matchup screen too: the holiday's color strip along the top edge, its greeting (HAPPY THANKSGIVING...) in the top-left corner, the drifting leaves / snow / fireworks, and the greeting card now and then when the game isn't live. Game-day and one-day themes (Bears, Bulls, Sox, USC, Wisconsin, sunset) already carried over.
- Main ticker, CLOSE and UPSET basketball big screens (NBA, WNBA, college): the matchup screen's full basketball layout under the score — top scorers with photos and lines, the last shot on the court with who has the ball, team stats bars (FG%, 3P%, rebounds, turnovers, assists), and fouls / bonus / timeouts under each team name. Other big screens keep the leaders panels. `?bbmain=0` off.
- GOALS BY TEAM on the CR7 and MESSI screens: a bar for each club in its colors with the years he played there and his goals (Ronaldo: Sporting CP, Manchester United, Real Madrid, Juventus, Al Nassr; Messi: Barcelona, PSG, Inter Miami), then his country set apart (Portugal / Argentina). The current club and country grow as he scores (new Messi goals for Argentina go to Argentina). Club splits: Ronaldo Sporting 5, Man United 145, Real Madrid 450, Juventus 101, Portugal 146, Al Nassr the rest; Messi Barcelona 672, PSG 32, Argentina 126 + new, Inter Miami the rest.
- Matchup one-day switches: `{ use: 'best', lg: 'ncaaf' }` = the best-rated game in that league all day (rankings and records, favorites get no head start), one after another; `{ use: 'redzone', lg: 'ncaaf', lgs: ['ncaaf', 'nfl'] }` = like the RedZone channel — any game with a team inside the 20 (closest to the goal line first), held until the drive ends plus ~25 s for the score, then the next one; nobody in the red zone: the best-rated game. The college slate is checked every 20 s in this mode.
- Black Friday looks (one day, original art): DOORBUSTER (`?theme=bfdoor`, on for 27 Nov 2026) — red and yellow sale-sign colors, price-tag score cards, finals as printed receipts with a barcode, a SCORE! sticker on touchdowns / field goals, LIMITED TIME! for the red zone, a BLACK FRIDAY tag by the clock; MIDNIGHT (`?theme=bfmid`) — black and gold.
- Score card order (every sport): your teams' games today first, then the rest of today — what's on now, then later today by start time (a game day runs to 4 AM) — then tomorrow's games by start time, then finals (newest first). College rankings only break ties between games starting at the same time, so a ranked game tomorrow no longer jumps ahead of today's games.
- CHASE TO 1K: Ronaldo's and Messi's chases to 1,000 now share one tab (CHASE TO 1K, lit for Ronaldo's screen, the race, the career replay and Messi's screen, with a live dot if either is playing), one stretch of the bottom crawl (CHASE TO 1K: who leads and by how many, then RONALDO and MESSI each with goals, to go, last and next match), and CHASE TO 1K as the heading on all its screens. The name lives in `GOAT_NAME` in index.html.
- CHASE TO 1K trophy case (after the career replay): Ronaldo (the favorite: left, gold, ★ FAVORITE) vs Messi — team trophy totals (35 vs 48, checked 27 Nov 2026; Messi's is MLS's official count), by kind (league titles, Champions League, Club World Cup, domestic cups, super cups, other club, international) as butterfly bars, each one's international titles by name, individual awards (Ballon d'Or, The Best FIFA, Golden Shoe, Champions League top scorer) and records. Static numbers in `GOAT_CASE` in index.html; update when either wins something. `?trophies=0` off.
- Bowl season: every bowl and College Football Playoff game gets its own big screen on its game day (before kickoff, live, and for an hour after the final), unranked bowls included. While games are live, only the Playoff and New Year's Six bowls come back after every three sports; the other bowls show once per loop. `?allbowls=0` goes back to only the Playoff, the New Year's Six and bowls with a Top 25 team.
- FCS and Division II playoffs: while they're on, an FCS · D-II tab with score pages per division (FCS PLAYOFFS / D-II PLAYOFFS, headed by the round: today's games, the last 3 days' finals, and the next round once today's are done) and a crawl stretch for each. From ESPN's FCS (groups 81) and Division II (groups 57) scoreboards, playoff games picked by their note ("FCS Championship - First Round"...). Regional seeds aren't shown as rankings. Every 30 minutes for the week, every minute for today. `?smallpo=0` off.
- Betting lines: the current line (frozen at kickoff, so live odds never replace it) is the big number everywhere; where it opened sits small beside or under it ("Opened USC -11.5 · O/U 52.5", only when it moved). Pregame big and matchup screens, the big screen's line row during and after the game, the matchup screen under the clock (with who's covering), and an OPEN view on live and final score cards. ATS and over/under results use the kickoff line.
