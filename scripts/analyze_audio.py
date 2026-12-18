#!/usr/bin/env python3
"""Analyze voice audio pauses and snap transition cues to exact 24fps frame boundaries for Meta Muse Video 2.
Zero external Python dependencies (uses stdlib + ffmpeg/ffprobe).
"""
import argparse
import json
import math
import pathlib
import re
import subprocess
import sys

FPS = 24


def snap_24fps(sec: float) -> float:
    return round(round(sec * FPS) / FPS, 3)


def get_duration(path: pathlib.Path) -> float:
    p = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        capture_output=True, text=True, check=True,
    )
    return float(p.stdout.strip())


def prepare_audio(src: pathlib.Path, dst: pathlib.Path, pad_start: float, pad_end: float) -> float:
    dst.parent.mkdir(parents=True, exist_ok=True)
    delay_ms = int(round(pad_start * 1000))
    af = f"adelay={delay_ms}|{delay_ms},apad=pad_dur={pad_end:.3f}"
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y", "-i", str(src),
            "-vn", "-ac", "1", "-ar", "48000", "-af", af, "-b:a", "320k", str(dst),
        ],
        check=True,
    )
    return get_duration(dst)


def detect_silences(path: pathlib.Path, noise_db: str, min_dur: float) -> list[dict]:
    p = subprocess.run(
        [
            "ffmpeg", "-i", str(path),
            "-af", f"silencedetect=noise={noise_db}:d={min_dur}",
            "-f", "null", "-",
        ],
        capture_output=True, text=True,
    )
    stderr = p.stderr
    silences = []
    cur_start = None
    for line in stderr.splitlines():
        m_start = re.search(r"silence_start:\s*([0-9.]+)", line)
        if m_start:
            cur_start = float(m_start.group(1))
        m_end = re.search(r"silence_end:\s*([0-9.]+)\s*\|\s*silence_duration:\s*([0-9.]+)", line)
        if m_end and cur_start is not None:
            end_s = float(m_end.group(1))
            dur_s = float(m_end.group(2))
            s24 = snap_24fps(cur_start)
            e24 = snap_24fps(end_s)
            frames = max(1, int(round((e24 - s24) * FPS)))
            silences.append({
                "start_s": round(cur_start, 3),
                "end_s": round(end_s, 3),
                "duration_s": round(dur_s, 3),
                "start_24fps": s24,
                "end_24fps": e24,
                "frames_24fps": frames,
                "good_for_12frame_trick": frames >= 10,
                "good_for_hard_cut": frames >= 4,
            })
            cur_start = None
    return silences


def build_speech_segments(duration: float, silences: list[dict]) -> list[dict]:
    segs = []
    pos = 0.0
    for s in silences:
        if s["start_s"] - pos > 0.08:
            segs.append({
                "start_s": round(pos, 3),
                "end_s": s["start_s"],
                "start_24fps": snap_24fps(pos),
                "end_24fps": s["start_24fps"],
                "duration_s": round(s["start_s"] - pos, 3),
            })
        pos = s["end_s"]
    if duration - pos > 0.08:
        segs.append({
            "start_s": round(pos, 3),
            "end_s": round(duration, 3),
            "start_24fps": snap_24fps(pos),
            "end_24fps": snap_24fps(duration),
            "duration_s": round(duration - pos, 3),
        })
    return segs


def main():
    ap = argparse.ArgumentParser(description="Analyze audio pauses and 24fps cut points for Muse Video 2.")
    ap.add_argument("--input", required=True, help="Input audio or video file")
    ap.add_argument("--prepare-out", help="Optional output path for clean padded 320k MP3")
    ap.add_argument("--pad-start", type=float, default=0.15, help="Leading silence padding in seconds (default: 0.15)")
    ap.add_argument("--pad-end", type=float, default=0.60, help="Trailing silence padding in seconds (default: 0.60)")
    ap.add_argument("--noise", default="-35dB", help="silencedetect noise threshold (default: -35dB)")
    ap.add_argument("--min-pause", type=float, default=0.12, help="Minimum pause duration in seconds (default: 0.12)")
    ap.add_argument("--json", dest="json_out", help="Optional path to save JSON timing report")
    args = ap.parse_args()

    src = pathlib.Path(args.input).expanduser().resolve()
    if not src.exists():
        print(f"ERROR: input file not found: {src}", file=sys.stderr)
        sys.exit(1)

    target = src
    if args.prepare_out:
        target = pathlib.Path(args.prepare_out).expanduser().resolve()
        dur = prepare_audio(src, target, args.pad_start, args.pad_end)
    else:
        dur = get_duration(target)

    silences = detect_silences(target, args.noise, args.min_pause)
    speech = build_speech_segments(dur, silences)
    recommended_seconds = min(20, max(4, int(math.ceil(dur))))

    report = {
        "audio_file": str(target),
        "duration_s": round(dur, 3),
        "recommended_muse_seconds": recommended_seconds,
        "within_20s_fixed_limit": dur <= 20.0,
        "silences": silences,
        "speech_segments": speech,
    }

    if args.json_out:
        out_p = pathlib.Path(args.json_out).expanduser().resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(report, ensure_ascii=False, indent=2))

    print(f"Audio: {target.name} | Duration: {dur:.3f}s | Recommended Muse seconds: {recommended_seconds}s")
    if dur > 20.0:
        print("WARNING: audio exceeds 20.0s fixed-price Muse-2 limit! Trim or split into <=20s clips.", file=sys.stderr)

    print("\n=== PAUSES (snapped to 24fps — use these for cuts, Freeze Frame, Film Burn, Glitch, Hand Wipe) ===")
    for i, s in enumerate(silences, 1):
        tag = "12f-TRICK OK" if s["good_for_12frame_trick"] else ("HARD-CUT OK" if s["good_for_hard_cut"] else "tiny")
        print(f"  Pause #{i}: {s['start_24fps']:6.3f}s – {s['end_24fps']:6.3f}s ({s['duration_s']:.2f}s / {s['frames_24fps']:2d} frames) [{tag}]")

    print("\n=== SPEECH SEGMENTS ===")
    for i, seg in enumerate(speech, 1):
        print(f"  Phrase #{i}: {seg['start_24fps']:6.3f}s – {seg['end_24fps']:6.3f}s ({seg['duration_s']:.2f}s)")


if __name__ == "__main__":
    main()
