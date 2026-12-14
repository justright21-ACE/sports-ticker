#!/usr/bin/env python3
"""The sound sample pack for Edwards' Sports Wire (sounds/samples/, listened to on samples.html).

Everything here is made from scratch, nothing copied:
  - Calls: spoken by Kokoro (an open text-to-speech model, Apache-2.0 weights), three male voices, then given an
    "old radio broadcast" treatment with ffmpeg (AM-radio band, tube-style saturation, stadium echo, a crowd under it).
  - Music: short original pieces (organ, brass band, drumline, timpani) written here as MIDI and played by FluidSynth
    with the FluidR3 General MIDI sound font (MIT license).
  - Crowd: built from filtered noise that swells and moves like a stadium.

Runs in GitHub Actions (sound-samples.yml), which can download the voice model. `--music` alone works anywhere with
fluidsynth and ffmpeg. Output: MP3s in sounds/samples/.
"""
import os, subprocess, sys, shutil
import numpy as np
from scipy.signal import butter, sosfilt
import soundfile as sf
import mido

OUT = 'sounds/samples'
TMP = '/tmp/fcw-snd'
SR = 44100
SF2 = next((p for p in ['/usr/share/sounds/sf2/FluidR3_GM.sf2', '/usr/share/soundfonts/FluidR3_GM.sf2'] if os.path.exists(p)), None)

RADIO = ('highpass=f=300,lowpass=f=3400,acompressor=threshold=0.08:ratio=6:attack=4:release=70:makeup=3,'
         'asoftclip=type=tanh,aecho=0.85:0.5:65|130:0.2|0.1,highpass=f=260,lowpass=f=4000')


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def mp3(wav, name, gain_lufs=-16):
    """Loudness-matched MP3 into sounds/samples/."""
    os.makedirs(OUT, exist_ok=True)
    run(['ffmpeg', '-y', '-i', wav, '-af', 'loudnorm=I=%d:TP=-1.5:LRA=11' % gain_lufs, '-ar', str(SR), '-ac', '2',
         '-codec:a', 'libmp3lame', '-b:a', '160k', os.path.join(OUT, name + '.mp3')])
    print('  ', name + '.mp3')


# ---------- crowd ----------
def crowd(secs, swell=(0.25, 0.55), seed=1, level=0.3):
    """A stadium crowd: noise through a few vowel-like bands, each rising and falling on its own, under an overall swell."""
    rng = np.random.default_rng(seed)
    n = int(secs * SR)
    out = np.zeros(n)
    for f, q in ((480, 1.2), (850, 1.4), (1450, 1.6), (2500, 1.8), (3600, 2.0)):
        sos = butter(2, [f / (1 + 0.5 / q), f * (1 + 0.5 / q)], btype='band', fs=SR, output='sos')
        band = sosfilt(sos, rng.standard_normal(n))
        k = int(SR / 6)                                                # a slow, uneven wobble per band
        env = np.repeat(rng.uniform(0.4, 1.0, n // k + 2), k)[:n]
        env = np.convolve(env, np.ones(k) / k, mode='same')
        out += band * env * (0.6 if f < 600 else (1.0 if f < 2000 else 0.6))
    t = np.linspace(0, 1, n)
    a, b = swell
    shape = np.where(t < a, (t / a) ** 1.6, np.where(t < b, 1.0, np.clip(1 - (t - b) / (1 - b), 0, 1) ** 1.3))
    out = out * (0.25 + 0.75 * shape)
    out = out / (np.max(np.abs(out)) + 1e-9) * level
    return out


# ---------- music ----------
class Song:
    """A tiny MIDI writer: notes in beats, General MIDI programs, drums on channel 10."""
    def __init__(self, bpm):
        self.bpm, self.ev, self.prog = bpm, [], {}

    def program(self, ch, prog):
        self.prog[ch] = prog

    def note(self, ch, beat, pitch, dur, vel=100):
        if isinstance(pitch, (list, tuple)):
            for p in pitch:
                self.note(ch, beat, p, dur, vel)
            return
        self.ev.append((beat, 1, ch, pitch, vel))
        self.ev.append((beat + dur, 0, ch, pitch, 0))

    def drum(self, beat, key, vel=100):
        self.note(9, beat, key, 0.1, vel)

    def render(self, wav):
        mid = mido.MidiFile(ticks_per_beat=480)
        tr = mido.MidiTrack()
        mid.tracks.append(tr)
        tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(self.bpm), time=0))
        for ch, p in self.prog.items():
            tr.append(mido.Message('program_change', channel=ch, program=p, time=0))
            tr.append(mido.Message('control_change', channel=ch, control=91, value=50, time=0))    # some room
        last = 0
        for beat, on, ch, pitch, vel in sorted(self.ev, key=lambda e: (e[0], e[1])):
            tick = int(round(beat * 480))
            tr.append(mido.Message('note_on' if on else 'note_off', channel=ch, note=pitch, velocity=vel, time=tick - last))
            last = tick
        tr.append(mido.MetaMessage('end_of_track', time=960))
        midp = wav[:-4] + '.mid'
        mid.save(midp)
        run(['fluidsynth', '-ni', '-g', '0.8', '-r', str(SR), '-F', wav, SF2, midp])
        a, _ = sf.read(wav, always_2d=True)                            # fluidsynth leaves seconds of silence after the last note: trim it,
        loud = np.where(np.abs(a).max(axis=1) > 10 ** (-48 / 20.0))[0]    # keeping a short, faded tail
        if len(loud):
            end = min(len(a), loud[-1] + int(0.4 * SR))
            a = a[:end].copy()
            f = min(len(a), int(0.4 * SR))
            a[-f:] *= np.linspace(1, 0, f)[:, None]
            sf.write(wav, a, SR)


