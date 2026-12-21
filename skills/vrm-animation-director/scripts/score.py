"""依分鏡秒數合成原創短曲與動作音效，輸出 48 kHz 雙聲道 WAV。"""

import argparse
import math
import random
import sys
import wave
from array import array
from functools import lru_cache
from math import cos, exp, sin, tanh, tau
from pathlib import Path

RATE = 48000
EFFECTS = ("jump", "land", "hit", "finish")
# 底頻、降調幅度、噪音量。落地保留低頻，接招加重短促的撞擊聲。
DRUMS = {"kick": (53, 2, .06), "land": (70, 3, .6), "hit": (97, 5, 1.25)}

# 每小節一個低音與八個八分音符。0 留白，音高採 MIDI 音號。
PARKOUR = (
    (36, (76, 0, 79, 81, 0, 79, 76, 0)),
    (33, (72, 76, 0, 79, 0, 81, 0, 84)),
    (41, (81, 0, 77, 76, 0, 72, 77, 0)),
    (43, (74, 0, 79, 0, 83, 81, 79, 74)),
)
ACTION = (
    (38, (62, 0, 0, 69, 65, 0, 62, 0)),
    (36, (60, 0, 67, 0, 0, 72, 67, 65)),
    (34, (65, 0, 69, 0, 70, 0, 0, 77)),
    (33, (76, 74, 0, 69, 0, 64, 73, 0)),
)


@lru_cache(maxsize=96)
def voice(kind, note=0):
    """固定噪音種子，分軌重跑仍保留相同的鼓點與音色。"""
    length = {"kick": .3, "hat": .1, "hit": .32, "land": .4, "jump": .27}
    count = round(RATE * length.get(kind, .64))
    hz = 440 * 2 ** ((note - 69) / 12)
    mode = 2.01 if kind == "pluck" else 3.96
    rng = random.Random(kind)
    samples = array("f")
    low = 0
    for i in range(count):
        t = i / RATE
        if note:
            phase = tau * hz * t
            partial = .38 * sin(mode * phase) + .16 * sin(3 * phase)
            value = (sin(phase) + partial * exp(-16 * t)) * exp(-6 * t)
        elif kind == "jump":
            value = sin(tau * (310 * t + 1480 * t * t)) * exp(-7 * t)
        elif kind == "hat":
            noise = rng.uniform(-1, 1)
            low += .55 * (noise - low)
            value = (noise - low) * exp(-42 * t)
        else:
            base, drop, grit = DRUMS[kind]
            low += .3 * (rng.uniform(-1, 1) - low)
            phase = tau * (base * t + drop * (1 - exp(-55 * t)))
            value = sin(phase) * exp(-14 * t) + grit * low * exp(-32 * t)
        samples.append(value * min(1, i / 64, (count - i - 1) / 720))
    return samples


def arrange(args, cues):
    """每個事件依序記錄起始取樣、音色、增益及左右位置。"""
    action = args.style == "action"
    if args.track != "sfx":
        bars = ACTION if action else PARKOUR
        step = 30 / args.bpm
        for i in range(math.ceil(args.duration / step)):
            bar, slot = divmod(i, 8)
            bass, phrase = bars[bar % len(bars)]
            start = round(i * step * RATE)
            if slot in (0, 4):
                yield start, voice("pluck", bass), .19, 0
            if slot in ((0, 3, 6) if action else (0, 4)):
                yield start, voice("kick"), .26, 0
            if slot % 2:
                yield start, voice("hat"), .12, .35
            if phrase[slot]:
                note = phrase[slot]
                yield start, voice("pluck" if action else "bell", note), .19, -.2
                if bar % 8 >= 4:
                    yield start + round(step * RATE), voice("bell", note + 12), .06, .45
    if args.track != "music":
        for start, kind in cues:
            if kind == "finish":
                chord = (74, 77, 81, 86) if action else (72, 76, 79, 84)
                for j, note in enumerate(chord):
                    yield start + round(j * .07 * RATE), voice("bell", note), .34, j * .24 - .36
            else:
                yield start, voice(kind), .38 if kind == "jump" else .65, 0


def render(wav, events, frames):
    wav.setparams((2, 2, RATE, frames, "NONE", "not compressed"))
    # 分秒寫入，跨界的延音留到下一段，避免整段配樂常駐記憶體。
    pending = iter(sorted(events, key=lambda e: e[0]))
    event = next(pending, None)
    active = []
    for first in range(0, frames, RATE):
        end = min(first + RATE, frames)
        while event and event[0] < end:
            active.append(event)
            event = next(pending, None)
        stereo = [0.] * (2 * (end - first))
        for start, sound, gain, pan in active:
            angle = (pan + 1) * tau / 8
            left, right = gain * cos(angle), gain * sin(angle)
            for i in range(max(first, start), min(end, start + len(sound))):
                j = (i - first) * 2
                value = sound[i - start]
                stereo[j] += value * left
                stereo[j + 1] += value * right
        active = [e for e in active if e[0] + len(e[1]) > end]
        for i in range(max(first, frames - 1920), end):
            j = (i - first) * 2
            fade = (frames - 1 - i) / 1920
            stereo[j] *= fade
            stereo[j + 1] *= fade
        pcm = array("h", (round(30000 * tanh(x)) for x in stereo))
        if sys.byteorder != "little":
            pcm.byteswap()
        wav.writeframesraw(pcm.tobytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--duration", type=float, required=True, help="成片秒數")
    parser.add_argument("--cue", action="append", default=[], metavar="TIME:NAME",
                        help="可重複指定秒數及音效，例如 1.5:hit。支援 " + ", ".join(EFFECTS))
    parser.add_argument("--style", choices=("parkour", "action"), default="parkour")
    parser.add_argument("--track", choices=("mix", "music", "sfx"), default="mix")
    parser.add_argument("--bpm", type=float, default=120, help="每分鐘拍數，預設 120")
    parser.add_argument("--output", required=True, type=Path, help="新的 .wav 檔案")
    args = parser.parse_args()
    if not 1 <= args.duration * RATE <= (2**32 - 37) // 4:
        parser.error("片長須為正數且符合 WAV 容量限制")
    if not 30 <= args.bpm <= 300:
        parser.error("請使用 30 到 300 BPM")
    if args.output.suffix.lower() != ".wav":
        parser.error("輸出副檔名須為 .wav")
    if args.track == "sfx" and not args.cue:
        parser.error("音效分軌需要至少一個 --cue")
    frames = round(args.duration * RATE)
    cues = []
    for cue in args.cue:
        stamp, _, kind = cue.partition(":")
        try:
            seconds = float(stamp)
        except ValueError:
            parser.error(f"無效時間 {cue}，例如 1.5:hit")
        if kind not in EFFECTS:
            parser.error(f"無效音效 {cue}，請選擇 " + ", ".join(EFFECTS))
        if not 0 <= seconds < args.duration or round(seconds * RATE) >= frames:
            parser.error(f"音效時間超出成片範圍 {cue}")
        cues.append((round(seconds * RATE), kind))
    try:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("xb") as dest, wave.open(dest, "wb") as wav:
            render(wav, arrange(args, cues), frames)
    except OSError as error:
        parser.error(str(error))
    print(f"{args.output}  {frames} frames  {RATE} Hz  stereo  PCM16")


if __name__ == "__main__":
    main()
