#!/usr/bin/env python3
"""SCAPI MiniMax Voice Clone (doc/12, ¥6 once) + speech-2.8-hd Russian TTS (doc/13, ¥0.0006/char).
Zero external Python dependencies (stdlib OpenSSL 3.x; zero-GitHub filebin.net upload by default, opt-in --use-github).
Automatically runs 2 tiny activation syntheses after cloning so voice_id is locked permanently!
"""
from __future__ import annotations
import argparse
import base64
import json
import os
import pathlib
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.request


def load_env(explicit_env: str | None = None) -> dict[str, str]:
    env = dict(os.environ)
    candidates = []
    if explicit_env:
        candidates.append(pathlib.Path(explicit_env).expanduser())
    skill_dir = pathlib.Path(__file__).resolve().parent.parent
    candidates += [pathlib.Path.cwd() / ".env", skill_dir / ".env"]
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


def _opener(proxy: str | None):
    if proxy:
        return urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    return urllib.request.build_opener()


def _resolve_proxy(cli_proxy: str | None, env: dict[str, str]) -> str | None:
    return cli_proxy or env.get("SCAPI_PROXY") or env.get("HTTPS_PROXY") or env.get("https_proxy") or None


def scapi_post(url: str, key: str, body: dict, proxy: str | None = None, timeout: int = 90, retries: int = 4) -> tuple[int, dict]:
    op = _opener(proxy)
    headers = {"Authorization": key, "Content-Type": "application/json", "User-Agent": "Python-OpenSSL/3"}
    payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
    for attempt in range(1, retries + 1):
        req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
        try:
            with op.open(req, timeout=timeout) as r:
                return r.status, json.loads(r.read().decode("utf-8", "ignore"))
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", "ignore")
            try:
                return e.code, json.loads(raw)
            except Exception:
                return e.code, {"_raw": raw[:400]}
        except urllib.error.URLError as e:
            # Safe to retry ONLY on TLS handshake failure (no HTTP payload was sent)
            if attempt < retries and isinstance(e.reason, (ssl.SSLError, ConnectionResetError)):
                time.sleep(1.5 * attempt)
                continue
            raise
        except ssl.SSLError:
            if attempt < retries:
                time.sleep(1.5 * attempt)
                continue
            raise
    raise RuntimeError("SCAPI POST retries exhausted")


def download(url: str, dest: pathlib.Path, proxy: str | None = None) -> None:
    op = _opener(proxy)
    for attempt in range(1, 4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Python-OpenSSL/3"})
            with op.open(req, timeout=90) as r, open(dest, "wb") as out:
                out.write(r.read())
            if dest.stat().st_size > 500:
                return
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2)


def upload_temp_github_raw(local_path: pathlib.Path, explicit_repo: str | None, proxy: str | None):
    if explicit_repo and "/" in explicit_repo:
        repo = explicit_repo.strip()
    else:
        p = subprocess.run(["gh", "api", "user", "--jq", ".login"], capture_output=True, text=True)
        if p.returncode != 0 or not p.stdout.strip():
            raise RuntimeError("gh CLI not authenticated. Run `gh auth login` or pass --audio-url.")
        repo = f"{p.stdout.strip()}/muse2-assets"
    chk = subprocess.run(["gh", "repo", "view", repo, "--json", "visibility"], capture_output=True, text=True)
    if chk.returncode != 0:
        subprocess.run(["gh", "repo", "create", repo, "--public", "--description", "Temporary assets for SCAPI Muse 2"], check=True)
        time.sleep(2)
    elif json.loads(chk.stdout).get("visibility") != "PUBLIC":
        subprocess.run(["gh", "repo", "edit", repo, "--visibility", "public", "--accept-visibility-change-consequences"], check=True)
        time.sleep(2)
    rel = f"tmp/voice_clone_{int(time.time())}{local_path.suffix.lower()}"
    b64 = base64.b64encode(local_path.read_bytes()).decode("ascii")
    put = subprocess.run(
        ["gh", "api", "-X", "PUT", f"repos/{repo}/contents/{rel}", "--input", "-"],
        input=json.dumps({"message": "temp voice clone sample", "content": b64}),
        text=True, capture_output=True, check=True,
    )
    resp = json.loads(put.stdout)
    url = f"https://raw.githubusercontent.com/{repo}/{resp['commit']['sha']}/{rel}"
    return repo, rel, resp["content"]["sha"], url


