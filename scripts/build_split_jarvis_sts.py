#!/usr/bin/env python3
"""End-to-end 0ms lip-sync pipeline for realistic 9:16 50/50 split-screen dialogues
with an AI assistant ("Jarvis") on an open MacBook.

Zero external Python dependencies (uses stdlib + ffmpeg/ffprobe + ElevenLabs REST API).

Subcommands:
  analyze     Extract audio from native no-audio top clip and get word timestamps + diarization via ElevenLabs Scribe v2.
  sts-dialog  Convert speaker & Jarvis slices 1:1 via ElevenLabs eleven_voice_changer_v2 (0ms lip-sync lock!) + Jarvis HUD FX.
  stack       Combine top.mp4 (human) + bottom.mp4 (room camera MacBook) + master.wav into 1080x1920 30fps 9:16 split + QA frames.
"""
from __future__ import annotations

import argparse
import json
import os
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path


def load_elevenlabs_key() -> str:
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if key:
        return key
    for env_path in (
        Path(".env"),
        Path(__file__).resolve().parent.parent / ".env",
        Path.home() / ".claude/secrets/elevenlabs.env",
    ):
        if env_path.exists():
            for line in env_path.read_text(encoding="utf-8").splitlines():
                s = line.strip()
                if s.startswith("ELEVENLABS_API_KEY="):
                    val = s.split("=", 1)[1].strip().strip("'\"")
                    if val:
                        return val
    raise RuntimeError("ELEVENLABS_API_KEY not found in environment or .env")


def probe_duration(path: Path) -> float:
    return float(
        subprocess.check_output(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=nw=1:nk=1",
                str(path),
            ],
            text=True,
        ).strip()
    )


