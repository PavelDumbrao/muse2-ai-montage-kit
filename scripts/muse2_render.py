#!/usr/bin/env python3
"""Universal Meta Muse Video 2 renderer for SCAPI (¥0.10/s, 4-30s + GitHub Raw upload), IOOAI (¥2.50), and Boyesir (¥4.50).
Features:
- Zero external Python dependencies (stdlib + ffmpeg/ffprobe + gh CLI for SCAPI auto-upload)
- Strict --dry-run prompt & audio validator (catches missing @Image1/@Audio1/verbatim line or out-of-range duration before spending)
- SCAPI uses pure Python OpenSSL 3.x (with optional SCAPI_PROXY) + automatic GitHub Raw (raw.githubusercontent.com) upload & cleanup
- Supports SCAPI exclusives: 4-30s duration, first_frame/last_frame transitions, 1:1 @Audio1 passthrough (corr=1.000, 0ms)
- Ledger (.ledger.json) anti-double-charge protection (resumes existing task_id)
- Optional ElevenLabs Voice Changer v2 (48 kHz lossless WAV) audio polish with RMS correlation & lag check
- Automatic 2fps full contact sheet + 8fps transition burst strip for visual QA
"""
import argparse
import base64
import json
import math
import os
import pathlib
import ssl
import struct
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import wave

VERBATIM_LINE = "Keep the original voice and speech audio from @Audio1 verbatim without alteration."


def load_env(explicit_env: str | None = None) -> dict[str, str]:
    env = dict(os.environ)
    candidates = []
    if explicit_env:
        candidates.append(pathlib.Path(explicit_env).expanduser())
    script_skill_dir = pathlib.Path(__file__).resolve().parent.parent
    candidates += [
        pathlib.Path.cwd() / ".env",
        script_skill_dir / ".env",
    ]
    for p in candidates:
        if p.exists() and p.is_file():
            for ln in p.read_text(encoding="utf-8", errors="ignore").splitlines():
                ln = ln.strip()
                if not ln or ln.startswith("#") or "=" not in ln:
                    continue
                k, v = ln.split("=", 1)
                k = k.replace("export ", "").strip()
                v = v.strip().strip('"').strip("'")
                if k and not env.get(k):
                    env[k] = v
    return env


def get_duration(path: pathlib.Path) -> float:
    p = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        capture_output=True, text=True, check=True,
    )
    return float(p.stdout.strip())


def curl_json(method: str, url: str, token: str, body: dict | None = None, timeout: int = 120, retries: int = 3):
    for attempt in range(retries):
        cmd = [
            "curl", "-sS", "-L", "--http1.1", "--max-time", str(timeout),
            "-w", "\n__HTTP__%{http_code}", "-X", method,
            "-H", f"Authorization: Bearer {token}",
            "-H", "Content-Type: application/json",
        ]
        if body is not None:
            cmd += ["-d", json.dumps(body, ensure_ascii=False)]
        cmd.append(url)
        p = subprocess.run(cmd, capture_output=True, text=True)
        # Retry ONLY on TLS handshake errors before server accepted request
        if p.returncode == 35 and attempt + 1 < retries:
            time.sleep(2)
            continue
        if p.returncode != 0:
            return 0, {"_curl_err": p.stderr.strip()[:240], "rc": p.returncode}
        raw, code_s = p.stdout.rsplit("__HTTP__", 1)
        code = int(code_s.strip()) if code_s.strip().isdigit() else 0
        try:
            return code, json.loads(raw)
        except Exception:
            return code, {"_raw": raw[:400]}
    return 0, {"_curl_err": "retries exhausted"}


def upload_iooai(path: pathlib.Path, token: str) -> str:
    for attempt in range(3):
        p = subprocess.run(
            [
                "curl", "-sS", "--http1.1", "--max-time", "90",
                "-X", "POST", "https://api.iooai.cn/v1/uploads",
                "-H", f"Authorization: Bearer {token}",
                "-F", f"file=@{path}",
            ],
            capture_output=True, text=True,
        )
        if p.returncode == 0 and p.stdout.strip().startswith("{"):
            j = json.loads(p.stdout)
            if j.get("url"):
                return j["url"]
        time.sleep(2)
    raise RuntimeError(f"IOOAI upload failed for {path.name}")


def upload_boyesir(path: pathlib.Path, token: str) -> str:
    for attempt in range(3):
        p = subprocess.run(
            [
                "curl", "-sS", "-L", "--http1.1", "--max-time", "90",
                "-X", "POST", "https://boyesir.com/api/ai/upload",
                "-H", f"Authorization: Bearer {token}",
                "-F", f"files=@{path}",
            ],
            capture_output=True, text=True,
        )
        if p.returncode == 0 and p.stdout.strip().startswith("{"):
            j = json.loads(p.stdout)
            if isinstance(j.get("files"), list) and j["files"]:
                u = j["files"][0].get("url")
                if u:
                    return u if u.startswith("http") else f"https://boyesir.com{u}"
            if isinstance(j.get("url"), str):
                u = j["url"]
                return u if u.startswith("http") else f"https://boyesir.com{u}"
        time.sleep(2)
    raise RuntimeError(f"Boyesir upload failed for {path.name}")


def rms_env(path: pathlib.Path) -> list[float]:
    wav = str(path) + ".envtmp.wav"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(path), "-vn", "-ac", "1", "-ar", "16000", "-f", "wav", wav],
        check=True,
    )
    with wave.open(wav, "rb") as w:
        n = w.getnframes()
        samples = struct.unpack(f"<{n}h", w.readframes(n))
    os.remove(wav)
    return [math.sqrt(sum(x * x for x in samples[i : i + 160]) / 160) for i in range(0, len(samples) - 160, 160)]


