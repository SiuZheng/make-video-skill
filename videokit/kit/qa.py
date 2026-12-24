"""Checking the work: frames at every cue and mid-transition as contact sheets, automatic checks of the text
and of the rendered file, and a spec check of a finished file (size, frame rate, codec, loudness, true peak).

The sheets are for looking at: open each one and go through the pro-look checklist (transitions mid-way,
lighting, text legibility and safe zones, the character in the scene, nothing overlapping).

The automatic checks (auto()) catch what code can, so reviews are spent on taste:
- text, measured on the page itself every 2nd frame (src/fx/probe.ts via scripts/probe.mjs): under YouTube's
  or TikTok's buttons and titles, too small to read on a phone, overlapping other text, running off the frame;
- the rendered file: stretches where the picture barely changes, gaps in the voice, strips of empty canvas along
  the frame's edge (a camera move leaving the edge uncovered), odd single frames, a blur snapping on or off in a
  shot (a speed threshold), a Short's loop seam, loudness and true peak;
- the sound effects, from the last build's parts (out/stems): ones buried under the voice and the music.
"""
import json
import re
import subprocess
import time
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw
from scipy.signal import lfilter, stft

from . import config, sound

# Where the platforms' own UI covers a 1080x1920 Short (YouTube's and TikTok's are close enough to share).
SHORTS_ZONES = [
    ('the top bar (search, camera)', 0, 0, 1080, 140),
    ("the buttons' column (like, comment, share)", 940, 960, 1080, 1920),
    ('the title and channel name at the bottom', 0, 1540, 1080, 1920),
]
LONG_MARGIN = 0.05  # a long video keeps its text inside the middle 90% of the frame
MIN_PX = {'short': 40, 'long': 28}  # labels are made 44+ / 30+ px; a little room for a scale-in
SEEN = 0.6  # opacity from which text counts as on screen
HOLD = {'zone': 0.25, 'off': 0.25, 'overlap': 0.25, 'small': 0.5}  # seconds a text problem must last to count
STILL = 2.5  # seconds of a picture that barely changes before it's worth a look
STILL_DIFF = 3.0  # mean change of the picture over 1 s (0-255, in blocks 1/54 of the width) below which it
#                   counts as barely changing. Calibrated on finished Shorts: an ending a reviewer called "barely
#                   moves" dips to 1.8-2.0 and a slow opening to 1.7; the fixed cut never stays under 3 for a second
CALM_BLOCK = 1.5  # a block (1/54 of the width) counts as moving when it changed by more than this over 1 s
CALM_SHARE = 0.25  # under this share of the frame moving, averaged over CALM_WIN s, the shot sits still
CALM_WIN = 2.0  # behind its character. Calibrated on a Short whose first cut looked too plain: it sat at 8-25%
#                 through four shots; the reworked cut (parallax, camera drift, ambient motion everywhere) never went
#                 under 30%
TEXT_PAD = 0.5  # both of those judge the picture apart from its text: the blocks under any text the probe measured in
TEXT_MOST = 0.75  # either frame of the pair compared (its box padded by TEXT_PAD of its size as seen, for its outline,
#                   shadow and glow) are left out, unless that is over TEXT_MOST of the frame (a title filling it): then
#                   the whole frame counts, as it does without measurements. A caption or title held on screen
#                   shouldn't count as a still picture, nor a changing one as a lively picture
POP = 20.0  # one-frame jumps (every frame, at 270 px wide, blocks of 5 px): a frame that differs from both
#             neighbours by more than this while they match each other is a single odd frame
WHIP_SWAP = 40.0  # a change this big on the very frame a blur starts (sharpness falling under WHIP_DROP of the
WHIP_DROP = 0.6   # frame before) = a shot's content swapping before the whip hides it. Calibrated on a pop that
#                   changed by 55 with sharpness 15 → 7.6; a clean whip starts at ~31
CUT = 38.0  # a hard cut: a change this big with no blur; two within CUT_GAP s is worth a look (one Short had a
CUT_GAP = 1.2  # stray jump 0.97 s after its loop cut; intended cuts sit seconds apart)
SNAP = 5.0  # a blur snapping on or off in a shot: the centre's sharpness (the variance of the Laplacian's sideways
SNAP_PARTS = 2.5  # or its up-and-down half over the middle third - a motion blur is one-way, and the other way's detail
SNAP_HOLD = 0.2   # would hide it) steps SNAP-fold from one frame to the next, its median ninth SNAP_PARTS-fold (a blur
SNAP_MOVE = 1.1   # softens all of the middle; a title leaving or a panel sliding in, only part), and it stays that
#                   way SNAP_HOLD s or more while the picture moves under SNAP_MOVE (its change from the frame before
#                   over its own block-to-block contrast: about the 5 px blocks it travels a frame), on the step and for
#                   any 0.1 s. Calibrated on a slow push into an ending that crossed a blur's speed threshold:
#                   sideways sharpness 166 → 1 and, half a second later, 1 → 181, moving 0.8
#                   (the whole Laplacian fell 17-fold there, but a 4-8 px sideways blur in a smoother scene only 2-5-
#                   fold; along the blur, 6-90-fold); the whips, crash zooms and slides in six Shorts move 1.4 or
#                   more, or are soft under 0.2 s
VOICE_GAP = 0.7  # film seconds without a word
EDGE = 6  # an uncovered edge: the scene's empty fill showing where the picture doesn't reach. Told from scenery by what
EDGE_DARK = 80  # a camera can uncover: a band from a corner (or from a strip along the next side) over a quarter of the side
EDGE_LIT = 2.5  # or more, 4+ px deep at 1080 wide, one flat colour no lighter than EDGE_DARK (every scene in the kit is laid
#                 on a dark fill), shaded only by the vignette (never EDGE_LIT lighter toward a corner, as a lit bar or a
#                 tilted outline gets), ending in a sharp step (EDGE within 4 px) to a picture that stays different (not a
#                 thin grid line or outline with the same fill past it), along one straight line tilted 3 degrees at most
#                 and square into the corner (the old TV's bezel rounds into it): along the whole side, or thinning out
#                 where it stops (a band that stops while still deep is something in the scene). Not on a screen gone
#                 mostly dark (a fade, the old TV switching off). So scenery at the edge (cable runs, panel tops, table
#                 rims, rails, stickers, outlines) doesn't count
BURIED = (18.0, 5.0, 2.0)  # an effect nobody hears: over 18 dB under the voice, over 5 dB under the music, and its best
#                            third-octave band (315 Hz-10 kHz, what a phone plays) under 2 dB over both together.
#                            Calibrated on a buried creak (22, 10, -0.1); every other effect in that Short was clear
REPEAT = 0.25  # s: repeats of one put() this close (scrubbing, steps, a patter) are one sound, heard if any of them is
SEAM = 3.0  # mean difference (0-255) between a looping Short's last frame and its first