N = {n + str(o): 12 * (o + 1) + i for o in range(1, 8) for i, n in enumerate(['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B'])}
KICK, SNARE, CLAP, CRASH, RIDE, HAT, TOM_LO, TOM_HI = 36, 38, 39, 49, 51, 42, 45, 50
ORGAN, PERC_ORGAN, BRASS, TRUMPET, TROMBONE, TUBA, TIMPANI, STRINGS = 16, 17, 61, 56, 57, 58, 47, 48


def piece_organ_td():
    """Ballpark organ touchdown: a chromatic climb that speeds up, a big chord, then a call-and-answer riff (original)."""
    s = Song(138)
    s.program(0, ORGAN)
    climb = ['C5', 'Db5', 'D5', 'Eb5', 'E5', 'F5', 'Gb5', 'G5', 'Ab5', 'A5', 'Bb5', 'B5']
    b = 0.0
    for i, n in enumerate(climb):
        d = 0.5 if i < 4 else (0.33 if i < 8 else 0.25)
        s.note(0, b, [N[n], N[n] - 12], d * 0.95, 90 + i * 3)
        b += d
    s.note(0, b, [N['C6'], N['G5'], N['E5'], N['C5'], N['C4']], 2.0, 125)
    s.drum(b, CRASH, 120); s.drum(b, KICK, 127)
    b += 2.5
    for k, (n, d) in enumerate([('G5', 0.5), ('E5', 0.5), ('G5', 0.5), ('A5', 0.5), ('G5', 1.0), ('E5', 0.5), ('C6', 1.5)]):
        s.note(0, b, [N[n], N[n] - 12], d * 0.9, 110)
        if k in (0, 4, 6): s.drum(b, KICK, 115)
        b += d
    s.note(0, b, [N['C6'], N['E5'], N['G5'], N['C4']], 1.5, 120); s.drum(b, CRASH, 110)
    return s


def piece_brass_td():
    """Brass band touchdown: a drumline lead-in, then a fanfare in B-flat with timpani and cymbals (original)."""
    s = Song(124)
    s.program(0, BRASS); s.program(1, TROMBONE); s.program(2, TIMPANI); s.program(3, TRUMPET)
    for i in range(16):                                                   # one bar of snare 16ths, accents on the beats
        s.drum(i * 0.25, SNARE, 120 if i % 4 == 0 else 70)
    s.drum(3.5, TOM_LO, 110); s.drum(3.75, TOM_LO, 115)
    b = 4.0
    trip = 1 / 3.0
    for k, n in enumerate(['F4', 'Bb4', 'D5']):                           # pickup triplet
        s.note(3, b - 1 + k * trip, N[n], trip * 0.9, 105)
    s.note(3, b, N['F5'], 1.4, 120); s.note(0, b, [N['Bb4'], N['D5'], N['F5']], 1.4, 110); s.note(1, b, [N['Bb2'], N['F3']], 1.4, 110)
    s.note(2, b, N['Bb2'], 0.5, 120); s.drum(b, CRASH, 115); s.drum(b, KICK, 120)
    b += 1.5
    for k, n in enumerate(['D5', 'Eb5', 'F5']):
        s.note(3, b + k * trip, N[n], trip * 0.9, 110)
    b += 1.0
    s.note(3, b, N['Bb5'], 2.5, 125); s.note(0, b, [N['D5'], N['F5'], N['Bb5']], 2.5, 120); s.note(1, b, [N['Bb2'], N['Bb3'], N['F3']], 2.5, 120)
    for r in range(12):                                                   # timpani roll under the last chord
        s.note(2, b + r * 0.125, N['Bb2'], 0.12, 70 + r * 4)
    s.drum(b, CRASH, 127); s.drum(b, KICK, 127)
    s.drum(b + 2.5, CRASH, 100)
    return s