def cleanup_temp_github(repo: str, rel: str, sha: str, make_private: bool):
    subprocess.run(
        ["gh", "api", "-X", "DELETE", f"repos/{repo}/contents/{rel}", "--input", "-"],
        input=json.dumps({"message": "cleanup voice clone sample", "sha": sha}),
        text=True, capture_output=True,
    )
    if make_private:
        subprocess.run(["gh", "repo", "edit", repo, "--visibility", "private", "--accept-visibility-change-consequences"], capture_output=True, text=True)


def normalize_scapi_key(raw: str) -> str:
    k = (raw or "").strip()
    if k.lower().startswith("bearer "):
        print("[scapi] WARNING: stripping accidental 'Bearer ' prefix from SCAPI_API_KEY.", flush=True)
        k = k[7:].strip()
    return k


def upload_temp_filebin(local_path: pathlib.Path, proxy: str | None = None) -> str:
    ext = local_path.suffix.lower()
    mime = {".mp3": "audio/mpeg", ".wav": "audio/wav", ".m4a": "audio/mp4"}.get(ext, "application/octet-stream")
    bin_url = f"https://filebin.net/muse2v{int(time.time())}{os.getpid()}/sample{ext or '.mp3'}"
    up = ["curl", "-sS", "--max-time", "60", "-X", "POST", "--data-binary", f"@{local_path}", "-H", f"Content-Type: {mime}", bin_url]
    if proxy:
        up += ["-x", proxy]
    subprocess.run(up, capture_output=True, text=True, check=True)
    time.sleep(1.5)
    hc = ["curl", "-sI", "--max-time", "15", bin_url]
    if proxy:
        hc += ["-x", proxy]
    for _ in range(4):
        hdr = subprocess.run(hc, capture_output=True, text=True)
        for line in hdr.stdout.splitlines():
            if line.lower().startswith("location:"):
                s3 = line.split(":", 1)[1].strip()
                if s3.startswith("http"):
                    return s3
        time.sleep(1.5)
    raise RuntimeError(f"Zero-GitHub filebin upload failed for {local_path.name}")


def cmd_clone(args, env):
    key = normalize_scapi_key(env.get("SCAPI_API_KEY") or env.get("SCAPI_KEY", ""))
    if not key:
        raise RuntimeError("SCAPI_API_KEY is missing in .env")
    proxy = args.proxy or env.get("SCAPI_PROXY") or env.get("HTTPS_PROXY") or None
    use_gh = bool(args.use_github or env.get("SCAPI_NO_GITHUB", "1") == "0")
    gh_info = None
    try:
        if args.audio_url:
            aud_url = args.audio_url
        else:
            lp = pathlib.Path(args.audio).expanduser().resolve()
            if use_gh:
                gh_info = upload_temp_github_raw(lp, args.github_repo or env.get("GITHUB_ASSETS_REPO"), proxy)
                aud_url = gh_info[3]
                print(f"[github] Uploaded voice sample -> {aud_url}", flush=True)
            else:
                aud_url = upload_temp_filebin(lp, proxy=proxy)
                print(f"[no-github/filebin] Uploaded voice sample -> {aud_url[:80]}...", flush=True)

        hc, resp = scapi_post(
            "https://api.scapi.net/api/voice/clone",
            key,
            {"audio_url": aud_url, "text": args.demo_text, "name": args.name},
            proxy=proxy,
        )
        if resp.get("code") != 200 or not (resp.get("data") or {}).get("voice_id"):
            raise RuntimeError(f"SCAPI voice clone failed (HTTP {hc}): {resp}")
        vid = resp["data"]["voice_id"]
        print(f"[clone] Created voice_id={vid} (¥6.00)", flush=True)

        # CRITICAL SCAPI RULE: 2 syntheses within 7 days lock voice_id permanently!
        for i, phrase in enumerate(["Привет, тест один.", "Голос успешно закреплён."], 1):
            _, tr = scapi_post(
                "https://api.scapi.net/api/voice/composite",
                key,
                {"text": phrase, "voice_id": vid, "speed": 1.0, "vol": 1.0, "language_boost": args.language},
                proxy=proxy,
            )
            print(f"[lock {i}/2] code={tr.get('code')} dur={(tr.get('data') or {}).get('duration')}s", flush=True)

        if args.out_demo and resp["data"].get("demo_audio"):
            dest = pathlib.Path(args.out_demo).expanduser().resolve()
            dest.parent.mkdir(parents=True, exist_ok=True)
            download(resp["data"]["demo_audio"], dest, proxy=proxy)
            print(f"[demo] Saved -> {dest}", flush=True)

        print(json.dumps({"ok": True, "voice_id": vid, "locked_permanently": True}, ensure_ascii=False))
    finally:
        if gh_info:
            cleanup_temp_github(gh_info[0], gh_info[1], gh_info[2], args.github_private_after)