def best_corr(ref: list[float], hyp: list[float], max_lag: int = 30) -> tuple[float, int]:
    best_c, best_l = -1.0, 0
    for lag in range(-max_lag, max_lag + 1):
        if lag >= 0:
            ln = min(len(ref), len(hyp) - lag)
            a, b = ref[:ln], hyp[lag : lag + ln]
        else:
            ln = min(len(ref) + lag, len(hyp))
            a, b = ref[-lag : -lag + ln], hyp[:ln]
        if len(a) < 100:
            continue
        ma, mb = sum(a) / len(a), sum(b) / len(b)
        num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
        da = math.sqrt(sum((x - ma) ** 2 for x in a))
        db = math.sqrt(sum((y - mb) ** 2 for y in b))
        c = num / (da * db) if da * db > 0 else 0.0
        if c > best_c:
            best_c, best_l = c, lag
    return round(best_c, 4), best_l * 10


def validate_inputs(prompt: str, audio_dur: float | None, seconds: int, has_audio: bool, provider: str = "scapi", is_flf: bool = False) -> list[str]:
    warnings = []
    max_sec = 30 if provider == "scapi" else 20
    if not is_flf and "@Image1" not in prompt:
        warnings.append("Prompt is missing '@Image1' reference tag.")
    if has_audio:
        if "@Audio1" not in prompt:
            warnings.append("Prompt is missing '@Audio1' reference tag (audio input was provided).")
        if provider != "scapi" and not prompt.strip().endswith(VERBATIM_LINE):
            warnings.append(f"Prompt should end with standalone line: {VERBATIM_LINE}")
        if audio_dur is not None:
            if audio_dur > float(max_sec):
                warnings.append(f"Audio duration ({audio_dur:.2f}s) exceeds {max_sec}.0s {provider} Muse-2 limit!")
            elif provider != "scapi" and audio_dur > 10.5:
                warnings.append(
                    f"Audio duration is {audio_dur:.2f}s (>10s). On {provider}, Muse Video 2 @Audio1 tokenizer often stutters after ~10-12s! "
                    "Recommended: use SCAPI (corr=1.000), split audio into <=10s clips, use Mode 1 (omit --audio + --polish-vc2), or pass --overlay-original-audio."
                )
            if seconds < math.ceil(audio_dur):
                warnings.append(f"--seconds={seconds} is shorter than audio ({audio_dur:.2f}s) — speech will be truncated.")
    else:
        if "@Audio1" in prompt:
            warnings.append("Text-only mode (no --audio), but prompt still mentions '@Audio1' — remove @Audio1 lines and put exact speech in quotes.")
        if not is_flf and '"' not in prompt and "«" not in prompt and "'" not in prompt:
            warnings.append("Text-only mode: include exact spoken dialogue in quotes (e.g. saying verbatim: \"...\").")
    if len(prompt) > 3500:
        warnings.append(f"Prompt is very long ({len(prompt)} chars); optimal range is 1200–2500 chars.")
    if seconds < 4 or seconds > max_sec:
        warnings.append(f"--seconds={seconds} is outside {provider} Muse-2 range 4..{max_sec}s.")
    return warnings


def build_qa_sheets(raw_mp4: pathlib.Path, sheet_jpg: pathlib.Path, burst_jpg: pathlib.Path, burst_windows: str | None, seconds: int):
    cols = 6
    rows = max(2, math.ceil((seconds * 2) / cols))
    r1 = subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y", "-i", str(raw_mp4),
            "-vf", f"fps=2,scale=240:-1,drawtext=text='%{{pts\\:flt}}':x=6:y=6:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.65,tile={cols}x{rows}",
            "-frames:v", "1", "-q:v", "2", str(sheet_jpg),
        ],
        capture_output=True, text=True,
    )
    if r1.returncode != 0 or not sheet_jpg.exists():
        # Fallback if ffmpeg lacks libfreetype/drawtext
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-y", "-i", str(raw_mp4),
                "-vf", f"fps=2,scale=240:-1,tile={cols}x{rows}",
                "-frames:v", "1", "-q:v", "2", str(sheet_jpg),
            ],
            check=True,
        )
    if burst_windows:
        parts = []
        for win in burst_windows.split(","):
            win = win.strip()
            if ":" not in win:
                continue
            a, b = win.split(":", 1)
            parts.append(f"between(t,{float(a):.3f},{float(b):.3f})")
        if parts:
            expr = "+".join(parts)
            r2 = subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-y", "-i", str(raw_mp4),
                    "-vf", f"fps=8,scale=240:-1,drawtext=text='%{{pts\\:flt}}':x=6:y=6:fontsize=16:fontcolor=yellow:box=1:boxcolor=black@0.7,select='{expr}',tile=6x2",
                    "-vsync", "0", "-frames:v", "1", "-q:v", "2", str(burst_jpg),
                ],
                capture_output=True, text=True,
            )
            if r2.returncode != 0 or not burst_jpg.exists():
                subprocess.run(
                    [
                        "ffmpeg", "-v", "error", "-y", "-i", str(raw_mp4),
                        "-vf", f"fps=8,scale=240:-1,select='{expr}',tile=6x2",
                        "-vsync", "0", "-frames:v", "1", "-q:v", "2", str(burst_jpg),
                    ],
                    check=False,
                )