def piece_fieldgoal():
    """Field goal: a timpani roll that builds, then a brass hit and a short organ 'it's good' (original)."""
    s = Song(120)
    s.program(0, BRASS); s.program(2, TIMPANI); s.program(4, ORGAN)
    for r in range(24):
        s.note(2, r * 0.125, N['F2'], 0.12, 40 + r * 3)
    b = 3.0
    s.note(0, b, [N['F4'], N['A4'], N['C5'], N['F5']], 1.0, 125); s.note(2, b, N['F2'], 0.5, 127); s.drum(b, CRASH, 120); s.drum(b, KICK, 120)
    b += 1.25
    s.note(4, b, [N['Bb4'], N['D5'], N['F5']], 0.5, 110); s.note(4, b + 0.5, [N['A4'], N['C5'], N['F5']], 1.5, 115)
    return s


def piece_goal():
    """Hockey goal: a long low horn blast, then a short original stomping goal anthem on organ, drums and claps."""
    s = Song(140)
    s.program(0, TUBA); s.program(1, TROMBONE); s.program(3, BRASS); s.program(4, PERC_ORGAN)
    s.note(0, 0, [N['F2'], N['C3']], 4.5, 127); s.note(1, 0, [N['F3'], N['A3']], 4.5, 120); s.note(3, 0, [N['C4'], N['F4']], 4.5, 100)
    b = 5.0
    riff = [('E5', 0.5), ('E5', 0.5), ('G5', 0.5), ('A5', 1.0), ('G5', 0.5), ('E5', 1.0),
            ('D5', 0.5), ('D5', 0.5), ('E5', 0.5), ('G5', 1.0), ('E5', 0.5), ('B4', 1.0)]
    t = b
    for n, d in riff:
        s.note(4, t, [N[n], N[n] - 12], d * 0.85, 115)
        t += d
    for k in range(int((t - b) * 2) + 2):                                 # the beat: kick on 1 and 3, snare + claps on 2 and 4
        bb = b + k * 0.5
        if k % 4 == 0: s.drum(bb, KICK, 120)
        if k % 4 == 2: s.drum(bb, SNARE, 110); s.drum(bb, CLAP, 120)
        s.drum(bb, HAT, 60)
    s.drum(t, CRASH, 120); s.note(4, t, [N['E5'], N['B4'], N['G4'], N['E4']], 1.5, 120); s.drum(t, KICK, 127)
    return s


def piece_ballgame():
    """Ballgame: a stately organ close-out, I-IV-V-I, with a cymbal at the end (original)."""
    s = Song(96)
    s.program(0, ORGAN)
    chords = [(['C4', 'E4', 'G4', 'C5'], 1), (['F4', 'A4', 'C5', 'F5'], 1), (['G4', 'B4', 'D5', 'G5'], 1), (['E4', 'G4', 'C5', 'E5'], 0.5),
              (['F4', 'A4', 'D5', 'F5'], 0.5), (['G4', 'B4', 'D5', 'G5'], 1), (['C4', 'E4', 'G4', 'C5', 'C6'], 3)]
    b = 0
    for ch, d in chords:
        s.note(0, b, [N[x] for x in ch] + [N[ch[0]] - 24], d * 0.95, 112)
        b += d
    s.drum(b - 3, CRASH, 110); s.drum(b - 3, KICK, 110)
    return s


def piece_redzone():
    """Red zone: low brass climbing a half step at a time over a snare roll, two bars (original)."""
    s = Song(116)
    s.program(1, TROMBONE); s.program(0, TUBA)
    notes = ['C3', 'C3', 'Db3', 'C3', 'D3', 'C3', 'Eb3', 'E3']
    for i, n in enumerate(notes):
        s.note(1, i * 0.5, [N[n], N[n] + 7], 0.42, 95 + i * 4); s.note(0, i * 0.5, N[n] - 12, 0.42, 100)
    for r in range(32):
        s.drum(r * 0.125, SNARE, 40 + r * 2)
    s.note(1, 4, [N['F3'], N['C4']], 1.0, 120); s.drum(4, CRASH, 110); s.drum(4, KICK, 120)
    return s


