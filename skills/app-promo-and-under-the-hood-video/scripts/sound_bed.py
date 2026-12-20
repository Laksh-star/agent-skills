#!/usr/bin/env python3
"""Synthesize a sound bed for an app film: a drone plus UI sound effects at cue times.

cues.json is a list of [seconds, kind] or [seconds, kind, gain]. Kinds:
  click   short UI tick            type   one keystroke (use many for typing)
  chime   soft bell on the key     whoosh filtered-noise sweep (scene change)
  low     soft low swell (reveal)  end    long bell chord (final card)

Usage:
  python3 sound_bed.py --events cues.json --dur 103 --out bed.wav
  python3 sound_bed.py --demo --out demo.wav          # 12 s sample, no cues file
Options: --key 146.83 (drone root in Hz; D3), --drone 0.22 (drone level), --sr 48000.

Then mux and measure:
  ffmpeg -i video.mp4 -i bed.wav -map 0:v -map 1:a -c:v copy \
      -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k -shortest out.mp4   # -16 if narrated
  ffmpeg -i out.mp4 -af ebur128=peak=true -f null -                            # report this
Needs numpy only.
"""
import argparse
import json
import wave

import numpy as np


def drone(dur, sr, root, level):
    t = np.arange(int(dur * sr)) / sr
    out = np.zeros((len(t), 2))
    # tanpura-like: root, fifth, octave, with slow beating and a breathing swell
    for ratio, amp, pan in ((1.0, 1.0, -0.3), (1.5, 0.55, 0.3), (2.0, 0.5, -0.1), (0.5, 0.6, 0.0)):
        f = root * ratio
        tone = sum(np.sin(2 * np.pi * f * k * t + k) / k ** 1.6 for k in range(1, 7))
        tone *= 1 + 0.004 * np.sin(2 * np.pi * 0.11 * t)
        beat = np.sin(2 * np.pi * (f + 0.35) * t)
        sig = amp * (tone + 0.25 * beat)
        out[:, 0] += sig * (1 - pan) / 2
        out[:, 1] += sig * (1 + pan) / 2
    swell = 0.8 + 0.2 * np.sin(2 * np.pi * t / 9.0)
    fade = np.minimum(1, np.minimum(t / 2.5, (dur - t) / 3.0)).clip(0, 1)
    out *= (swell * fade)[:, None]
    return out / np.abs(out).max() * level


def env(n, sr, attack, decay):
    t = np.arange(n) / sr
    return np.minimum(1, t / max(attack, 1e-4)) * np.exp(-t / decay)


def sfx(kind, sr, root, rng):
    if kind in ("click", "type"):
        n = int(0.05 * sr)
        x = rng.standard_normal(n) * env(n, sr, 0.0005, 0.006 if kind == "click" else 0.004)
        x += 0.5 * np.sin(2 * np.pi * (2400 if kind == "click" else 3100) * np.arange(n) / sr) * env(n, sr, 0.0005, 0.01)
        return x * (0.6 if kind == "click" else 0.35)
    if kind in ("chime", "end"):
        d = 1.6 if kind == "chime" else 4.0
        n, t = int(d * sr), np.arange(int(d * sr)) / sr
        notes = (4,) if kind == "chime" else (3, 4, 6)
        x = sum(np.sin(2 * np.pi * root * m * t) + 0.3 * np.sin(2 * np.pi * root * m * 2.76 * t) for m in notes)
        return x * env(n, sr, 0.003, d / 4) / len(notes) * 0.5
    if kind == "whoosh":
        n = int(0.9 * sr)
        x = rng.standard_normal(n)
        k = np.linspace(0.02, 0.35, n)  # sweep a one-pole low-pass upwards
        y, acc = np.zeros(n), 0.0
        for i in range(n):
            acc += k[i] * (x[i] - acc)
            y[i] = acc
        return y * np.sin(np.pi * np.arange(n) / n) ** 2 * 0.5
    if kind == "low":
        n, t = int(1.4 * sr), np.arange(int(1.4 * sr)) / sr
        return np.sin(2 * np.pi * root / 2 * t) * np.sin(np.pi * t / 1.4) ** 2 * 0.5
    raise ValueError(f"unknown cue kind: {kind}")


def build(cues, dur, sr, root, level, seed=7):
    rng = np.random.default_rng(seed)
    out = drone(dur, sr, root, level)
    for cue in cues:
        at, kind = float(cue[0]), cue[1]
        gain = float(cue[2]) if len(cue) > 2 else 1.0
        x = sfx(kind, sr, root, rng) * gain
        i = int(at * sr)
        j = min(len(out), i + len(x))
        if i >= len(out):
            continue
        pan = rng.uniform(-0.25, 0.25)
        out[i:j, 0] += x[: j - i] * (1 - pan) / 2 * 2
        out[i:j, 1] += x[: j - i] * (1 + pan) / 2 * 2
    return out / max(np.abs(out).max(), 1e-9) * 0.89


def write_wav(path, x, sr):
    data = (x * 32767).astype(np.int16)
    with wave.open(path, "wb") as fh:
        fh.setnchannels(2)
        fh.setsampwidth(2)
        fh.setframerate(sr)
        fh.writeframes(data.tobytes())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--events", help="cues JSON file")
    ap.add_argument("--dur", type=float, help="length in seconds (match the video)")
    ap.add_argument("--out", default="bed.wav")
    ap.add_argument("--key", type=float, default=146.83, help="drone root in Hz")
    ap.add_argument("--drone", type=float, default=0.22, help="drone level before SFX")
    ap.add_argument("--sr", type=int, default=48000)
    ap.add_argument("--demo", action="store_true", help="write a 12 s sample with built-in cues")
    a = ap.parse_args()
    if a.demo:
        cues = [[1.0, "click"], [2.0, "whoosh"]] + [[3 + i * 0.09, "type"] for i in range(12)]
        cues += [[5.0, "click"], [5.6, "chime"], [7.5, "low"], [9.0, "end"]]
        dur = 12.0
    else:
        if not (a.events and a.dur):
            ap.error("--events and --dur are required (or use --demo)")
        cues, dur = json.load(open(a.events, encoding="utf-8")), a.dur
    x = build(cues, dur, a.sr, a.key, a.drone)
    write_wav(a.out, x, a.sr)
    rms = 20 * np.log10(np.sqrt((x ** 2).mean()))
    print(f"wrote {a.out}  {dur:.2f}s  rms {rms:.1f} dBFS  ({len(cues)} cues)")


if __name__ == "__main__":
    main()