def polish_with_vc2(raw_mp4: pathlib.Path, aud_mp3: pathlib.Path, vc2_wav: pathlib.Path, out_mp4: pathlib.Path, el_key: str, voice_id: str) -> tuple[float, int]:
    for _ in range(3):
        p2 = subprocess.run(
            [
                "curl", "-sS", "--http1.1", "--max-time", "120",
                "-X", "POST", f"https://api.elevenlabs.io/v1/speech-to-speech/{voice_id}?output_format=wav_48000",
                "-H", f"xi-api-key: {el_key}",
                "-F", "model_id=eleven_voice_changer_v2",
                "-F", "remove_background_noise=true",
                "-F", 'voice_settings={"stability":0.45,"similarity_boost":0.85,"use_speaker_boost":true}',
                "-F", f"audio=@{aud_mp3};type=audio/mpeg",
                "-o", str(vc2_wav),
            ],
            capture_output=True, text=True,
        )
        if p2.returncode == 0 and vc2_wav.exists() and vc2_wav.stat().st_size > 100000:
            break
        time.sleep(3)
    if not vc2_wav.exists() or vc2_wav.stat().st_size <= 100000:
        raise RuntimeError("ElevenLabs Voice Changer v2 failed to return valid WAV audio.")
    corr, lag = best_corr(rms_env(aud_mp3), rms_env(vc2_wav))
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y",
            "-i", str(raw_mp4), "-i", str(vc2_wav),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-ar", "48000", "-b:a", "256k",
            "-shortest", str(out_mp4),
        ],
        check=True,
    )
    return corr, lag


def _build_opener(proxy: str | None = None):
    if proxy:
        return urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    return urllib.request.build_opener()


def scapi_http_json(method: str, url: str, key: str, body: dict | None = None, proxy: str | None = None, retries: int = 4):
    opener = _build_opener(proxy)
    headers = {"Authorization": key, "User-Agent": "Python-OpenSSL/3"}
    payload = None
    if body is not None:
        payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, data=payload, headers=headers, method=method)
            with opener.open(req, timeout=60) as resp:
                raw = resp.read().decode("utf-8", "ignore")
                try:
                    return resp.status, json.loads(raw)
                except Exception:
                    return resp.status, {"_raw": raw[:400]}
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", "ignore")
            try:
                return e.code, json.loads(raw)
            except Exception:
                return e.code, {"_raw": raw[:400]}
        except urllib.error.URLError as e:
            # Safe to retry POST only on TLS handshake failure (before HTTP body is sent); always safe on GET
            is_handshake = isinstance(e.reason, (ssl.SSLError, ConnectionResetError))
            if attempt < retries and (method == "GET" or is_handshake):
                time.sleep(2 * attempt)
                continue
            raise RuntimeError(f"SCAPI {method} {url} failed: {e}") from e
        except Exception as e:
            if attempt < retries and (method == "GET" or isinstance(e, (ssl.SSLError, ConnectionResetError))):
                time.sleep(2 * attempt)
                continue
            raise RuntimeError(f"SCAPI {method} {url} failed: {e}") from e
    raise RuntimeError("unreachable")


def _resolve_github_repo(explicit_repo: str | None) -> str:
    if explicit_repo and "/" in explicit_repo:
        return explicit_repo.strip()
    p = subprocess.run(["gh", "api", "user", "--jq", ".login"], capture_output=True, text=True)
    if p.returncode != 0 or not p.stdout.strip():
        raise RuntimeError(
            "GitHub CLI (`gh`) is not authenticated. Run `gh auth login` (or pass --image-url / --audio-url directly)."
        )
    return f"{p.stdout.strip()}/muse2-assets"


def _ensure_github_public_repo(repo: str) -> None:
    chk = subprocess.run(["gh", "repo", "view", repo, "--json", "visibility"], capture_output=True, text=True)
    if chk.returncode != 0:
        print(f"[github] Creating public repo {repo} for temporary SCAPI assets...", flush=True)
        subprocess.run(
            ["gh", "repo", "create", repo, "--public", "--description", "Temporary assets for SCAPI Meta Muse Video 2"],
            check=True,
        )
        time.sleep(2)
    else:
        vis = json.loads(chk.stdout).get("visibility", "")
        if vis != "PUBLIC":
            print(f"[github] Switching {repo} -> public for SCAPI fetch...", flush=True)
            subprocess.run(
                ["gh", "repo", "edit", repo, "--visibility", "public", "--accept-visibility-change-consequences"],
                check=True,
            )
            time.sleep(2)


def upload_github_raw(path: pathlib.Path, repo: str, remote_rel: str, proxy: str | None = None) -> tuple[str, str]:
    """Upload a local file via `gh api` (no git clone) and return (raw.githubusercontent.com URL, file_sha)."""
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    existing_sha = None
    chk = subprocess.run(["gh", "api", f"repos/{repo}/contents/{remote_rel}"], capture_output=True, text=True)
    if chk.returncode == 0:
        try:
            existing_sha = json.loads(chk.stdout).get("sha")
        except Exception:
            pass
    payload = {"message": f"muse2 temp asset {path.name}", "content": b64}
    if existing_sha:
        payload["sha"] = existing_sha
    put = subprocess.run(
        ["gh", "api", "-X", "PUT", f"repos/{repo}/contents/{remote_rel}", "--input", "-"],
        input=json.dumps(payload), text=True, capture_output=True, check=True,
    )
    resp = json.loads(put.stdout)
    commit_sha = resp["commit"]["sha"]
    file_sha = resp["content"]["sha"]
    raw_url = f"https://raw.githubusercontent.com/{repo}/{commit_sha}/{remote_rel}"
    # Verify HEAD 200 before spending money on SCAPI (NEVER use cdn.jsdelivr.net — SCAPI drops it!)
    opener = _build_opener(proxy)
    req = urllib.request.Request(raw_url, method="HEAD", headers={"User-Agent": "Python-OpenSSL/3"})
    with opener.open(req, timeout=20) as r:
        if r.status != 200:
            raise RuntimeError(f"GitHub Raw HEAD check failed ({r.status}) for {raw_url}")
    print(f"[github] Uploaded {path.name} -> {raw_url}", flush=True)
    return raw_url, file_sha