def piece_closefinish():
    """Close finish: a timpani heartbeat under a low, uneasy organ chord (original)."""
    s = Song(72)
    s.program(2, TIMPANI); s.program(0, ORGAN)
    s.note(0, 0, [N['C3'], N['Eb3'], N['Gb3'], N['C4']], 7.5, 55)
    for i in range(6):
        s.note(2, i * 1.25, N['C2'], 0.2, 110); s.note(2, i * 1.25 + 0.3, N['C2'], 0.2, 80)
    return s


PIECES = [('organ-touchdown', piece_organ_td, 'Ballpark organ touchdown'), ('brass-touchdown', piece_brass_td, 'Brass band touchdown'),
          ('field-goal', piece_fieldgoal, 'Field goal'), ('goal-hockey', piece_goal, 'Hockey goal: horn and an original goal anthem'),
          ('ballgame', piece_ballgame, 'Ballgame (final)'), ('red-zone', piece_redzone, 'Red zone'), ('close-finish', piece_closefinish, 'Close finish')]


def mix(paths_offsets, total, wav, crowd_level=0.0, crowd_shape=(0.25, 0.6)):
    """Lay audio files on a timeline (seconds) over an optional crowd, write a WAV."""
    out = np.zeros(int(total * SR))
    if crowd_level:
        out += crowd(total, crowd_shape, level=crowd_level)
    for p, at, g in paths_offsets:
        a, sr = sf.read(p, always_2d=True)
        a = a.mean(axis=1)
        if sr != SR:
            raise SystemExit('sample rate %s for %s' % (sr, p))
        i = int(at * SR)
        j = min(len(out), i + len(a))
        out[i:j] += a[:j - i] * g
    out = out / max(1.0, np.max(np.abs(out)) / 0.95)
    sf.write(wav, np.stack([out, out], axis=1), SR)


def music():
    os.makedirs(TMP, exist_ok=True)
    if not SF2:
        raise SystemExit('no FluidR3_GM sound font (apt install fluid-soundfont-gm)')
    print('music:')
    for name, fn, _ in PIECES:
        w = os.path.join(TMP, name + '-raw.wav')
        fn().render(w)
        a, _ = sf.read(w, always_2d=True)
        dur = len(a) / SR + 0.5
        lvl = {'organ-touchdown': 0.13, 'brass-touchdown': 0.13, 'goal-hockey': 0.16, 'ballgame': 0.11, 'field-goal': 0.11}.get(name, 0.0)
        mix([(w, 0.0, 1.0)], dur, os.path.join(TMP, name + '.wav'), crowd_level=lvl)
        mp3(os.path.join(TMP, name + '.wav'), name)
    c = os.path.join(TMP, 'crowd.wav')
    sf.write(c, crowd(5.0, (0.3, 0.55), level=0.6), SR)
    mp3(c, 'crowd-roar')


# ---------- voices ----------
LINES = ['Touchdown, Bears!', 'Bears lead, twenty-one to seventeen.', "It's up... and it's good!", 'Intercepted! Picked off at the forty!',
         'Goal! Blackhawks score!', 'The Bears are in the red zone.', "And that's the ballgame! Bears win it, twenty-four to twenty!"]
VOICES = [('michael', 'am_michael', 'a'), ('onyx', 'am_onyx', 'a'), ('george', 'bm_george', 'b')]