def multipart_request(url: str, api_key: str, fields: list[tuple[str, str]], file_field: str, file_path: Path, mime: str, accept: str) -> bytes:
    boundary = f"----MUSE2{uuid.uuid4().hex}"
    parts: list[bytes] = []
    for k, v in fields:
        parts.append(
            f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode("utf-8")
        )
    parts.append(
        f'--{boundary}\r\nContent-Disposition: form-data; name="{file_field}"; filename="{file_path.name}"\r\n'
        f"Content-Type: {mime}\r\n\r\n".encode("utf-8")
        + file_path.read_bytes()
        + b"\r\n"
    )
    parts.append(f"--{boundary}--\r\n".encode("utf-8"))
    body = b"".join(parts)

    for att in range(5):
        try:
            req = urllib.request.Request(
                url,
                data=body,
                headers={
                    "xi-api-key": api_key,
                    "Content-Type": f"multipart/form-data; boundary={boundary}",
                    "Accept": accept,
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=180) as resp:
                return resp.read()
        except (ssl.SSLError, urllib.error.URLError) as exc:
            if att == 4:
                raise
            print(f"[RETRY #{att + 1}] {exc}", file=sys.stderr, flush=True)
            time.sleep(2 * (att + 1))
    raise RuntimeError("Request failed")


def cmd_analyze(args: argparse.Namespace) -> None:
    inp = Path(args.input)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    wav = out_dir / f"{inp.stem}_48k.wav"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(inp), "-vn", "-ar", "48000", "-ac", "1", str(wav)],
        check=True,
    )
    key = load_elevenlabs_key()
    raw = multipart_request(
        "https://api.elevenlabs.io/v1/speech-to-text",
        key,
        [
            ("model_id", "scribe_v2"),
            ("language_code", args.lang),
            ("diarize", "true"),
            ("timestamps_granularity", "word"),
        ],
        "file",
        wav,
        "audio/wav",
        "application/json",
    )
    data = json.loads(raw.decode("utf-8"))
    (out_dir / "scribe_words.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"DURATION: {probe_duration(wav):.3f}s")
    print(f"WAV: {wav}")
    print(f"TEXT: {data.get('text', '')}\n")
    print("WORDS:")
    for w in data.get("words", []):
        if w.get("type") == "word":
            print(f"  {w['start']:6.2f}s - {w['end']:6.2f}s | {w.get('speaker_id', '?'):10s} | {w['text']}")


def cmd_sts_dialog(args: argparse.Namespace) -> None:
    src_wav = Path(args.wav)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    key = load_elevenlabs_key()

    # Format: "0.00:2.95:user,2.95:8.12:jarvis,8.12:10.12:user,10.12:15.00:jarvis"
    slices = []
    for item in args.slices.split(","):
        t0_s, t1_s, role = item.strip().split(":")
        slices.append((float(t0_s), float(t1_s), role.strip().lower()))

    processed: list[Path] = []
    first_jarvis_seen = False

    for idx, (t0, t1, role) in enumerate(slices, start=1):
        target_d = round(t1 - t0, 4)
        raw_slice = out_dir / f"seg{idx}_{role}_in.wav"
        sts_slice = out_dir / f"seg{idx}_{role}_sts.wav"
        fit_slice = out_dir / f"seg{idx}_{role}_fit.wav"

        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-y",
                "-ss", f"{t0:.3f}", "-t", f"{target_d:.3f}",
                "-i", str(src_wav), "-ar", "48000", "-ac", "1", str(raw_slice),
            ],
            check=True,
        )

        voice_id = args.user_voice_id if role == "user" else args.jarvis_voice_id
        vs = json.dumps({"stability": 0.45, "similarity_boost": 0.85, "style": 0.0, "use_speaker_boost": True})
        sts_bytes = multipart_request(
            f"https://api.elevenlabs.io/v1/speech-to-speech/{voice_id}?output_format=wav_48000",
            key,
            [
                ("model_id", "eleven_voice_changer_v2"),
                ("voice_settings", vs),
                ("remove_background_noise", "true"),
            ],
            "audio",
            raw_slice,
            "audio/wav",
            "audio/wav",
        )
        sts_slice.write_bytes(sts_bytes)
        d_sts = probe_duration(sts_slice)
        print(f"[seg{idx}_{role}] target={target_d:.3f}s | sts={d_sts:.3f}s | delta={(d_sts - target_d) * 1000:+.1f}ms", flush=True)

        if role == "jarvis":
            add_chime = (not first_jarvis_seen) and (not args.no_chime)
            first_jarvis_seen = True
            if add_chime:
                subprocess.run(
                    [
                        "ffmpeg", "-v", "error", "-y",
                        "-i", str(sts_slice),
                        "-f", "lavfi", "-t", "0.28", "-i",
                        "aevalsrc='(0.11*sin(2*PI*880*t)*exp(-14*t) + 0.09*sin(2*PI*1320*(t-0.07))*gte(t,0.07)*exp(-16*max(0,t-0.07)))':s=48000:c=stereo",
                        "-filter_complex",
                        f"[0:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=110,"
                        f"equalizer=f=2800:t=q:w=1.4:g=2.5,equalizer=f=7200:t=q:w=1.2:g=2.0,"
                        f"aecho=0.88:0.90:11|23:0.13|0.06,loudnorm=I=-14.5:TP=-1.2:LRA=7,"
                        f"apad,atrim=0:{target_d:.4f},asetpts=PTS-STARTPTS[v];"
                        f"[1:a]highpass=f=400,lowpass=f=4500,volume=0.82,adelay=50|50,apad,atrim=0:{target_d:.4f},asetpts=PTS-STARTPTS[ch];"
                        f"[v][ch]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
                        f"afade=t=in:st=0:d=0.015,afade=t=out:st={max(0.02, target_d - 0.015):.4f}:d=0.015,alimiter=limit=0.92[out]",
                        "-map", "[out]", "-ar", "48000", "-ac", "2", str(fit_slice),
                    ],
                    check=True,
                )
            else:
                subprocess.run(
                    [
                        "ffmpeg", "-v", "error", "-y",
                        "-i", str(sts_slice),
                        "-af",
                        f"aresample=48000,aformat=channel_layouts=stereo,highpass=f=110,"
                        f"equalizer=f=2800:t=q:w=1.4:g=2.5,equalizer=f=7200:t=q:w=1.2:g=2.0,"
                        f"aecho=0.88:0.90:11|23:0.13|0.06,loudnorm=I=-14.5:TP=-1.2:LRA=7,"
                        f"apad,atrim=0:{target_d:.4f},afade=t=in:st=0:d=0.015,afade=t=out:st={max(0.02, target_d - 0.015):.4f}:d=0.015,alimiter=limit=0.92",
                        "-ar", "48000", "-ac", "2", str(fit_slice),
                    ],
                    check=True,
                )
        else:
            subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-y",
                    "-i", str(sts_slice),
                    "-af",
                    f"aresample=48000,aformat=channel_layouts=stereo,highpass=f=75,"
                    f"loudnorm=I=-14.0:TP=-1.0:LRA=7,"
                    f"apad,atrim=0:{target_d:.4f},afade=t=in:st=0:d=0.015,afade=t=out:st={max(0.02, target_d - 0.015):.4f}:d=0.015,alimiter=limit=0.92",
                    "-ar", "48000", "-ac", "2", str(fit_slice),
                ],
                check=True,
            )
        processed.append(fit_slice)

    out_wav = out_dir / "master_sts_jarvis.wav"
    out_mp3 = out_dir / "master_sts_jarvis.mp3"
    inputs: list[str] = []
    for p in processed:
        inputs += ["-i", str(p)]
    fc = "".join(f"[{i}:a]asetpts=PTS-STARTPTS[a{i}];" for i in range(len(processed)))
    fc += "".join(f"[a{i}]" for i in range(len(processed))) + f"concat=n={len(processed)}:v=0:a=1,alimiter=limit=0.92[out]"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "2", str(out_wav)],
        check=True,
    )
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(out_wav), "-c:a", "libmp3lame", "-b:a", "192k", str(out_mp3)],
        check=True,
    )
    print(f"[MASTER WAV] {out_wav} ({probe_duration(out_wav):.3f}s)")
    print(f"[MASTER MP3] {out_mp3}")