def cleanup_github_assets(repo: str, uploaded: list[tuple[str, str]], make_private: bool = False) -> None:
    for remote_rel, file_sha in uploaded:
        try:
            payload = json.dumps({"message": f"cleanup {remote_rel}", "sha": file_sha})
            subprocess.run(
                ["gh", "api", "-X", "DELETE", f"repos/{repo}/contents/{remote_rel}", "--input", "-"],
                input=payload, text=True, capture_output=True,
            )
        except Exception:
            pass
    if make_private:
        subprocess.run(
            ["gh", "repo", "edit", repo, "--visibility", "private", "--accept-visibility-change-consequences"],
            capture_output=True, text=True,
        )
        print(f"[github] Repo {repo} switched back to private.", flush=True)


def upload_no_github(path: pathlib.Path) -> str:
    """Zero-GitHub, zero-registration temporary direct HTTPS uploader for SCAPI.
    - Images (.jpg/.jpeg/.png/.webp): freeimage.host -> Cloudflare CDN direct URL (https://iili.io/...).
    - Audio/Video (.mp3/.wav/.mp4) or image fallback: filebin.net -> direct presigned S3 URL (15 min TTL).
    """
    ext = path.suffix.lower()
    if ext in {".jpg", ".jpeg", ".png", ".webp"}:
        try:
            p = subprocess.run(
                [
                    "curl", "-sS", "--max-time", "30", "-X", "POST",
                    "https://freeimage.host/api/1/upload?key=6d207e02198a847aa98d0a2a901485a5&format=json",
                    "-F", f"source=@{path}",
                ],
                capture_output=True, text=True, check=True,
            )
            d = json.loads(p.stdout)
            url = (d.get("image") or {}).get("url")
            if d.get("status_code") == 200 and url:
                print(f"[no-github/freeimage] Uploaded {path.name} -> {url}", flush=True)
                return url
        except Exception as e:
            print(f"[no-github/freeimage] fallback to filebin ({e})", flush=True)

    mime_map = {
        ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp",
        ".mp3": "audio/mpeg", ".wav": "audio/wav", ".mp4": "video/mp4",
    }
    mime = mime_map.get(ext, "application/octet-stream")
    bin_id = f"muse2{int(time.time())}{os.getpid()}"
    safe_name = f"asset{ext or '.bin'}"
    bin_url = f"https://filebin.net/{bin_id}/{safe_name}"
    subprocess.run(
        [
            "curl", "-sS", "--max-time", "60", "-X", "POST",
            "--data-binary", f"@{path}",
            "-H", f"Content-Type: {mime}",
            bin_url,
        ],
        capture_output=True, text=True, check=True,
    )
    time.sleep(1.5)
    for _ in range(4):
        hdr = subprocess.run(["curl", "-sI", "--max-time", "15", bin_url], capture_output=True, text=True)
        for line in hdr.stdout.splitlines():
            if line.lower().startswith("location:"):
                s3_url = line.split(":", 1)[1].strip()
                if s3_url.startswith("http"):
                    print(f"[no-github/filebin] Uploaded {path.name} -> {s3_url[:80]}...", flush=True)
                    return s3_url
        time.sleep(1.5)
    raise RuntimeError(f"Zero-GitHub upload failed for {path.name} (freeimage.host & filebin.net).")