def voices():
    from kokoro import KPipeline
    os.makedirs(TMP, exist_ok=True)
    print('voices:')
    pipes = {}
    for name, voice, lang in VOICES:
        if lang not in pipes:
            pipes[lang] = KPipeline(lang_code=lang)
        parts = []
        for k, text in enumerate(LINES):
            audio = np.concatenate([np.asarray(a) for _, _, a in pipes[lang](text, voice=voice, speed=1.1)])
            raw = os.path.join(TMP, '%s-%d-raw.wav' % (name, k))
            sf.write(raw, audio, 24000)
            radio = os.path.join(TMP, '%s-%d-radio.wav' % (name, k))
            run(['ffmpeg', '-y', '-i', raw, '-af', 'aresample=%d,%s' % (SR, RADIO), '-ac', '1', radio])
            parts.append((raw, radio))
        for kind in ('radio', 'clean'):                                  # all the lines in a row, a second apart, over a light crowd
            t, lay = 0.6, []
            for raw, radio in parts:
                p = radio if kind == 'radio' else raw
                if kind == 'clean':
                    q = p[:-4] + '-44.wav'
                    run(['ffmpeg', '-y', '-i', p, '-ar', str(SR), '-ac', '1', q]); p = q
                a, _ = sf.read(p)
                lay.append((p, t, 1.0))
                t += len(a) / SR + 1.0
            if kind == 'clean' and name != 'michael':
                continue
            w = os.path.join(TMP, 'voice-%s-%s.wav' % (name, kind))
            mix(lay, t + 0.4, w, crowd_level=0.06 if kind == 'radio' else 0.0, crowd_shape=(0.1, 0.9))
            mp3(w, 'voice-%s%s' % (name, '' if kind == 'radio' else '-clean'))
        # the whole thing together: crowd, brass touchdown, the call over it, then the score
        bt = os.path.join(TMP, 'brass-touchdown-raw.wav')
        if os.path.exists(bt):
            a, _ = sf.read(parts[1][1]); b2, _ = sf.read(bt)
            total = 1.2 + len(b2) / SR + len(a) / SR + 0.8
            w = os.path.join(TMP, 'together-%s.wav' % name)
            mix([(bt, 0.6, 0.8), (parts[0][1], 3.1, 1.25), (parts[1][1], 0.9 + len(b2) / SR, 1.15)], total, w, crowd_level=0.28, crowd_shape=(0.15, 0.7))
            mp3(w, 'together-' + name)


# ---------- round 2: Michael, livelier (Dec 14: Jamie liked Michael without the radio, but "a little too staunch") ----------
LIVE_LINES = ['Touchdown! Touchdown, Bears!', 'And the Bears lead it, twenty-one to seventeen!', "Kick is up... it's GOOD!",
              'Picked off! Intercepted at the forty!', "That's the ballgame! Bears win, twenty-four to twenty!"]
PRESENCE = 'highpass=f=90,equalizer=f=3200:t=q:w=1.2:g=4,equalizer=f=200:t=q:w=1:g=-2,acompressor=threshold=0.12:ratio=3:attack=6:release=90:makeup=2,aecho=0.8:0.25:35:0.12'
ROUND2 = [('a-faster', 'am_michael', 1.22, 0, False, 'Faster, tighter delivery'),
          ('b-faster-brighter', 'am_michael', 1.22, 1, True, 'Faster, a touch higher, with a PA-style presence'),
          ('c-blend-puck', [('am_michael', 0.6), ('am_puck', 0.4)], 1.18, 1, True, 'Michael blended with a livelier voice (Puck)'),
          ('d-blend-fenrir', [('am_michael', 0.6), ('am_fenrir', 0.4)], 1.18, 0, True, 'Michael blended with a punchier voice (Fenrir)')]


def voices_round2():
    from kokoro import KPipeline
    os.makedirs(TMP, exist_ok=True)
    print('round 2 (Michael, livelier):')
    pipe = KPipeline(lang_code='a')
    for name, voice, speed, semis, presence, _ in ROUND2:
        if isinstance(voice, list):
            v = None
            for vn, w in voice:
                t = pipe.load_voice(vn) * w
                v = t if v is None else v + t
            voice = v
        lay, t = [], 0.5
        for k, text in enumerate(LIVE_LINES):
            audio = np.concatenate([np.asarray(a) for _, _, a in pipe(text, voice=voice, speed=speed)])
            raw = os.path.join(TMP, 'r2-%s-%d.wav' % (name, k))
            sf.write(raw, audio, 24000)
            af = []
            if semis:                                                  # a touch higher, same speed
                r = 2 ** (semis / 12.0)
                af.append('asetrate=%d,aresample=24000,atempo=%.4f' % (int(24000 * r), 1 / r))
            af.append('aresample=%d' % SR)
            if presence:
                af.append(PRESENCE)
            out = os.path.join(TMP, 'r2-%s-%d-44.wav' % (name, k))
            run(['ffmpeg', '-y', '-i', raw, '-af', ','.join(af), '-ac', '1', out])
            a, _ = sf.read(out)
            lay.append((out, t, 1.0))
            t += len(a) / SR + 0.9
        w = os.path.join(TMP, 'r2-%s.wav' % name)
        mix(lay, t + 0.3, w)
        mp3(w, 'michael2-' + name)


if __name__ == '__main__':
    want = sys.argv[1:] or ['--music', '--voices']
    if '--round2' in want:
        voices_round2()
    if '--music' in want or '--voices' in want:
        music()                                                        # (the voices' "together" mixes use the brass touchdown)
    if '--voices' in want:
        voices()
    shutil.rmtree(TMP, ignore_errors=True)
