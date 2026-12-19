#!/usr/bin/env python3
"""Apply a cinematic JARVIS HUD FX preset to any Russian AI-assistant voice audio (MP3/WAV).

Zero third-party Python dependencies — uses only stdlib + ffmpeg/ffprobe.
Example:
  python3 scripts/jarvis_fx.py --in hermes_raw.mp3 --out hermes_jarvis.mp3
  python3 scripts/jarvis_fx.py --in hermes_raw.mp3 --out hermes_jarvis_2.mp3 --no-chime
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys


def apply_jarvis_fx(src: pathlib.Path, dst: pathlib.Path, *, chime: bool = True, clean: bool = False) -> float:
    dst.parent.mkdir(parents=True, exist_ok=True)
    lead_ms = 320 if (not clean and chime) else 0

    if not clean and chime:
        cmd = [
            "ffmpeg", "-v", "error", "-y",
            "-i", str(src),
            "-f", "lavfi", "-t", "0.28", "-i",
            "aevalsrc='(0.11*sin(2*PI*880*t)*exp(-14*t) + 0.09*sin(2*PI*1320*(t-0.07))*gte(t,0.07)*exp(-16*max(0,t-0.07)))':s=48000:c=stereo",
            "-filter_complex",
            "[0:a]aresample=48000,highpass=f=110,equalizer=f=2800:t=q:w=1.4:g=2.5,"
            "equalizer=f=7200:t=q:w=1.2:g=2.0,aecho=0.88:0.90:11|23:0.13|0.06,"
            f"adelay={lead_ms}|{lead_ms},loudnorm=I=-14:TP=-1.0:LRA=7[v];"
            "[1:a]highpass=f=400,lowpass=f=4500,volume=0.85[chime];"
            "[chime][v]amix=inputs=2:duration=longest:dropout_transition=0:normalize=0,alimiter=limit=0.92[out]",
            "-map", "[out]", "-ac", "2", "-ar", "48000", "-b:a", "256k", str(dst),
        ]
    elif not clean:
        cmd = [
            "ffmpeg", "-v", "error", "-y",
            "-i", str(src),
            "-af",
            "aresample=48000,highpass=f=110,equalizer=f=2800:t=q:w=1.4:g=2.5,"
            "equalizer=f=7200:t=q:w=1.2:g=2.0,aecho=0.88:0.90:11|23:0.13|0.06,"
            "loudnorm=I=-14:TP=-1.0:LRA=7,alimiter=limit=0.92",
            "-ac", "2", "-ar", "48000", "-b:a", "256k", str(dst),
        ]
    else:
        cmd = [
            "ffmpeg", "-v", "error", "-y",
            "-i", str(src),
            "-af", "aresample=48000,loudnorm=I=-14:TP=-1.0:LRA=7",
            "-ac", "2", "-ar", "48000", "-b:a", "256k", str(dst),
        ]

    subprocess.run(cmd, check=True)
    dur = float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(dst)],
            text=True,
        ).strip()
    )
    return round(dur, 3)


def main() -> int:
    ap = argparse.ArgumentParser(description="Apply cinematic JARVIS HUD FX to an AI-assistant voice clip.")
    ap.add_argument("--in", dest="inp", required=True, help="Input MP3/WAV file")
    ap.add_argument("--out", required=True, help="Output MP3 file (48 kHz stereo, -14 LUFS)")
    ap.add_argument("--no-chime", action="store_true", help="Keep HUD EQ/micro-resonance without opening two-tone chime")
    ap.add_argument("--clean", action="store_true", help="Disable HUD FX (only normalize to -14 LUFS 48 kHz)")
    args = ap.parse_args()

    src = pathlib.Path(args.inp).resolve()
    if not src.exists():
        print(f"Input not found: {src}", file=sys.stderr)
        return 1
    dst = pathlib.Path(args.out).resolve()
    dur = apply_jarvis_fx(src, dst, chime=not args.no_chime, clean=args.clean)
    print(json.dumps({"ok": True, "out": str(dst), "duration_s": dur, "chime": (not args.clean and not args.no_chime), "fx": not args.clean}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