def run_scapi(args, env, prompt, out_dir, led_path):
    key = env.get("SCAPI_API_KEY") or env.get("SCAPI_KEY", "")
    if not key:
        raise RuntimeError("SCAPI_API_KEY is missing in .env (get it at https://api.scapi.net/user/key)")
    proxy = args.proxy or env.get("SCAPI_PROXY") or env.get("HTTPS_PROXY") or None
    led = json.loads(led_path.read_text()) if led_path.exists() else {}
    uploaded_gh: list[tuple[str, str]] = []
    gh_repo: str | None = None
    force_no_gh = bool(env.get("SCAPI_NO_GITHUB") == "1" or getattr(args, "no_github", False))

    def ensure_url(local_path: str | None, direct_url: str | None, slot: str) -> str | None:
        nonlocal gh_repo, force_no_gh
        if direct_url:
            return direct_url
        if not local_path:
            return None
        lp = pathlib.Path(local_path).expanduser().resolve()
        if not force_no_gh and gh_repo is None:
            try:
                gh_repo = _resolve_github_repo(args.github_repo or env.get("GITHUB_ASSETS_REPO"))
                _ensure_github_public_repo(gh_repo)
            except Exception as e:
                print(f"[scapi] GitHub CLI unavailable ({e}) -> switching automatically to zero-GitHub uploader!", flush=True)
                force_no_gh = True
        if force_no_gh:
            return upload_no_github(lp)
        rel = f"tmp/{args.name}_{int(time.time())}_{slot}{lp.suffix.lower()}"
        url, sha = upload_github_raw(lp, gh_repo, rel, proxy=proxy)
        uploaded_gh.append((rel, sha))
        return url

    try:
        if led.get("provider") == "scapi" and led.get("task_id"):
            tid = led["task_id"]
            t0 = led.get("t0", time.time())
            print(f"[scapi] Resuming existing task {tid}", flush=True)
        else:
            img_url = ensure_url(args.image, args.image_url, "img")
            aud_url = ensure_url(args.audio, args.audio_url, "aud")
            ff_url = ensure_url(args.first_frame, args.first_frame_url, "first")
            lf_url = ensure_url(args.last_frame, args.last_frame_url, "last")

            body = {
                "prompt": prompt,
                "aspect_ratio": args.ratio,
                "duration": args.seconds,
                "resolution": "720p",
                "style": "none",
            }
            if ff_url:
                body["first_frame"] = ff_url
            if lf_url:
                body["last_frame"] = lf_url
            if img_url and not ff_url:
                body["images"] = [img_url]
            if aud_url:
                body["audios"] = [aud_url]

            t0 = time.time()
            hc, j = scapi_http_json("POST", "https://api.scapi.net/api/async/video_muse_2", key, body=body, proxy=proxy, retries=4)
            data = j.get("data") if isinstance(j.get("data"), dict) else {}
            tid = data.get("id")
            led = {"provider": "scapi", "name": args.name, "task_id": tid, "count": data.get("count"), "t0": t0, "http": hc, "submit": j}
            led_path.write_text(json.dumps(led, ensure_ascii=False, indent=2))
            if j.get("code") == 403 or "余额" in str(j.get("msg", "")):
                return "QUOTA_EXCEEDED", led
            if j.get("code") != 200 or not tid:
                raise RuntimeError(f"SCAPI submit failed (HTTP {hc}, code={j.get('code')}): {j}")
            print(f"[scapi] Submitted task {tid} (billed count={data.get('count')} -> ¥{int(data.get('count') or args.seconds)*0.1:.2f})", flush=True)

        last = None
        while time.time() - t0 < 1200:
            time.sleep(15)
            q = urllib.parse.urlencode({"id": tid})
            try:
                _, j = scapi_http_json("GET", f"https://api.scapi.net/api/async/detail?{q}", key, proxy=proxy, retries=4)
            except Exception as e:
                print(f"[scapi] transient poll error: {e}", flush=True)
                continue
            data = j.get("data") if isinstance(j.get("data"), dict) else {}
            st = data.get("status")
            if st != last:
                print(f"[scapi] status={st} ({int(time.time() - t0)}s) msg={data.get('message', '')!r}", flush=True)
                last = st
            if st == 3:
                led.update({"state": "FAILED", "elapsed_s": round(time.time() - t0, 1), "final": data})
                led_path.write_text(json.dumps(led, ensure_ascii=False, indent=2))
                raise RuntimeError(f"SCAPI generation failed: {data.get('message')}")
            if st == 2:
                res_list = data.get("result") or []
                vid_url = res_list[0] if isinstance(res_list, list) and res_list else ""
                if not vid_url:
                    raise RuntimeError(f"SCAPI returned status=2 with empty result: {data}")
                raw_mp4 = out_dir / f"{args.name}_raw.mp4"
                opener = _build_opener(proxy)
                for attempt in range(4):
                    try:
                        req = urllib.request.Request(vid_url, headers={"User-Agent": "Python-OpenSSL/3"})
                        with opener.open(req, timeout=180) as r, open(raw_mp4, "wb") as out:
                            while True:
                                chunk = r.read(262144)
                                if not chunk:
                                    break
                                out.write(chunk)
                        if raw_mp4.stat().st_size > 50000:
                            break
                    except Exception:
                        if attempt == 3:
                            raise
                        time.sleep(3)
                led.update({"state": "DOWNLOADED", "elapsed_s": round(time.time() - t0, 1), "raw_mp4": str(raw_mp4), "final": data})
                led_path.write_text(json.dumps(led, ensure_ascii=False, indent=2))
                return "OK", led
        raise RuntimeError("SCAPI polling timed out after 1200s")
    finally:
        if gh_repo and uploaded_gh and not args.keep_github_files:
            cleanup_github_assets(gh_repo, uploaded_gh, make_private=args.github_private_after)