def cmd_stack(args: argparse.Namespace) -> None:
    top = Path(args.top)
    bottom = Path(args.bottom)
    audio = Path(args.audio)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    dur = float(args.duration)

    fc = (
        "[0:v]scale=1080:960:force_original_aspect_ratio=increase,crop=1080:960,fps=30,setsar=1,"
        "tpad=stop_mode=clone:stop_duration=0.5[top];"
        "[1:v]scale=1080:960:force_original_aspect_ratio=increase,crop=1080:960,fps=30,setsar=1,"
        "tpad=stop_mode=clone:stop_duration=0.5[bot];"
        "[top][bot]vstack=inputs=2,"
        "drawbox=x=0:y=958:w=1080:h=4:color=0x0B0F17@1.0:t=fill[vout];"
        f"[2:a]apad,atrim=0:{dur:.2f},asetpts=PTS-STARTPTS[aout]"
    )
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y",
            "-i", str(top), "-i", str(bottom), "-i", str(audio),
            "-filter_complex", fc,
            "-map", "[vout]", "-map", "[aout]",
            "-t", f"{dur:.2f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30",
            "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
            "-movflags", "+faststart",
            str(out),
        ],
        check=True,
    )
    qa_sheet = out.with_name(f"{out.stem}_qa_sheet.jpg")
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y", "-i", str(out),
            "-vf", f"fps=4/{dur:.2f},scale=360:-1,tile=4x1",
            "-frames:v", "1", "-q:v", "2", str(qa_sheet),
        ],
        check=True,
    )
    print(f"[SPLIT READY] {out} ({out.stat().st_size // 1024} KB)")
    print(f"[QA SHEET] {qa_sheet}")


def main() -> None:
    p = argparse.ArgumentParser(description="0ms lip-sync + room MacBook 50/50 split pipeline")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_an = sub.add_parser("analyze", help="Extract WAV and get word timestamps via Scribe v2")
    p_an.add_argument("--input", required=True)
    p_an.add_argument("--out-dir", required=True)
    p_an.add_argument("--lang", default="ru")

    p_sts = sub.add_parser("sts-dialog", help="1:1 eleven_voice_changer_v2 on user + Jarvis slices")
    p_sts.add_argument("--wav", required=True)
    p_sts.add_argument("--slices", required=True, help='e.g. "0:2.95:user,2.95:8.12:jarvis,8.12:10.12:user,10.12:15:jarvis"')
    p_sts.add_argument("--user-voice-id", required=True)
    p_sts.add_argument("--jarvis-voice-id", required=True)
    p_sts.add_argument("--out-dir", required=True)
    p_sts.add_argument("--no-chime", action="store_true")

    p_st = sub.add_parser("stack", help="Assemble 1080x1920 30fps 50/50 split-screen MP4")
    p_st.add_argument("--top", required=True)
    p_st.add_argument("--bottom", required=True)
    p_st.add_argument("--audio", required=True)
    p_st.add_argument("--out", required=True)
    p_st.add_argument("--duration", default="15.0")

    args = p.parse_args()
    if args.cmd == "analyze":
        cmd_analyze(args)
    elif args.cmd == "sts-dialog":
        cmd_sts_dialog(args)
    elif args.cmd == "stack":
        cmd_stack(args)


if __name__ == "__main__":
    main()