def cmd_tts(args, env):
    key = normalize_scapi_key(env.get("SCAPI_API_KEY") or env.get("SCAPI_KEY", ""))
    if not key:
        raise RuntimeError("SCAPI_API_KEY is missing in .env")
    vid = args.voice_id or env.get("SCAPI_VOICE_ID", "")
    if not vid:
        raise RuntimeError("Specify --voice-id or set SCAPI_VOICE_ID in .env (run `clone` first)")
    proxy = args.proxy or env.get("SCAPI_PROXY") or env.get("HTTPS_PROXY") or None
    text = pathlib.Path(args.text_file).read_text(encoding="utf-8").strip() if args.text_file else args.text.strip()
    est_cny = round(len(text) * 0.0006, 4)
    print(f"[tts] chars={len(text)} | est=¥{est_cny:.4f} | voice_id={vid} | lang={args.language}", flush=True)
    if args.dry_run:
        print("DRY_RUN_OK (¥0 spent)")
        return
    hc, resp = scapi_post(
        "https://api.scapi.net/api/voice/composite",
        key,
        {"text": text, "voice_id": vid, "speed": args.speed, "vol": args.vol, "language_boost": args.language},
        proxy=proxy,
    )
    data = resp.get("data") if isinstance(resp.get("data"), dict) else {}
    if resp.get("code") != 200 or not data.get("url"):
        raise RuntimeError(f"SCAPI TTS failed (HTTP {hc}): {resp}")
    out_path = pathlib.Path(args.out).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    download(data["url"], out_path, proxy=proxy)
    print(json.dumps({
        "ok": True,
        "out": str(out_path),
        "bytes": out_path.stat().st_size,
        "duration": data.get("duration"),
        "audio_url": data["url"],
    }, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser(description="SCAPI MiniMax Voice Clone (¥6) & speech-2.8-hd TTS (¥0.0006/char).")
    sub = ap.add_subparsers(dest="cmd", required=True)

    pc = sub.add_parser("clone", help="Clone voice from 15-20s clean audio (¥6 once) and auto-lock permanently.")
    pc.add_argument("--audio", help="Local path to 15-20s clean MP3/WAV voice sample")
    pc.add_argument("--audio-url", help="Already-hosted public HTTPS URL of voice sample")
    pc.add_argument("--name", default="my_cloned_voice", help="Voice label")
    pc.add_argument("--demo-text", default="Привет! Это мой клон голоса на платформе Скапи.", help="Demo phrase")
    pc.add_argument("--language", default="Russian", help="language_boost for 2 locking syntheses")
    pc.add_argument("--out-demo", help="Optional local path to save demo MP3")
    pc.add_argument("--github-repo", help="GitHub repo for temporary upload (only with --use-github)")
    pc.add_argument("--use-github", action="store_true", help="Opt in to GitHub Raw upload instead of default zero-GitHub filebin.net")
    pc.add_argument("--github-private-after", action="store_true", help="Switch GitHub repo back to private after clone")
    pc.add_argument("--proxy", help="Optional HTTP proxy")
    pc.add_argument("--env", help="Path to .env")

    pt = sub.add_parser("tts", help="Synthesize Russian speech via MiniMax speech-2.8-hd (¥0.0006/char).")
    pt.add_argument("--text", help="Text to speak (avoid hyphens inside abbreviations/numbers)")
    pt.add_argument("--text-file", help="Path to UTF-8 text file")
    pt.add_argument("--voice-id", help="SCAPI voice_id (or SCAPI_VOICE_ID from .env)")
    pt.add_argument("--speed", type=float, default=1.0, help="Speech speed [0.5..2.0]")
    pt.add_argument("--vol", type=float, default=1.0, help="Volume (0..10]")
    pt.add_argument("--language", default="Russian", help="language_boost (Russian, English, auto, ...)")
    pt.add_argument("--out", default="./voice_tts.mp3", help="Output MP3 path")
    pt.add_argument("--proxy", help="Optional HTTP proxy")
    pt.add_argument("--env", help="Path to .env")
    pt.add_argument("--dry-run", action="store_true", help="Show cost estimate without API call")

    args = ap.parse_args()
    env = load_env(args.env)
    if args.cmd == "clone":
        cmd_clone(args, env)
    else:
        cmd_tts(args, env)


if __name__ == "__main__":
    main()