def run_iooai(args, env, prompt, out_dir, led_path):
    key = env.get("IOOAI_API_KEY", "")
    if not key:
        raise RuntimeError("IOOAI_API_KEY is missing in .env")
    led = json.loads(led_path.read_text()) if led_path.exists() else {}
    if led.get("provider") == "iooai" and led.get("task_id"):
        tid = led["task_id"]
        t0 = led.get("t0", time.time())
        print(f"[iooai] Resuming existing task {tid}", flush=True)
    else:
        img_url = args.image_url or upload_iooai(pathlib.Path(args.image), key)
        has_audio = bool(args.audio or args.audio_url)
        aud_url = (args.audio_url or upload_iooai(pathlib.Path(args.audio), key)) if has_audio else None
        print(f"[iooai] Refs uploaded OK (mode={'audio+image' if has_audio else 'text-only+image'})", flush=True)
        body = {
            "model": env.get("IOOAI_MODEL", "muse-Video-2.0-NW-按秒-720p"),
            "prompt": prompt,
            "seconds": args.seconds,
            "ratio": args.ratio,
            "resolution": "720p",
            "images": [img_url],
        }
        if aud_url:
            body["audios"] = [aud_url]
        t0 = time.time()
        code, j = curl_json("POST", "https://api.iooai.cn/v1/videos", key, body=body, timeout=120)
        tid = j.get("id") or j.get("task_id")
        led = {"provider": "iooai", "name": args.name, "task_id": tid, "t0": t0, "http": code, "submit": j}
        led_path.write_text(json.dumps(led, ensure_ascii=False, indent=2))
        if code == 403 and j.get("code") == "insufficient_user_quota":
            return "QUOTA_EXCEEDED", led
        if not tid:
            raise RuntimeError(f"IOOAI submit failed (HTTP {code}): {j}")
        print(f"[iooai] Submitted task {tid}", flush=True)

    last = None
    while time.time() - t0 < 1500:
        time.sleep(15)
        code, j = curl_json("GET", f"https://api.iooai.cn/v1/videos/{tid}", key, timeout=45)
        if code == 0:
            continue
        st = (j.get("status"), j.get("progress"))
        if st != last:
            print(f"[iooai] status={st[0]} progress={st[1]} ({int(time.time() - t0)}s)", flush=True)
            last = st
        if j.get("status") == "failed":
            led.update({"state": "FAILED", "elapsed_s": round(time.time() - t0, 1), "final": j})
            led_path.write_text(json.dumps(led, ensure_ascii=False, indent=2))
            raise RuntimeError(f"IOOAI generation failed: {j.get('error')}")
        if j.get("status") == "completed" and j.get("download_ready", True):
            url = j.get("output_url") or j.get("download_url")
            raw_mp4 = out_dir / f"{args.name}_raw.mp4"
            for _ in range(4):
                p = subprocess.run(
                    ["curl", "-sS", "-L", "--http1.1", "--max-time", "240", "-H", f"Authorization: Bearer {key}", "-o", str(raw_mp4), url],
                    capture_output=True, text=True,
                )
                if p.returncode == 0 and raw_mp4.exists() and raw_mp4.stat().st_size > 50000:
                    break
                time.sleep(3)
            led.update({"state": "DOWNLOADED", "elapsed_s": round(time.time() - t0, 1), "raw_mp4": str(raw_mp4), "final": j})
            led_path.write_text(json.dumps(led, ensure_ascii=False, indent=2))
            return "OK", led
    raise RuntimeError("IOOAI polling timed out after 1500s")


def run_boyesir(args, env, prompt, out_dir, led_path):
    key = env.get("BOYESIR_API_KEY", "")
    if not key:
        raise RuntimeError("BOYESIR_API_KEY is missing in .env")
    led = json.loads(led_path.read_text()) if led_path.exists() else {}
    if led.get("provider") == "boyesir" and led.get("task_id"):
        tid = led["task_id"]
        t0 = led.get("t0", time.time())
        print(f"[boyesir] Resuming existing task {tid}", flush=True)
    else:
        img_url = args.image_url or upload_boyesir(pathlib.Path(args.image), key)
        has_audio = bool(args.audio or args.audio_url)
        aud_url = (args.audio_url or upload_boyesir(pathlib.Path(args.audio), key)) if has_audio else None
        print(f"[boyesir] Refs ready (mode={'audio+image' if has_audio else 'text-only+image'})", flush=True)
        body = {
            "model": "lec-mvd-muse-video-2",
            "prompt": prompt,
            "duration": args.seconds,
            "ratio": args.ratio,
            "resolution": "720p",
            "images": [img_url],
        }
        if aud_url:
            body["audios"] = [aud_url]
        t0 = time.time()
        code, j = curl_json("POST", "https://boyesir.com/v1/videos/generations", key, body=body, timeout=150)
        tid = j.get("task_id") or j.get("id")
        led = {"provider": "boyesir", "name": args.name, "task_id": tid, "t0": t0, "http": code, "submit": j}
        led_path.write_text(json.dumps(led, ensure_ascii=False, indent=2))
        if not tid:
            if j.get("rc") == 28:
                raise RuntimeError("Boyesir POST timed out (curl 28). Check your Boyesir task list before retrying — task may have been created!")
            raise RuntimeError(f"Boyesir submit failed (HTTP {code}): {j}")
        print(f"[boyesir] Submitted task {tid}", flush=True)

    last = None
    while time.time() - t0 < 1500:
        time.sleep(15)
        code, j = curl_json("GET", f"https://boyesir.com/v1/tasks/{tid}", key, timeout=45)
        if code == 0:
            continue
        st = (j.get("status"), j.get("stage"))
        if st != last:
            print(f"[boyesir] status={st[0]} stage={st[1]} ({int(time.time() - t0)}s)", flush=True)
            last = st
        if j.get("status") == "failed":
            led.update({"state": "FAILED", "elapsed_s": round(time.time() - t0, 1), "final": j})
            led_path.write_text(json.dumps(led, ensure_ascii=False, indent=2))
            raise RuntimeError(f"Boyesir generation failed: {j.get('error')}")
        if j.get("status") == "succeeded":
            vids = (j.get("result") or {}).get("videos") or []
            if not vids:
                raise RuntimeError(f"Boyesir succeeded with no video URL: {j}")
            url = vids[0]
            raw_mp4 = out_dir / f"{args.name}_raw.mp4"
            for attempt in range(5):
                dl_url = url.replace("https://www.boyesir.com/", "https://boyesir.com/") if attempt % 2 == 1 else url
                p = subprocess.run(["curl", "-sS", "-L", "--http1.1", "--max-time", "240", "-o", str(raw_mp4), dl_url], capture_output=True, text=True)
                if p.returncode == 0 and raw_mp4.exists() and raw_mp4.stat().st_size > 50000:
                    break
                time.sleep(3)
            led.update({"state": "DOWNLOADED", "elapsed_s": round(time.time() - t0, 1), "raw_mp4": str(raw_mp4), "final": j})
            led_path.write_text(json.dumps(led, ensure_ascii=False, indent=2))
            return "OK", led
    raise RuntimeError("Boyesir polling timed out after 1500s")