def stills(proj, frames, comp='Main'):
    """Render single frames (film frame numbers) -> out/stills/<comp>_<frame>.png."""
    from . import gpu

    proj = Path(proj)
    frames = sorted({int(f) for f in frames})
    gl = gpu.mode(proj)
    subprocess.run(f'node scripts/stills.mjs --comp={comp} ' + (f'--gl={gl} ' if gl else '') + ' '.join(map(str, frames)), cwd=proj, shell=True, check=True)
    return [proj / 'out' / 'stills' / f'{comp}_{f:05d}.png' for f in frames]


def sheet(paths, out, cols=None, labels=None, width=None):
    """Tile images into one contact sheet (labels written top-left)."""
    ims = [Image.open(p).convert('RGB') for p in paths]
    w0, h0 = ims[0].size
    portrait = h0 > w0
    cols = cols or (7 if portrait else 4)
    tw = width or (270 if portrait else 480)
    th = round(tw * h0 / w0)
    rows = (len(ims) + cols - 1) // cols
    canvas = Image.new('RGB', (tw * cols, th * rows), (18, 18, 22))
    for k, im in enumerate(ims):
        im = im.resize((tw, th))
        if labels:
            ImageDraw.Draw(im).text((6, 4), labels[k], fill=(255, 226, 120))
        canvas.paste(im, ((k % cols) * tw, (k // cols) * th))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)
    return out


def moments(proj, comp='Main'):
    """[(film seconds, label)] worth looking at: every cue (a beat after it lands) and every transition."""
    proj = Path(proj)
    if comp.startswith('Short-'):
        d = json.loads((proj / 'src' / 'shorts' / 'shorts.json').read_text(encoding='utf-8'))[comp[6:]]
        out = [(0.0, 'first frame')] + [(t + 0.35, name) for name, t in d['cues'].items()] + [(d['duration'] - 0.1, 'last frame')]
        return sorted(out)
    tl = json.loads((proj / 'src' / 'timeline.json').read_text(encoding='utf-8'))
    sp = tl['speed']
    out = [(0.0, 'first frame')]
    out += [(t / sp + 0.35, name) for name, t in tl['cues'].items()]
    out += [(s['start'] / sp, f"into {s['n']}: {tl['moves'].get(str(s['n']), 'cut')}") for s in tl['sections'] if s['n'] > 1]
    out.append((tl['duration'] / sp - 0.1, 'last frame'))
    return sorted(out)


def check(proj, comp='Main', every=None, sheets=True, video=None):
    """Render the moments (or a frame every `every` seconds) as contact sheets in out/qa/, then run the
    automatic checks (auto)."""
    proj = Path(proj)
    if sheets:
        fps = config.settings(proj).get('fps', 30)
        ms = moments(proj, comp) if not every else [(k * every, f'{k * every:.0f}s') for k in range(int(_length(proj, comp) / every) + 1)]
        frames = [round(t * fps) for t, _ in ms]
        paths = stills(proj, frames, comp)
        by_frame = {round(t * fps): f'{t:.1f}s {label}' for t, label in ms}
        per = 14 if comp.startswith('Short-') or config.settings(proj).get('format') == 'short' else 16
        for k in range(0, len(paths), per):
            chunk = paths[k:k + per]
            labels = [by_frame.get(int(p.stem.split('_')[-1]), p.stem) for p in chunk]
            print('sheet:', sheet(chunk, proj / 'out' / 'qa' / f'{comp}_{k // per + 1}.png', labels=labels))
    return auto(proj, comp, video)


def _length(proj, comp):
    if comp.startswith('Short-'):
        return json.loads((Path(proj) / 'src' / 'shorts' / 'shorts.json').read_text(encoding='utf-8'))[comp[6:]]['duration']
    tl = json.loads((Path(proj) / 'src' / 'timeline.json').read_text(encoding='utf-8'))
    return tl['duration'] / tl['speed']


# ------------------------------------------------------------------ automatic checks ----

def auto(proj, comp='Main', video=None, text=True):
    """The automatic checks -> out/qa/<comp>_checks.md (also printed); returns (problems, notes).
    video: the rendered file to check (default: the newest of out/<comp>.mp4, the animatic and the final).
    Problems are defects to fix; notes are worth a look (pacing is a judgment)."""
    proj = Path(proj)
    problems, notes, passed, about = [], [], [], []
    data = probe(proj, comp) if text else _measured(proj, comp)  # (the motion checks leave this text out too)
    if text and data:
        got = text_problems(data)
        problems += got
        about.append(f"Text: measured on 1 frame in {data['every']} of {comp}, as it is in src/ now.")
        if not got:
            passed.append('all text is inside the safe zones, big enough, not overlapping and inside the frame')
    got, ok, said = buried_effects(proj, comp)
    problems += got
    passed += ok
    about.append(said)
    video = Path(video) if video else _latest_render(proj, comp)
    if video and video.exists():
        stale = _newest_source(proj) > video.stat().st_mtime
        about.append(f'Picture and sound: {_rel(video, proj)} (rendered {time.strftime("%Y-%m-%d %H:%M", time.localtime(video.stat().st_mtime))})'
                     + (' - older than the latest change in src/ or the mix: render again for current results.' if stale else '.'))
        p, n, ok, masked = video_problems(video, proj, comp, data)
        problems += p
        notes += n
        passed += ok
        about.append(_motion_said(proj, comp, data, masked, text))
    else:
        about.append('Picture and sound: no render yet (vk.py render or vk.py animatic, then run this again).')
    lines = [f'# Automatic checks: {comp}', '', f'Run {time.strftime("%Y-%m-%d %H:%M")}. ' + ' '.join(about), '']
    lines += ['## Problems (fix these)', ''] + ([f'- {_span(a, b)}: {what}' for _, _, a, b, what in sorted(problems, key=lambda p: p[2])] or ['- none']) + ['']
    lines += ['## Worth a look (pacing)', ''] + ([f'- {_span(a, b)}: {what}' for _, _, a, b, what in sorted(notes, key=lambda p: p[2])] or ['- none']) + ['']
    lines += ['## Passed', ''] + [f'- {p}' for p in passed] + ['']
    out = proj / 'out' / 'qa' / f'{comp}_checks.md'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text('\n'.join(lines), encoding='utf-8')
    shown = [ln for ln in lines if ln.startswith('- ') or ln.startswith('## ')]
    print('\n'.join(shown[:60]) + (f'\n... ({len(shown) - 60} more lines)' if len(shown) > 60 else ''))
    print(f'-> {out}')
    return problems, notes


def probe(proj, comp='Main', every=2):
    """Measure the text on every `every`th frame (scripts/probe.mjs) -> the measurements, or None for a
    project made before the probe existed."""
    from . import gpu

    proj = Path(proj)
    if not (proj / 'scripts' / 'probe.mjs').exists() or not (proj / 'src' / 'fx' / 'probe.ts').exists():
        print('text checks skipped: this project predates them (copy scripts/probe.mjs, src/fx/probe.ts and '
              'src/fx/fingerprint.ts from videokit/template)')
        return None
    out = proj / 'out' / 'qa' / f'{comp}_probe.json'
    gl = gpu.mode(proj)
    subprocess.run(f'node scripts/probe.mjs --comp={comp} --every={every} --out="{out}"' + (f' --gl={gl}' if gl else ''),
                   cwd=proj, shell=True, check=True)
    return json.loads(out.read_text(encoding='utf-8'))


def _measured(proj, comp='Main'):
    """The text as the probe last measured it (out/qa/<comp>_probe.json), or None."""
    f = Path(proj) / 'out' / 'qa' / f'{comp}_probe.json'
    return json.loads(f.read_text(encoding='utf-8')) if f.exists() else None


def text_problems(data):
    """[(kind, key, from_s, to_s, what)] from the probe's measurements, each lasting at least HOLD[kind]."""
    W, H, fps, every = data['width'], data['height'], data['fps'], data['every']
    kind = 'short' if H > W else 'long'
    hits = {}

    def hit(k, key, f, v):
        hits.setdefault((k, key), []).append((f, v))

    for f, fr in sorted((int(k), v) for k, v in data['frames'].items()):
        items = [x for x in fr['x'] if x[6] >= SEEN and x[5] >= 4]
        inks = [_ink(*x[:5]) for x in items]
        for (text, *_, px, _op), (l, t, r, b) in zip(items, inks):
            if kind == 'short':
                for zone, zl, zt, zr, zb in SHORTS_ZONES:
                    if min(r, zr) - max(l, zl) > 8 and min(b, zb) - max(t, zt) > 8:
                        hit('zone', (text, zone), f, (l, t, r, b))
            else:
                mx, my = W * LONG_MARGIN, H * LONG_MARGIN
                if l < mx - 4 or t < my - 4 or r > W - mx + 4 or b > H - my + 4:
                    hit('zone', (text, 'outside the middle 90% of the frame'), f, (l, t, r, b))
            if l < -8 or t < -8 or r > W + 8 or b > H + 8:
                hit('off', (text,), f, (l, t, r, b))
            if px < MIN_PX[kind]:
                hit('small', (text,), f, px)
        # overlaps: two different texts whose letters cover each other (copies of the same text - motion-blur
        # samples, colour splits - don't count)
        core = [(x[0], *ink) for x, ink in zip(items, inks)]
        for i in range(len(core)):
            for j in range(i + 1, len(core)):
                a, c = core[i], core[j]
                if a[0] == c[0]:
                    continue
                ix, iy = min(a[3], c[3]) - max(a[1], c[1]), min(a[4], c[4]) - max(a[2], c[2])
                least = min((a[3] - a[1]) * (a[4] - a[2]), (c[3] - c[1]) * (c[4] - c[2]))
                if ix > 0 and iy > 0 and least > 0 and ix * iy / least >= 0.25:
                    hit('overlap', tuple(sorted((a[0], c[0]))), f, ix * iy / least)
    out = []
    for (k, key), fs in hits.items():
        fs.sort()
        run = [fs[0]]
        for item in fs[1:] + [None]:
            if item is not None and item[0] - run[-1][0] <= 2 * every + 1:
                run.append(item)
                continue
            a, b = run[0][0] / fps, (run[-1][0] + every) / fps
            if b - a >= HOLD[k]:
                out.append((k, key, a, b, _say(k, key, [v for _, v in run], kind, W, H)))
            if item is not None:
                run = [item]
    return out


def _ink(text, l, t, w, h):
    """Where the letters are inside a piece of text's line box, which also holds the room above and below
    them (Inter: ascender 0.97 em, descender 0.24, letters from ~0.76 em above the baseline): from the top of
    the tallest letters to the baseline, or to the descenders' feet when the text has any."""
    return l + 0.01 * w, t + 0.17 * h, l + 0.99 * w, t + (0.97 if re.search(r'[gjpqy,;()\[\]{}]', text) else 0.81) * h


def _say(k, key, vals, kind, W, H):
    q = lambda s: '"' + (s if len(s) <= 40 else s[:38] + '…') + '"'  # noqa: E731
    if k == 'small':
        return f'{q(key[0])} is {min(vals):.0f} px on screen (make it {44 if kind == "short" else 30}+)'
    if k == 'overlap':
        return f'{q(key[0])} overlaps {q(key[1])}'
    l, t, r, b = (min(v[0] for v in vals), min(v[1] for v in vals), max(v[2] for v in vals), max(v[3] for v in vals))
    where = f'x {l:.0f}-{r:.0f}, y {t:.0f}-{b:.0f}'
    if k == 'off':
        return f'{q(key[0])} runs off the frame ({where})'
    return f'{q(key[0])} is under {key[1]} ({where})' if kind == 'short' else f'{q(key[0])} is {key[1]} ({where})'


def buried_effects(proj, comp='Main'):
    """(problems, passed, what it measured or why it was skipped): the effects nobody can hear (BURIED), from what the
    last build left in out/stems (kit.sound.save_stems): when each put() sounds, and the levels the master gives the
    parts. Each is measured on all the effects playing in its time, so one covered by a louder effect isn't flagged."""
    st = Path(proj) / 'out' / 'stems'
    if comp != 'Main':
        return [], [], 'Sound effects: check skipped (it only covers the main video).'
    if not all((st / f).exists() for f in ('mix.json', 'voice.wav', 'bed.wav', 'fx.wav', 'talk.wav')):
        return [], [], "Sound effects: check skipped, the last build didn't save its parts in out/stems (vk.py build, then run this again)."
    mix = json.loads((st / 'mix.json').read_text(encoding='utf-8'))
    said = f'Sound effects: {len(mix["effects"])} measured on the parts of the last build ({time.strftime("%Y-%m-%d %H:%M", time.localtime((st / "mix.json").stat().st_mtime))}).'
    duck = sound.ducking(sf.read(st / 'talk.wav')[0], mix['duck'])
    runs = []  # repeats of one line close together are one sound
    for e in mix['effects']:
        run = next((r for r in reversed(runs) if r[-1]['line'] == e['line'] and e['start'] - r[-1]['end'] <= REPEAT), None)
        if run and e['line']:
            run.append(e)
        else:
            runs.append([e])
    found = []  # [name, from, to, lines, levels], neighbours with the same sound joined
    for run in runs:
        levels = []
        for e in run:
            levels.append(_under(st, duck, mix['fx_gain'], e['start'], e['end']))
            if not (levels[-1][0] > BURIED[0] and levels[-1][1] > BURIED[1] and levels[-1][2] < BURIED[2]):
                break  # this one is heard
        else:
            name, a, b = _sound_name(run[0]['code']), run[0]['start'], max(e['end'] for e in run)
            last = next((f for f in reversed(found) if f[0] == name and a - f[2] <= 0.05), None)
            if last:
                last[2] = max(last[2], b)
                last[3].add(run[0]['line'])
                last[4].extend(levels)
            else:
                found.append([name, a, b, {run[0]['line']}, levels])
    problems = []
    for name, a, b, lines, levels in found:
        voice, music, _ = np.median(levels, 0)
        where = f'build.py line{"s" if len(lines) > 1 else ""} {", ".join(map(str, sorted(lines)))}'
        problems.append(('buried', name, a, b, f"the {name} at {a:.2f} s can't be heard ({where}): {voice:.0f} dB under the voice and {music:.0f} dB under the music (make it louder, move it into a gap, or drop it)"))
    return problems, [] if problems or not runs else ['no sound effect is buried under the voice and the music'], said


def _sound_name(code):
    """What a put() line plays: 'creak' for put(cue['stretch'], sd.creak(0.4), ...)."""
    calls = [c for mod, c in re.findall(r'((?:\w+\.)?)([A-Za-z_]\w*)\(', code) if mod != 'np.' and c not in ('put', 'F', 'max', 'min', 'len', 'int', 'float', 'round')]
    return calls[0].replace('_', ' ') if calls else 'effect'


def _under(st, duck, fx_gain, a, b):
    """From a to b (film s), in the finished mix: (how many dB the effects sit under the voice, under the music, how far
    their best third-octave band stands over voice + music: the middle value of its 10 ms steps). K-weighted levels;
    the master's own gain and limiter move all three parts alike, so they cancel out."""
    sr, hop = sound.SR, sound.SR // 100
    k0 = max(0, int(a * 100) - 50)  # half a second of run-up for the filters, on a whole step
    i, j = int(a * sr) - k0 * hop, int(b * sr) - k0 * hop
    level, bands = {}, {}
    for part in ('voice', 'bed', 'fx'):
        x = sf.read(st / f'{part}.wav', start=k0 * hop, stop=min(len(duck), int(b * sr) + sr // 10), always_2d=True)[0]
        x = x * (duck[k0 * hop:k0 * hop + len(x)] if part == 'bed' else fx_gain if part == 'fx' else 1)
        level[part] = 10 * np.log10((_k_weighted(x)[i:max(j, i + 1)] ** 2).mean(0).sum() + 1e-12)
        f, _, z = stft(x.mean(1), sr, nperseg=2048, noverlap=2048 - hop)
        p = np.abs(z[:, int(a * 100) - k0:max(int(b * 100), int(a * 100) + 1) - k0]) ** 2
        bands[part] = np.stack([p[(f >= c / 2 ** (1 / 6)) & (f < c * 2 ** (1 / 6))].sum(0) for c in 1000 * 2 ** (np.arange(-5, 11) / 3)])
    over = 10 * np.log10((bands['fx'] + 1e-14) / (bands['voice'] + bands['bed'] + 1e-9))
    own = bands['fx'] > bands['fx'].max() / 1000  # (not its faint leftovers, 30 dB down)
    return level['voice'] - level['fx'], level['bed'] - level['fx'], float(np.median(np.where(own, over, -99).max(0)))


def _k_weighted(x):
    """ITU-R BS.1770's loudness filter (a high shelf, then a low cut) at kit.sound's sample rate."""
    k, q = np.tan(np.pi * 1681.974450955533 / sound.SR), 0.7071752369554196
    vh = 10 ** (3.999843853973347 / 20)
    vb, a0 = vh ** 0.4996667741545416, 1 + k / q + k * k
    x = lfilter(np.array([vh + vb * k / q + k * k, 2 * (k * k - vh), vh - vb * k / q + k * k]) / a0, [1, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0], x, axis=0)
    k, q = np.tan(np.pi * 38.13547087602444 / sound.SR), 0.5003270373238773
    a0 = 1 + k / q + k * k
    return lfilter([1, -2, 1], [1, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0], x, axis=0)


def video_problems(video, proj=None, comp='Main', text=None):
    """(problems, notes, passed, whether the motion checks left the text out) for a rendered file (text: the probe's
    measurements, or None): still stretches, gaps in the voice (Main, from the
    timeline), uncovered strips along the edges, one-frame jumps, blur snaps, a Short's loop seam (picture and sound),
    loudness."""
    info = json.loads(subprocess.run([config.FFPROBE, '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration',
                                      '-of', 'json', str(video)], capture_output=True, text=True, check=True).stdout)
    W, H = info['streams'][0]['width'], info['streams'][0]['height']
    dur = float(info['format']['duration'])
    short = H > W
    problems, notes, passed = [], [], []
    # the picture, 10 times a second, in grey
    rate = 10
    bs = max(1, W // 54)  # blocks for "how much changed": 54 across, whatever the size
    small, edges = [], []
    p = subprocess.Popen([config.FFMPEG, '-v', 'error', '-i', str(video), '-vf', f'fps={rate},format=gray', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    size = W * H
    while True:
        buf = p.stdout.read(size)
        if len(buf) < size:
            break
        fr = np.frombuffer(buf, np.uint8).reshape(H, W).astype(np.float32)
        small.append(fr[:H // bs * bs, :W // bs * bs].reshape(H // bs, bs, W // bs, bs).mean((1, 3)))
        edges.append(_flat_edges(fr, max(1, round(W / 540))))
    p.wait()
    times = np.arange(len(small)) / rate
    # each block's change over the second before each sample: the picture's, apart from its text (TEXT_PAD)
    masks = _text_masks(text, len(small), rate, W, H, bs)
    moved = []
    for i in range(len(small)):
        d = np.abs(small[i] - small[max(0, i - rate)])
        keep = None if masks is None else ~(masks[i] | masks[max(0, i - rate)])
        moved.append(d[keep] if keep is not None and keep.mean() >= 1 - TEXT_MOST else d.ravel())
    # still stretches: little change from one second to the next
    change = np.array([d.mean() for d in moved])
    still = change < STILL_DIFF
    still[:rate] = False  # (the first second has nothing to compare with)
    words = _words(proj, comp) if proj else []
    for a, b in _runs(still, times, 1 / rate):
        a = max(0.0, a - 1)  # (each sample compares with the picture a second earlier)
        if b - a >= STILL:
            talking = any(wa < b and wb > a for wa, wb in words)
            notes.append(('still', None, a, b, 'the picture barely changes' + ('' if not words else ' (the voice is talking over it)' if talking else ' and nobody is talking')))
    if not any(n[0] == 'still' for n in notes):
        passed.append(f'no still stretch of {STILL:g} s or more')
    # calm shots: only a small part of the frame moves (the character) while the rest sits still
    share = np.array([(d > CALM_BLOCK).mean() for d in moved])
    win = int(CALM_WIN * rate)
    roll = np.array([share[max(rate, i - win + 1):i + 1].mean() if i >= rate else 1.0 for i in range(len(share))])
    calm = roll < CALM_SHARE
    spans = []
    for a, b in _runs(calm, times, 1 / rate):
        a = max(0.0, a - CALM_WIN)  # (each sample sums up the seconds before it)
        if b - a >= CALM_WIN + 0.3:
            if spans and a <= spans[-1][1]:
                spans[-1][1] = b
            else:
                spans.append([a, b])
    for a, b in spans:
        low = roll[(times >= a) & (times <= b)].min()
        notes.append(('calm', None, a, b, f'only {low * 100:.0f}% of the frame moves: the background sits still (add camera drift, parallax layers or ambient motion)'))
    if not any(n[0] == 'calm' for n in notes):
        passed.append(f'the frame stays alive: at least {CALM_SHARE * 100:.0f}% of it moving over any {CALM_WIN:g} s')
    # gaps in the voice
    if words:
        gaps = [(b0, a1) for (_, b0), (a1, _) in zip(words, words[1:]) if a1 - b0 >= VOICE_GAP]
        for a, b in gaps:
            notes.append(('gap', None, a, b, f'no voice for {b - a:.1f} s'))
        if words[0][0] > 0.6:
            notes.append(('gap', None, 0, words[0][0], f'the voice starts {words[0][0]:.1f} s in (the hook should be heard at once)'))
        if not gaps:
            passed.append(f'no gap in the voice of {VOICE_GAP:g} s or more')
    # strips of empty canvas along the edges, in two or more samples in a row
    for side in ('top', 'bottom', 'left', 'right'):
        flags = np.array([side in e for e in edges])
        for a, b in _runs(flags, times, 1 / rate):
            if b - a >= 0.2 - 1e-6:
                problems.append(('edge', side, a, b, f'the empty canvas shows along the {side} edge (a camera zoom under ~1.04, a roll or a move leaving the edge uncovered?)'))
    if not any(pr[0] == 'edge' for pr in problems):
        passed.append('no uncovered strip along the frame edges')
    # a Short loops: the last frame should lead into the first, the sound too
    if short:
        seam = float(np.abs(_frame(video, W, H, 'first') - _frame(video, W, H, 'last')).mean())
        if seam > SEAM:
            problems.append(('seam', None, dur - 0.1, dur, f'the loop jumps: the last frame differs from the first by {seam:.1f}/255'))
        else:
            passed.append(f'loop seam: picture {seam:.1f}/255')
        lvl = _seam_levels(video)
        if lvl is not None:
            jump = abs(lvl[0] - lvl[1])
            if jump > 6 and max(lvl) > -45:
                problems.append(('seam', None, dur - 0.1, dur, f'the sound jumps {jump:.0f} dB at the loop ({lvl[0]:.0f} -> {lvl[1]:.0f} dBFS)'))
            else:
                passed.append(f'loop seam: sound {jump:.1f} dB')
    # one-frame jumps, frame by frame: odd single frames, content swapping as a whip starts, cuts too close, a blur
    # snapping on or off in a shot
    pops, swaps, cuts, snaps = _jumps(video)
    for t in pops:
        problems.append(('pop', None, t, t + 1 / 30, 'a single odd frame (it differs from both neighbours, which match each other)'))
    for t in swaps:
        problems.append(('pop', None, t, t + 1 / 30, 'the picture changes on the first frame of a blur: a shot swapping its content before the whip hides it?'))
    for a, b in zip(cuts, cuts[1:]):
        if b - a < CUT_GAP:
            notes.append(('cuts', None, a, b, f'two hard cuts {b - a:.2f} s apart: is the second one meant (a jump inside a shot?)'))
    if not pops and not swaps:
        passed.append('no one-frame pops' + (f' ({len(cuts)} hard cuts)' if cuts else ''))
    for a, b, what in snaps:
        problems.append(('blur', None, a, b, what))
    if not snaps:
        passed.append(f'no blur snapping on or off in a shot (the centre never turns {SNAP:g}-fold softer or sharper in a frame while the picture barely moves)')
    # loudness
    loud, tp = sound.measure(video)
    if abs(loud - config.LOUDNESS) > 1.0 or tp > config.TRUE_PEAK + 0.2:
        problems.append(('loud', None, 0, dur, f'{loud:.1f} LUFS, true peak {tp:.1f} dBTP (want {config.LOUDNESS:g} ±1 LUFS, peak ≤ {config.TRUE_PEAK:g})'))
    else:
        passed.append(f'loudness {loud:.1f} LUFS, true peak {tp:.1f} dBTP')
    return problems, notes, passed, masks is not None


def _text_masks(data, n, rate, W, H, bs):
    """[n, rows, columns] bool: for each of n samples of a W x H video (`rate` a second, in blocks of bs px), the blocks
    under its text - every piece the probe measured (`data`) on the frames on either side of it, padded by TEXT_PAD of
    its size as seen. None without measurements, or with ones of another shape than the video."""
    if not data or abs(data['width'] / data['height'] - W / H) > 0.01:
        return None
    sx, sy, fps, every = W / data['width'], H / data['height'], data['fps'], data['every']
    rows, cols = H // bs, W // bs
    boxes = {}  # measured frame: [(first row, row after, first column, column after)]
    for f, fr in data['frames'].items():
        boxes[int(f)] = []
        for x in fr['x']:
            (l, t, w, h), e = x[1:5], TEXT_PAD * x[5]
            r0, r1 = max(0, int((t - e) * sy // bs)), min(rows, int(np.ceil((t + h + e) * sy / bs)))
            c0, c1 = max(0, int((l - e) * sx // bs)), min(cols, int(np.ceil((l + w + e) * sx / bs)))
            if r1 > r0 and c1 > c0:
                boxes[int(f)].append((r0, r1, c0, c1))
    masks = np.zeros((n, rows, cols), bool)
    for i in range(n):
        f = round(i * fps / rate)
        for g in range(f - every + 1, f + every):  # (the measured frames on either side of it)
            for r0, r1, c0, c1 in boxes.get(g, ()):
                masks[i, r0:r1, c0:c1] = True
    return masks


def _jumps(video):
    """Every frame at 270 px wide in grey: (odd single frames, blur-start swaps, hard cuts) as film seconds, and the
    blur snaps [(from, to, what)]."""
    w, h = 270, 480
    p = subprocess.Popen([config.FFMPEG, '-v', 'error', '-i', str(video), '-vf', f'scale={w}:{h},format=gray', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    small, sharp, bright, tex = [], [], [], []
    axes = {'sideways': ([], []), 'up and down': ([], [])}  # the centre's sharpness each way: (whole, ninths)
    while True:
        buf = p.stdout.read(w * h)
        if len(buf) < w * h:
            break
        fr = np.frombuffer(buf, np.uint8).reshape(h, w).astype(np.float32)
        small.append(fr.reshape(h // 5, 5, w // 5, 5).mean((1, 3)))
        sharp.append(float(np.abs(np.diff(fr, axis=1)).mean() + np.abs(np.diff(fr, axis=0)).mean()))
        bright.append(float(fr.mean()))
        tex.append(float(np.abs(np.diff(small[-1], axis=0)).mean() + np.abs(np.diff(small[-1], axis=1)).mean()) / 2)
        # centre sharpness: the variance of the Laplacian's two halves (the second difference sideways, and up and
        # down) over the middle third of the frame, and over each ninth of it
        m = fr[h // 3:2 * h // 3, w // 3:2 * w // 3]
        for (whole, ninths), lap in zip(axes.values(), (m[1:-1, :-2] + m[1:-1, 2:] - 2 * m[1:-1, 1:-1], m[:-2, 1:-1] + m[2:, 1:-1] - 2 * m[1:-1, 1:-1])):
            whole.append(float(lap.var()))
            ph, pw = lap.shape[0] // 3, lap.shape[1] // 3
            ninths.append([float(lap[r * ph:(r + 1) * ph, k * pw:(k + 1) * pw].var()) for r in range(3) for k in range(3)])
    p.wait()
    fps = 30.0
    n = len(small)
    d = [0.0] + [float(np.abs(small[i] - small[i - 1]).mean()) for i in range(1, n)]
    pops, swaps, cuts = [], [], []
    for i in range(1, n - 1):
        skip = float(np.abs(small[i + 1] - small[i - 1]).mean())
        lo = min(d[i], d[i + 1])
        if lo > POP and skip < 0.35 * lo:
            pops.append(round(i / fps, 2))
        # (a flash also flattens the picture, but it's a pulse: the brightness spikes and falls back within a few
        # frames - a camera shutter's went 214 → 96; a whip's content stays)
        flash = max(bright[i:i + 4]) - bright[min(i + 6, n - 1)] > 40
        if d[i] > WHIP_SWAP and sharp[i - 1] > 10 and min(sharp[i], sharp[i + 1]) < WHIP_DROP * sharp[i - 1] and not flash:
            swaps.append(round(i / fps, 2))
        if d[i] > CUT and sharp[i] > 0.75 * sharp[i - 1] and (not cuts or i / fps - cuts[-1] > 0.1):
            cuts.append(round(i / fps, 2))
    return pops, swaps, cuts, _snaps({way: (c, np.array(ninths)) for way, (c, ninths) in axes.items()}, d, tex, fps)


def _snaps(axes, d, tex, fps):
    """[(from, to, what)]: a blur switching on or off at a speed threshold - the middle of the frame turning SNAP-fold
    softer (or sharper) one way in a single frame, all over it, for SNAP_HOLD s or more inside one shot, while the
    picture moves too little to need a blur. axes: {way: (the centre's sharpness that way, the same per ninth)}."""
    n, f = len(d), 10.0  # (f: a floor, so the tiny numbers of near-black frames make no steps)
    move = [d[j] / max(tex[j], tex[max(j - 1, 0)], 1e-3) for j in range(n)]  # about the 5 px blocks travelled a frame
    # a hard cut: one big change with calm on a side of it (a whip's big changes come in a row)
    cut = [d[j] > CUT and min(d[j - 1] if j else 0, d[j + 1] if j + 1 < n else 0) < CUT / 2 for j in range(n)]
    hits = []
    for way, (c, ninths) in axes.items():
        for i in range(1, n):
            r = (c[i] + f) / (c[i - 1] + f)
            if 1 / SNAP < r < SNAP or move[i] >= SNAP_MOVE:
                continue  # (a blur alone barely moves the picture: a step that does is a cut, a zoom or a swap)
            part = np.exp(np.median(np.log((ninths[i] + f) / (ninths[i - 1] + f))))
            if (part > 1 / SNAP_PARTS) if r < 1 else (part < SNAP_PARTS):
                continue  # only part of the middle changed: something came or went
            soft = 0.4 * max(c[i - 1], c[i])
            a = b = i  # the soft frames a..b-1: on from a drop, back from a rise, never across a cut
            if r < 1:
                while b < n and c[b] < soft and (b == i or not cut[b]):
                    b += 1
            else:
                while a > 0 and c[a - 1] < soft and not cut[a]:
                    a -= 1
            if b - a < round(SNAP_HOLD * fps):
                continue
            # never fast for 0.1 s on end: a whip or a slide is (its blur hides real motion); a pose swap is one frame
            ms = [move[j] for j in sorted({*range(a, b), i}) if not cut[j]]
            if max(min(ms[k:k + 3]) for k in range(max(1, len(ms) - 2))) < SNAP_MOVE:
                hits.append([a, b, way, (c[i - 1], c[i]) if r < 1 else None, (c[i - 1], c[i]) if r > 1 else None])
    # a blur that snaps on and off again is one stretch, found from both ends
    spans = []
    for a, b, way, on, off in sorted(hits, key=lambda x: x[0]):
        if spans and a <= spans[-1][1]:
            s = spans[-1]
            s[1], s[3], s[4] = max(s[1], b), s[3] or on, off or s[4]
        else:
            spans.append([a, b, way, on, off])
    out = []
    for a, b, way, on, off in spans:
        if on:
            what = f'the centre blurs {way} in one frame (sharpness {on[0]:.0f} → {on[1]:.0f})' + (f' and clears in one frame ({off[0]:.0f} → {off[1]:.0f})' if off else '')
            cause = 'a blur that switches on at a speed threshold: ramp it in from zero, or keep it off for slow moves'
        else:
            what = f'a {way} blur on the centre clears in one frame (sharpness {off[0]:.0f} → {off[1]:.0f}) after {(b - a) / fps:.1f} s'
            cause = 'a blur that switches off at a speed threshold: ramp it out to zero, or keep it off for slow moves'
        out.append((a / fps, b / fps, f'{what} while the picture barely moves - {cause}'))
    return out


def _flat_edges(fr, k):
    """Which sides of a frame show a strip of empty canvas (EDGE above); k: 1 px at 540 wide, 2 at 1080. None on a
    screen gone mostly dark (a fade, the old TV switching off): over half of it at its darkest level."""
    sides = {side for side, a in (('top', fr), ('bottom', fr[::-1]), ('left', fr.T), ('right', fr.T[::-1])) if _canvas_strip(a, k)}
    small = fr[::4, ::4]
    return set() if sides and (small <= np.percentile(small, 1) + EDGE / 2).mean() > 0.5 else sides


def _canvas_strip(a, k, parts=32):
    """True when the empty canvas shows along the edge in row 0 of `a` (its rows run along that side). In each of 32
    parts of the side: the outer 2k px flat and dark, one flat band from the edge down to a sharp step (where it ends)
    to a picture that stays different. Then a row of parts that have one (past holes of up to two parts): a quarter of
    the side or more, one colour shaded only by the vignette, ending on one straight line, and reaching a corner -
    every part out to it more of the same fill, deeper (a strip along the next side), or none. Along the whole side,
    or thinning out where it stops."""
    D, n = a.shape[0] // 4, a.shape[1]
    seg = n // parts
    band = a[:D, :seg * parts].reshape(D, parts, seg)
    m = band.mean(2)  # each row's level, part by part
    outer = band[:2 * k].mean(0)
    lvl = outer.mean(1)
    plain = (outer.std(1) < 3) & (lvl <= EDGE_DARK)  # the outer 2k px flat and dark
    reach = np.zeros(parts)  # how deep the flat band goes
    depth = np.zeros(parts)  # where it ends in a sharp step (0: it doesn't)
    for s in np.nonzero(plain)[0]:
        off = np.abs(m[:, s] - lvl[s])
        far = np.nonzero(off > EDGE / 2)[0]
        reach[s] = far[0] if len(far) else D
        rise = off[far[0]:far[0] + 2 * k + 1] if len(far) else None
        if not len(far) or far[0] < 2 * k or rise.max() <= EDGE:
            continue  # no strip, or no edge where it ends: a ramp (a blurred layer fading out at its edge, a gradient)
        b = far[0] + int(np.argmax(rise > rise.max() / 2))  # the step's middle (a slightly blurred edge ramps)
        if np.median(off[b:b + 6 * k]) <= EDGE / 2:
            continue  # the same fill again past a thin line (a grid line, an outline): one surface, not two
        if b <= 3 * k or band[:b - 2 * k, s].std(1).max() < 4:  # one flat band down to it
            depth[s] = b
    xs = (np.arange(parts) + 0.5) * seg
    mid = (parts - 1) / 2
    for run in _part_runs(depth > 0):
        if (run[-1] - run[0] + 1) * seg < n / 4 or np.abs(np.diff(lvl[run])).max(initial=0) > 4:
            continue  # too short, or two things side by side
        halves = [s for s in run if s < mid][::-1], [s for s in run if s > mid]  # each from the middle out to its corner
        if max([lvl[y] - lvl[x] for h in halves for i, x in enumerate(h) for y in h[i + 1:]], default=0) > EDGE_LIT:
            continue  # lighter toward a corner: lit by the scene, not shaded by the vignette
        line = _straight(xs[run], depth[run], max(3, 1.5 * k))
        if line is None or abs(line[0]) > 0.06:
            continue
        c1, c0 = line
        at = lambda s: c0 + c1 * xs[s]  # noqa: E731
        reached = [all(plain[s] and abs(lvl[s] - lvl[run].mean()) <= 4 and reach[s] >= at(s) + 6 * k for s in out)
                   for out in (range(run[0]), range(run[-1] + 1, parts))]  # (the parts out to the first corner, the last)
        if all(reached) or (reached[0] and at(0) >= 2 * k + 2 and at(run[-1] + 1) <= 2 * k + 1) \
                or (reached[1] and at(parts - 1) >= 2 * k + 2 and at(run[0] - 1) <= 2 * k + 1):
            return True
    return False


def _part_runs(ok):
    """[[part, ...]] the rows of parts that are ok, each running on past holes of up to two parts that aren't."""
    runs, cur, gap = [], [], 0
    for s, o in enumerate(ok):
        if o:
            cur.append(s)
            gap = 0
        elif cur:
            gap += 1
            if gap > 2:
                runs.append(cur)
                cur, gap = [], 0
    return runs + [cur] if cur else runs


def _straight(x, y, tol):
    """(slope, intercept) of the straight line the depths y lie on within tol, or None. Up to a quarter of them may lie
    deeper (something as dark as the strip touching its edge there), none shallower, and none of the two at either
    end: a band that deepens into a corner is a frame with rounded corners (the old TV's), not a camera's gap."""
    keep = np.ones(len(x), bool)
    while True:
        c1, c0 = np.polyfit(x[keep], y[keep], 1)
        r = y - (c0 + c1 * x)
        worst = int(np.argmax(np.where(keep, np.abs(r), -1)))
        if abs(r[worst]) <= tol:
            return c1, c0
        if r[worst] < 0 or not 2 <= worst < len(x) - 2 or (~keep).sum() + 1 > len(x) // 4:
            return None
        keep[worst] = False


def _runs(mask, times, step):
    """[(from, to)] of the stretches where mask is True."""
    out, start = [], None
    for k, on in enumerate(list(mask) + [False]):
        if on and start is None:
            start = k
        elif not on and start is not None:
            out.append((times[start], times[k - 1] + step))
            start = None
    return out


def _words(proj, comp):
    """[(from, to)] film seconds of every spoken word (the main video only: Shorts have their own timing)."""
    f = Path(proj) / 'src' / 'timeline.json'
    if comp != 'Main' or not f.exists():
        return []
    tl = json.loads(f.read_text(encoding='utf-8'))
    return sorted((w['a'] / tl['speed'], w['b'] / tl['speed']) for ln in tl['lines'] for w in ln['words'])


def _frame(video, W, H, which):
    """The first or last frame, in grey."""
    pick = ['-sseof', '-0.5', '-i', str(video)] if which == 'last' else ['-i', str(video), '-frames:v', '1']
    raw = subprocess.run([config.FFMPEG, '-v', 'error', *pick, '-vf', 'format=gray', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    n = len(raw) // (W * H)  # (the last of the frames in the final half second)
    return np.frombuffer(raw[(n - 1) * W * H:n * W * H], np.uint8).reshape(H, W).astype(np.float32)


def _seam_levels(video, ms=25):
    """The sound's level (dBFS) in the last and the first `ms` milliseconds, or None without sound."""
    raw = subprocess.run([config.FFMPEG, '-v', 'error', '-i', str(video), '-vn', '-ac', '1', '-ar', str(config.SR), '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    n = config.SR * ms // 1000
    if len(x) < 2 * n:
        return None
    db = lambda s: 20 * np.log10(np.sqrt(np.mean(s.astype(np.float64) ** 2)) + 1e-9)  # noqa: E731
    return db(x[-n:]), db(x[:n])


def _motion_said(proj, comp, data, masked, fresh):
    """What the motion checks (still stretches, a background sitting still) judged, for the checks file's top lines."""
    if not masked:
        return 'Motion checks: the whole frame, text and all (' + (
            'the text measurements are of another shape than the video).' if data else
            'no text measurements).' if fresh else 'no text measurements yet: vk.py qa --auto makes them).')
    if fresh:
        return 'Motion checks: the picture apart from its text.'
    f = Path(proj) / 'out' / 'qa' / f'{comp}_probe.json'
    newest = max((g.stat().st_mtime for g in (Path(proj) / 'src').rglob('*') if g.is_file()), default=0)
    return (f'Motion checks: the picture apart from its text, as measured {time.strftime("%Y-%m-%d %H:%M", time.localtime(f.stat().st_mtime))}'
            + (' - before the latest change in src/ (vk.py qa --auto measures it again).' if f.stat().st_mtime < newest else '.'))


def _latest_render(proj, comp):
    cands = [proj / 'out' / f'{comp}.mp4', proj / 'out' / f'{comp}_animatic.mp4']
    if comp == 'Main':
        cands.append(proj / (re.sub(r'[\\/:*?"<>|]', '', config.settings(proj).get('title', 'video')).strip() + '.mp4'))
    have = [c for c in cands if c.exists()]
    return max(have, key=lambda c: c.stat().st_mtime) if have else None


def _newest_source(proj):
    files = [f for f in (proj / 'src').rglob('*') if f.is_file()] + [proj / 'public' / 'mix.wav']
    return max((f.stat().st_mtime for f in files if f.exists()), default=0)


def _rel(p, proj):
    try:
        return str(Path(p).relative_to(proj)).replace('\\', '/')
    except ValueError:
        return str(p)


def _span(a, b):
    return f'{a:.1f}-{b:.1f} s'


def report(path, kind=None):
    """Check a finished video against the specs and print a ✓/✗ list. kind: 'long' | 'short' (from the shape if None)."""
    out = subprocess.run([config.FFPROBE, '-v', 'error', '-show_entries', 'format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate',
                          '-of', 'json', str(path)], capture_output=True, text=True, check=True).stdout
    info = json.loads(out)
    v = next(s for s in info['streams'] if s['codec_type'] == 'video')
    a = next((s for s in info['streams'] if s['codec_type'] == 'audio'), None)
    w, h = v['width'], v['height']
    kind = kind or ('short' if h > w else 'long')
    num, den = map(int, v['r_frame_rate'].split('/'))
    fps = num / den
    dur = float(info['format']['duration'])
    loud, tp = sound.measure(path) if a else (float('nan'), float('nan'))
    checks = [
        (f'{w}x{h}', (w, h) == config.SIZES[kind]),
        (f'{fps:g} fps', fps in (24, 25, 30, 50, 60)),
        (f"video {v['codec_name']}", v['codec_name'] == 'h264'),
        (f"audio {a['codec_name'] if a else 'none'}", a is not None and a['codec_name'] == 'aac'),
        (f'{loud:.1f} LUFS', abs(loud - config.LOUDNESS) <= 1.0),
        (f'true peak {tp:.1f} dBTP', tp <= config.TRUE_PEAK + 0.2),
        (f'{dur:.1f} s' + (' (Shorts: up to 3 min)' if kind == 'short' else ''), dur <= 180 if kind == 'short' else dur > 0),
        (f"{int(info['format']['size']) / 1e6:.0f} MB", True),
    ]
    print(Path(path).name)
    for text, ok in checks:
        print(f"  {'✓' if ok else '✗'} {text}")
    return all(ok for _, ok in checks)