def main():
    ap = argparse.ArgumentParser(description="Render Meta Muse Video 2 clips via SCAPI (¥0.10/s, 4-30s + GitHub Raw), IOOAI (¥2.50), or Boyesir (¥4.50).")
    ap.add_argument("--provider", choices=["scapi", "iooai", "boyesir", "auto"], default=None, help="Provider (default from .env or scapi)")
    ap.add_argument("--env", help="Path to .env file")
    ap.add_argument("--image", help="Local path to portrait image (@Image1)")
    ap.add_argument("--audio", help="Optional local path to voice audio (@Audio1; SCAPI keeps 1:1 audio, IOOAI/Boyesir best <=10s)")
    ap.add_argument("--image-url", help="Optional already-hosted HTTPS URL for @Image1")
    ap.add_argument("--audio-url", help="Optional already-hosted HTTPS URL for @Audio1")
    ap.add_argument("--first-frame", help="SCAPI optional local first_frame image for start->end transition")
    ap.add_argument("--last-frame", help="SCAPI optional local last_frame image for start->end transition")
    ap.add_argument("--first-frame-url", help="SCAPI optional hosted HTTPS URL for first_frame")
    ap.add_argument("--last-frame-url", help="SCAPI optional hosted HTTPS URL for last_frame")
    ap.add_argument("--github-repo", help="GitHub repo (owner/name) for SCAPI auto-upload via raw.githubusercontent.com (default: <gh-user>/muse2-assets)")
    ap.add_argument("--no-github", action="store_true", help="Skip GitHub completely and upload local files via freeimage.host (images) + filebin.net (audio/video)")
    ap.add_argument("--keep-github-files", action="store_true", help="Do not delete temporary files from GitHub repo after SCAPI finishes")
    ap.add_argument("--github-private-after", action="store_true", help="Switch GitHub assets repo back to private after SCAPI finishes")
    ap.add_argument("--proxy", help="Optional HTTP proxy for SCAPI (or set SCAPI_PROXY in .env, e.g. http://127.0.0.1:7897)")
    ap.add_argument("--prompt", help="Prompt text directly")
    ap.add_argument("--prompt-file", help="Path to prompt text file")
    ap.add_argument("--seconds", type=int, default=0, help="Target clip length: 4..30s on SCAPI, 4..20s on IOOAI/Boyesir (0 = auto)")
    ap.add_argument("--ratio", choices=["9:16", "16:9", "1:1", "3:4", "4:3", "21:9"], default="9:16")
    ap.add_argument("--out-dir", default="./output", help="Output directory")
    ap.add_argument("--name", default="muse2_clip", help="Output filename prefix")
    ap.add_argument("--burst-windows", default="1.5:2.15,7.6:8.15", help="Comma-separated start:end windows for 8fps burst strip")
    ap.add_argument("--polish-vc2", action="store_true", help="Run 1-pass ElevenLabs Voice Changer v2 (48kHz WAV) — recommended for Mode 1 text-only")
    ap.add_argument("--overlay-original-audio", action="store_true", help="Drop Muse 2 audio and overlay clean input --audio (-c:v copy) for >10s audio clips on IOOAI/Boyesir")
    ap.add_argument("--dry-run", action="store_true", help="Validate inputs, keys, and prompt without spending money")
    args = ap.parse_args()

    env = load_env(args.env)
    provider = (args.provider or env.get("DEFAULT_PROVIDER", "scapi")).lower()

    if not args.prompt and not args.prompt_file:
        print("ERROR: specify --prompt or --prompt-file", file=sys.stderr)
        sys.exit(1)
    prompt = pathlib.Path(args.prompt_file).read_text(encoding="utf-8").strip() if args.prompt_file else args.prompt.strip()

    is_flf = bool(args.first_frame or args.first_frame_url)
    if not args.image and not args.image_url and not is_flf:
        print("ERROR: specify --image / --image-url (or --first-frame for SCAPI)", file=sys.stderr)
        sys.exit(1)

    has_audio = bool(args.audio or args.audio_url)
    audio_dur = get_duration(pathlib.Path(args.audio)) if args.audio else (float(args.seconds or 10) if args.audio_url else None)
    eff_provider = provider
    if provider == "auto":
        eff_provider = "scapi" if (env.get("SCAPI_API_KEY") or env.get("SCAPI_KEY")) else ("iooai" if env.get("IOOAI_API_KEY") else "boyesir")
    max_sec = 30 if eff_provider == "scapi" else 20
    if args.seconds == 0:
        args.seconds = min(max_sec, max(4, int(math.ceil(audio_dur)))) if audio_dur is not None else 15

    warnings = validate_inputs(prompt, audio_dur, args.seconds, has_audio, provider=eff_provider, is_flf=is_flf)
    mode_lbl = "first+last_frame" if is_flf else ("audio+image" if has_audio else "text-only+image")
    dur_lbl = f"audio={audio_dur:.2f}s" if audio_dur is not None else "no-audio"
    est_cost = f"¥{args.seconds*0.10:.2f}" if eff_provider == "scapi" else ("¥2.50" if eff_provider == "iooai" else "¥4.50")
    print(f"Config: provider={provider} (effective={eff_provider}, est={est_cost}) | mode={mode_lbl} | seconds={args.seconds}s ({dur_lbl}) | ratio={args.ratio} | prompt_chars={len(prompt)}")
    print(f"Keys present: SCAPI={bool(env.get('SCAPI_API_KEY') or env.get('SCAPI_KEY'))} | IOOAI={bool(env.get('IOOAI_API_KEY'))} | BOYESIR={bool(env.get('BOYESIR_API_KEY'))} | ELEVENLABS={bool(env.get('ELEVENLABS_API_KEY') and env.get('ELEVENLABS_VOICE_ID'))}")
    for w in warnings:
        print(f"  WARNING: {w}")

    if args.dry_run:
        if any("exceeds" in w or "outside" in w for w in warnings):
            sys.exit(2)
        print("DRY_RUN_OK (no API call made, ¥0 spent)")
        return

    out_dir = pathlib.Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    led_path = out_dir / f"{args.name}.ledger.json"

    if provider == "scapi":
        status, led = run_scapi(args, env, prompt, out_dir, led_path)
        if status == "QUOTA_EXCEEDED":
            raise RuntimeError("SCAPI insufficient balance! Top up Account balance at https://api.scapi.net or rerun with --provider iooai.")
    elif provider == "iooai":
        status, led = run_iooai(args, env, prompt, out_dir, led_path)
        if status == "QUOTA_EXCEEDED":
            raise RuntimeError("IOOAI insufficient quota! Top up https://console.iooai.cn or rerun with --provider boyesir.")
    elif provider == "boyesir":
        _, led = run_boyesir(args, env, prompt, out_dir, led_path)
    else:  # auto: SCAPI -> IOOAI -> Boyesir
        if env.get("SCAPI_API_KEY") or env.get("SCAPI_KEY"):
            status, led = run_scapi(args, env, prompt, out_dir, led_path)
            if status == "QUOTA_EXCEEDED" and env.get("IOOAI_API_KEY"):
                print("[auto] SCAPI balance low -> switching to IOOAI (¥2.50)...", flush=True)
                status, led = run_iooai(args, env, prompt, out_dir, led_path)
                if status == "QUOTA_EXCEEDED" and env.get("BOYESIR_API_KEY"):
                    print("[auto] IOOAI quota exceeded -> switching to Boyesir (¥4.50)...", flush=True)
                    _, led = run_boyesir(args, env, prompt, out_dir, led_path)
        elif env.get("IOOAI_API_KEY"):
            status, led = run_iooai(args, env, prompt, out_dir, led_path)
            if status == "QUOTA_EXCEEDED":
                print("[auto] IOOAI quota exceeded -> switching to Boyesir (¥4.50)...", flush=True)
                _, led = run_boyesir(args, env, prompt, out_dir, led_path)
        else:
            _, led = run_boyesir(args, env, prompt, out_dir, led_path)

    raw_mp4 = pathlib.Path(led["raw_mp4"])
    aud_mp3 = out_dir / f"{args.name}_raw_audio.mp3"
    sheet_jpg = out_dir / f"{args.name}_sheet.jpg"
    burst_jpg = out_dir / f"{args.name}_burst.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw_mp4), "-vn", "-ac", "1", "-ar", "48000", "-b:a", "256k", str(aud_mp3)], check=True)
    build_qa_sheets(raw_mp4, sheet_jpg, burst_jpg, args.burst_windows, args.seconds)

    final_mp4 = raw_mp4
    if args.overlay_original_audio and args.audio:
        orig_mp4 = out_dir / f"{args.name}_orig_audio.mp4"
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-y",
                "-i", str(raw_mp4), "-i", str(pathlib.Path(args.audio)),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-af", "apad",
                "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "256k",
                "-shortest", "-movflags", "+faststart", str(orig_mp4),
            ],
            check=True,
        )
        led["orig_audio_mp4"] = str(orig_mp4)
        final_mp4 = orig_mp4
        print(f"[overlay] Overlaid clean original input audio (-c:v copy) -> {orig_mp4}", flush=True)
    elif args.polish_vc2:
        el_key = env.get("ELEVENLABS_API_KEY", "")
        voice_id = env.get("ELEVENLABS_VOICE_ID", "")
        if not el_key or not voice_id:
            print("WARNING: --polish-vc2 requested but ELEVENLABS_API_KEY/ELEVENLABS_VOICE_ID missing; keeping raw audio.", file=sys.stderr)
        else:
            vc2_wav = out_dir / f"{args.name}_vc2.wav"
            vc2_mp4 = out_dir / f"{args.name}_vc2.mp4"
            corr, lag = polish_with_vc2(raw_mp4, aud_mp3, vc2_wav, vc2_mp4, el_key, voice_id)
            led["vc2_mp4"] = str(vc2_mp4)
            led["vc2_corr"] = corr
            led["vc2_lag_ms"] = lag
            final_mp4 = vc2_mp4
            print(f"[vc2] Polished 48kHz audio OK | corr={corr} | lag={lag}ms", flush=True)

    led.update({
        "state": "COMPLETED",
        "final_mp4": str(final_mp4),
        "sheet": str(sheet_jpg),
        "burst": str(burst_jpg) if burst_jpg.exists() else None,
        "bytes": final_mp4.stat().st_size,
    })
    led_path.write_text(json.dumps(led, ensure_ascii=False, indent=2))
    print(f"DONE: {final_mp4} ({final_mp4.stat().st_size} bytes)")
    print(f"QA sheets: {sheet_jpg}" + (f" | {burst_jpg}" if burst_jpg.exists() else ""))


if __name__ == "__main__":
    main()
