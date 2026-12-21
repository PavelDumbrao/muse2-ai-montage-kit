#!/usr/bin/env python3
"""Unified self-check ("doctor") for muse2-ai-montage-kit.

Checks:
  1. Runtime dependencies: python3 (>=3.9), ffmpeg, ffprobe (+ drawtext support), optional gh CLI
  2. .env file & API keys (strictly masked — never prints secrets)
  3. Live reachability of SCAPI, Boyesir, IOOAI (+ auto-resolves live muse-Video-2.0* slug via GET /v1/models)
  4. Optional ElevenLabs subscription & remaining credits
  5. Live zero-GitHub upload smoke test (freeimage.host -> iili.io & filebin.net -> S3 Location:, verifying Content-Type != text/html)

Zero third-party Python dependencies (pure stdlib).
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import pathlib
import re
import shutil
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

# 1x1 valid JPEG (160 bytes) for zero-GitHub upload smoke test
TINY_JPEG_B64 = (
    "/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////"
    "////////////wgALCAABAAEBAREA/8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAQABPxA="
)

DEFAULT_IOOAI_SLUG = "muse-Video-2.0-NW-按秒-720p"


def load_env(explicit_env: str | None = None) -> tuple[dict[str, str], pathlib.Path | None]:
    env = dict(os.environ)
    candidates: list[pathlib.Path] = []
    if explicit_env:
        candidates.append(pathlib.Path(explicit_env).expanduser())
    skill_dir = pathlib.Path(__file__).resolve().parent.parent
    candidates += [pathlib.Path.cwd() / ".env", skill_dir / ".env"]
    found: pathlib.Path | None = None
    for p in candidates:
        if p.exists() and p.is_file():
            if found is None:
                found = p
            for ln in p.read_text(encoding="utf-8", errors="ignore").splitlines():
                ln = ln.strip()
                if not ln or ln.startswith("#") or "=" not in ln:
                    continue
                k, v = ln.split("=", 1)
                k = k.replace("export ", "").strip()
                v = v.strip().strip('"').strip("'")
                if k and not env.get(k):
                    env[k] = v
    return env, found


def mask_key(val: str) -> str:
    if not val:
        return "<missing>"
    v = val.strip()
    if len(v) <= 8:
        return "*" * len(v)
    return f"{v[:4]}...{v[-4:]} (len={len(v)})"


def is_placeholder(val: str) -> bool:
    low = val.lower()
    return (not val) or ("вставьте" in low) or ("your-" in low) or ("example" in low)


def build_opener(proxy: str | None = None):
    if proxy:
        return urllib.request.build_opener(
            urllib.request.ProxyHandler({"http": proxy, "https": proxy})
        )
    return urllib.request.build_opener()


def http_json(url: str, headers: dict[str, str], proxy: str | None = None, timeout: int = 20):
    op = build_opener(proxy)
    hdrs = {"User-Agent": "Python-OpenSSL/3", **headers}
    last_err = None
    for att in range(1, 3):
        try:
            req = urllib.request.Request(url, headers=hdrs, method="GET")
            with op.open(req, timeout=timeout) as r:
                raw = r.read().decode("utf-8", "ignore")
                try:
                    return r.status, json.loads(raw), None
                except Exception:
                    return r.status, {"_raw": raw[:300]}, None
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", "ignore")
            try:
                return e.code, json.loads(raw), None
            except Exception:
                return e.code, {"_raw": raw[:300]}, None
        except Exception as e:
            last_err = str(e)
            if att < 2:
                time.sleep(1.5)
    return 0, {}, last_err


def pick_best_iooai_muse_model(model_ids: list[str], configured: str | None = None) -> tuple[str | None, list[str]]:
    muse = [m for m in model_ids if "muse" in m.lower()]
    if configured and configured in model_ids:
        return configured, muse
    priorities = [
        lambda m: m == DEFAULT_IOOAI_SLUG,
        lambda m: "muse-video-2.0" in m.lower() and "720p" in m.lower(),
        lambda m: "muse" in m.lower() and "2.0" in m.lower() and "720p" in m.lower(),
        lambda m: "muse" in m.lower() and "2" in m.lower() and "720p" in m.lower(),
        lambda m: "muse" in m.lower() and "720p" in m.lower(),
    ]
    for fn in priorities:
        hits = [m for m in muse if fn(m)]
        if hits:
            return hits[0], muse
    return (muse[0] if muse else None), muse


def check_content_type(url: str, expected_prefix: str, proxy: str | None = None) -> tuple[bool, int, str]:
    op = build_opener(proxy)
    for method in ("HEAD", "GET"):
        hdrs = {"User-Agent": "Python-OpenSSL/3"}
        if method == "GET":
            hdrs["Range"] = "bytes=0-1023"
        try:
            req = urllib.request.Request(url, headers=hdrs, method=method)
            with op.open(req, timeout=20) as r:
                ct = (r.headers.get("Content-Type") or "").split(";", 1)[0].strip().lower()
                if r.status in (200, 206):
                    if ct == "text/html":
                        return False, r.status, ct
                    if expected_prefix and ct and not ct.startswith(expected_prefix) and ct != "application/octet-stream":
                        return False, r.status, ct
                    return True, r.status, ct
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (403, 405):
                continue
            return False, e.code, (e.headers.get("Content-Type") or "")
        except Exception as e:
            return False, 0, str(e)
    return False, 0, "unreachable"


def test_zero_github_uploads(proxy: str | None = None) -> list[dict]:
    results = []
    with tempfile.TemporaryDirectory(prefix="muse2_doctor_") as td:
        tmp = pathlib.Path(td)
        img = tmp / "probe.jpg"
        # Generate a real valid 32x32 JPEG via ffmpeg (tiny stub bytes are rejected by image hosts)
        g = subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x111318:s=32x32:d=1", "-frames:v", "1", str(img)],
            capture_output=True, text=True,
        )
        if g.returncode != 0 or not img.exists():
            img.write_bytes(base64.b64decode(TINY_JPEG_B64))
        binf = tmp / "probe.mp3"
        binf.write_bytes(b"ID3\x03\x00\x00\x00\x00\x00\x00" + b"\x00" * 64)

        # 1) freeimage.host -> iili.io
        fi_ok, fi_msg, fi_url = False, "", ""
        try:
            cmd = [
                "curl", "-sS", "--max-time", "25", "-X", "POST",
                "https://freeimage.host/api/1/upload?key=6d207e02198a847aa98d0a2a901485a5&format=json",
                "-F", f"source=@{img}",
            ]
            if proxy:
                cmd += ["-x", proxy]
            p = subprocess.run(cmd, capture_output=True, text=True)
            d = json.loads(p.stdout) if p.stdout.strip().startswith("{") else {}
            fi_url = ((d.get("image") or {}).get("url") or "").strip()
            if d.get("status_code") == 200 and fi_url:
                ct_ok, st, ct = check_content_type(fi_url, "image/", proxy=proxy)
                fi_ok = ct_ok
                fi_msg = f"HTTP {st}, Content-Type={ct}, url={fi_url}"
            else:
                fi_msg = f"upload failed: {p.stdout[:180] or p.stderr[:180]}"
        except Exception as e:
            fi_msg = f"exception: {e}"
        results.append({
            "name": "upload:freeimage.host (images)",
            "status": "OK" if fi_ok else "WARN",
            "detail": fi_msg,
            "hint": "" if fi_ok else "Проверьте доступ к freeimage.host (VPN/прокси) или передавайте SCAPI_PROXY / --use-github.",
        })

        # 2) filebin.net -> S3 Location:
        fb_ok, fb_msg = False, ""
        try:
            bin_id = f"muse2doc{int(time.time())}{os.getpid()}"
            bin_url = f"https://filebin.net/{bin_id}/probe.mp3"
            cmd = [
                "curl", "-sS", "--max-time", "25", "-X", "POST",
                "--data-binary", f"@{binf}",
                "-H", "Content-Type: audio/mpeg",
                bin_url,
            ]
            if proxy:
                cmd += ["-x", proxy]
            subprocess.run(cmd, capture_output=True, text=True, check=True)
            time.sleep(1.5)
            hcmd = ["curl", "-sI", "--max-time", "15", bin_url]
            if proxy:
                hcmd += ["-x", proxy]
            s3_url = ""
            for _ in range(3):
                hdr = subprocess.run(hcmd, capture_output=True, text=True)
                for line in hdr.stdout.splitlines():
                    if line.lower().startswith("location:"):
                        cand = line.split(":", 1)[1].strip()
                        if cand.startswith("http"):
                            s3_url = cand
                            break
                if s3_url:
                    break
                time.sleep(1.5)
            if s3_url:
                ct_ok, st, ct = check_content_type(s3_url, "", proxy=proxy)
                fb_ok = ct_ok and ct != "text/html"
                fb_msg = f"HTTP {st}, Content-Type={ct}, host={urllib.request.urlparse(s3_url).netloc}"
            else:
                fb_msg = "filebin.net did not return S3 Location header"
        except Exception as e:
            fb_msg = f"exception: {e}"
        results.append({
            "name": "upload:filebin.net (audio/video)",
            "status": "OK" if fb_ok else "WARN",
            "detail": fb_msg,
            "hint": "" if fb_ok else "Проверьте доступ к filebin.net / storage.filebin.net (VPN/прокси) или используйте IOOAI/Boyesir (встроенный upload).",
        })
    return results


def main() -> int:
    ap = argparse.ArgumentParser(description="Check environment, keys, live APIs, IOOAI slug, and zero-GitHub uploads.")
    ap.add_argument("--env", help="Explicit path to .env file")
    ap.add_argument("--skip-upload-test", action="store_true", help="Skip live freeimage.host / filebin.net upload probe")
    ap.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    args = ap.parse_args()

    env, env_path = load_env(args.env)
    proxy = env.get("SCAPI_PROXY") or env.get("HTTPS_PROXY") or env.get("https_proxy") or None
    checks: list[dict] = []

    def add(name: str, status: str, detail: str, hint: str = ""):
        checks.append({"name": name, "status": status, "detail": detail, "hint": hint})

    # 1. Local tools
    py_ok = sys.version_info >= (3, 9)
    add(
        "python3",
        "OK" if py_ok else "FAIL",
        f"{sys.version.split()[0]} ({sys.executable})",
        "" if py_ok else "Установите Python 3.9+ (brew install python / winget install Python.Python.3.12).",
    )
    ffmpeg_p = shutil.which("ffmpeg")
    ffprobe_p = shutil.which("ffprobe")
    if ffmpeg_p and ffprobe_p:
        has_dt = "drawtext" in subprocess.run(["ffmpeg", "-filters"], capture_output=True, text=True).stdout
        add(
            "ffmpeg/ffprobe",
            "OK",
            f"installed (drawtext={'yes' if has_dt else 'no, fallback active'})",
        )
    else:
        add(
            "ffmpeg/ffprobe",
            "FAIL",
            f"ffmpeg={bool(ffmpeg_p)}, ffprobe={bool(ffprobe_p)}",
            "Установите ffmpeg: macOS -> `brew install ffmpeg`; Windows -> `winget install Gyan.FFmpeg`.",
        )

    gh_p = shutil.which("gh")
    if gh_p:
        gh_auth = subprocess.run(["gh", "auth", "status"], capture_output=True, text=True).returncode == 0
        add("gh CLI (optional)", "OK", f"installed, auth={'yes' if gh_auth else 'no (zero-GitHub active)'}")
    else:
        add("gh CLI (optional)", "OK", "not installed — не нужен, по умолчанию работает zero-GitHub (freeimage.host + filebin.net)")

    # 2. .env & upload mode
    no_gh_default = env.get("SCAPI_NO_GITHUB", "1") != "0"
    add(
        ".env file",
        "OK" if env_path else "WARN",
        f"{env_path if env_path else 'not found (using process env)'} | SCAPI_NO_GITHUB={'1 (default)' if no_gh_default else '0 (GitHub Raw)'} | proxy={proxy or 'none'}",
        "" if env_path else "Скопируйте `.env.example` в `.env` и заполните хотя бы один ключ (SCAPI_API_KEY / BOYESIR_API_KEY / IOOAI_API_KEY).",
    )

    live_providers = 0

    # 2b. BeatAPI (PRIMARY №1 — RUB/SBP, native POST /v1/files, official balance GET /v1/usage?period=7d)
    beat_key = (env.get("BEATAPI_API_KEY") or "").strip()
    if is_placeholder(beat_key):
        add("BeatAPI (№1, $0.01/s, СБП/РФ)", "WARN", "BEATAPI_API_KEY не задан", "Регистрация и пополнение в рублях: https://beatapi.io/sign-up?aff=XXkM -> API Keys -> вставьте BEATAPI_API_KEY в .env.")
    else:
        st, j, err = http_json(
            "https://api.beatapi.io/v1/usage?period=7d",
            {"Authorization": f"Bearer {beat_key}", "Connection": "close"},
            proxy=proxy,
        )
        if err:
            add("BeatAPI (№1, $0.01/s, СБП/РФ)", "FAIL", f"network/TLS error ({err[:140]})", "Проверьте интернет или прокси до https://api.beatapi.io.")
        elif st == 200 and isinstance(j, dict):
            d = j.get("data") if isinstance(j.get("data"), dict) else j
            bal = float(d.get("credit_balance") or 0.0)
            used7 = float(d.get("credits_settled") or 0.0)
            tasks7 = int(d.get("total_tasks") or 0)
            live_providers += 1
            add(
                "BeatAPI (№1, $0.01/s, СБП/РФ)",
                "OK" if bal >= 0.5 else "WARN",
                f"{mask_key(beat_key)} | balance=${bal:.2f} | 7d=${used7:.2f} ({tasks7} tasks)",
                "" if bal >= 0.5 else "Баланс низкий — пополните рублями/СБП на https://beatapi.io/dashboard/billing.",
            )
        else:
            add("BeatAPI (№1, $0.01/s, СБП/РФ)", "FAIL", f"HTTP {st}: {str(j)[:140]}", "Проверьте BEATAPI_API_KEY на https://beatapi.io/dashboard/apikeys.")

    # 3. SCAPI (№2 reserve)
    scapi_raw = (env.get("SCAPI_API_KEY") or env.get("SCAPI_KEY") or "").strip()
    if is_placeholder(scapi_raw):
        add("SCAPI (№1, ¥0.10/s)", "WARN", "SCAPI_API_KEY не задан", "Кабинет: https://api.scapi.net -> Sign Up -> Account balance (НЕ VIP!) -> Console -> Key Management.")
    else:
        if scapi_raw.lower().startswith("bearer "):
            add("SCAPI key format", "WARN", "обнаружен префикс 'Bearer ' — в SCAPI он запрещён (403)!", "Удалите слово 'Bearer ' из SCAPI_API_KEY в .env (muse2_render.py теперь тоже срезает его автоматически).")
            scapi_key = scapi_raw[7:].strip()
        else:
            scapi_key = scapi_raw
        st, j, err = http_json(
            "https://api.scapi.net/api/async/detail?id=doctor_probe_0000",
            {"Authorization": scapi_key},
            proxy=proxy,
        )
        if err:
            add("SCAPI (№1, ¥0.10/s)", "FAIL", f"network/TLS error ({err[:140]})", "На macOS/РФ часто нужен прокси: укажите `SCAPI_PROXY=http://127.0.0.1:7897` (порт Clash/VPN) в `.env` и повторите doctor.py.")
        elif st == 401 or j.get("code") == 401:
            add("SCAPI (№1, ¥0.10/s)", "FAIL", f"key rejected (HTTP {st}, code={j.get('code')}, key={mask_key(scapi_key)})", "Проверьте ключ в Console -> Key Management (https://api.scapi.net/user/key), БЕЗ 'Bearer '.")
        elif st == 403 or j.get("code") == 403:
            add("SCAPI (№1, ¥0.10/s)", "FAIL", f"forbidden/balance (HTTP {st}, code={j.get('code')}, msg={str(j.get('msg',''))[:80]})", "Проверьте ключ (без 'Bearer') и баланс Account balance (НЕ VIP) на https://api.scapi.net.")
        elif st == 200:
            live_providers += 1
            add("SCAPI (№1, ¥0.10/s)", "OK", f"reachable & accepted ({mask_key(scapi_key)}, api code={j.get('code')}, msg={str(j.get('msg',''))[:50]})")
        else:
            add("SCAPI (№1, ¥0.10/s)", "WARN", f"unexpected HTTP {st}: {str(j)[:120]}", "Проверьте статус https://api.scapi.net.")

    # 4. Boyesir
    bys_key = (env.get("BOYESIR_API_KEY") or "").strip()
    if is_placeholder(bys_key):
        add("Boyesir (№2 failover, ¥4.50)", "WARN", "BOYESIR_API_KEY не задан", "Кабинет: https://boyesir.com -> RU язык -> Кошелек -> API ключи (группа default 1x).")
    else:
        st, j, err = http_json(
            "https://boyesir.com/v1/models",
            {"Authorization": f"Bearer {bys_key}"},
            proxy=proxy,
        )
        if err:
            add("Boyesir (№2 failover, ¥4.50)", "FAIL", f"network/TLS error ({err[:140]})", "Проверьте интернет/прокси (Boyesir иногда рвёт TLS — повторите doctor.py).")
        elif st == 200 and isinstance(j.get("data"), list):
            ids = [m.get("id", "") for m in j["data"]]
            muse = [m for m in ids if "muse" in m.lower()]
            has_lec = "lec-mvd-muse-video-2" in ids
            bal_note = ""
            at, uid = env.get("BOYESIR_ACCESS_TOKEN", ""), env.get("BOYESIR_USER_ID", "")
            if at and uid:
                bs, bj, _ = http_json("https://boyesir.com/api/user/self", {"Authorization": at, "New-Api-User": uid}, proxy=proxy)
                if bs == 200 and isinstance(bj.get("data"), dict):
                    bal_note = f", balance=¥{bj['data'].get('quota', 0) / 500000 * 7.3:.2f}"
            if has_lec:
                live_providers += 1
                add("Boyesir (№2 failover, ¥4.50)", "OK", f"{mask_key(bys_key)} | {len(ids)} models | lec-mvd-muse-video-2 LIVE{bal_note}")
            else:
                add("Boyesir (№2 failover, ¥4.50)", "WARN", f"key OK, but lec-mvd-muse-video-2 not listed (muse={muse}){bal_note}", "Проверьте группу ключа: нужна группа `default` (1x), НЕ `vip`.")
        else:
            add("Boyesir (№2 failover, ¥4.50)", "FAIL", f"HTTP {st}: {str(j)[:140]}", "Проверьте BOYESIR_API_KEY (нужен ключ группы `default 1x`).")

    # 5. IOOAI (+ auto-resolve live muse-Video-2.0* slug!)
    io_key = (env.get("IOOAI_API_KEY") or "").strip()
    if is_placeholder(io_key):
        add("IOOAI (№3 failover, ¥2.50/按秒)", "WARN", "IOOAI_API_KEY не задан", "Кабинет: https://console.iooai.cn -> RU язык -> Wallet & redemption -> API ключ (default 1x).")
    else:
        st, j, err = http_json(
            "https://api.iooai.cn/v1/models",
            {"Authorization": f"Bearer {io_key}"},
            proxy=proxy,
        )
        if err:
            add("IOOAI (№3 failover, ¥2.50/按秒)", "FAIL", f"network/TLS error ({err[:140]})", "Проверьте интернет/прокси до https://api.iooai.cn (не console.iooai.cn!).")
        elif st == 200 and isinstance(j.get("data"), list):
            ids = [m.get("id", "") for m in j["data"]]
            cfg_model = (env.get("IOOAI_MODEL") or "").strip() or None
            best, muse = pick_best_iooai_muse_model(ids, configured=cfg_model)
            stale_warn = ""
            if cfg_model and cfg_model not in ids:
                stale_warn = f" | ВНИМАНИЕ: IOOAI_MODEL='{cfg_model}' снят! Авто-замена -> '{best}'"
            if best:
                live_providers += 1
                add(
                    "IOOAI (№3 failover, auto-slug)",
                    "WARN" if stale_warn else "OK",
                    f"{mask_key(io_key)} | {len(ids)} models | resolved={best} | all_muse={muse}{stale_warn}",
                    "" if not stale_warn else f"Оставьте `IOOAI_MODEL=` пустым в `.env` (авто-резолв) или укажите `IOOAI_MODEL={best}`.",
                )
            else:
                add("IOOAI (№3 failover, auto-slug)", "WARN", f"key OK ({len(ids)} models), но модели *muse* не найдены", "Проверьте группу ключа: нужна группа `default 1x` на https://console.iooai.cn.")
        else:
            add("IOOAI (№3 failover, auto-slug)", "FAIL", f"HTTP {st}: {str(j)[:140]}", "Проверьте IOOAI_API_KEY (endpoint должен быть https://api.iooai.cn, ключ группы default 1x).")

    # 6. ElevenLabs (optional)
    el_key = (env.get("ELEVENLABS_API_KEY") or "").strip()
    el_vid = (env.get("ELEVENLABS_VOICE_ID") or "").strip()
    if not el_key or is_placeholder(el_key):
        add("ElevenLabs (optional STS/VC v2)", "OK", "не задан (не обязателен — SCAPI сохраняет ваш голос 1:1!)")
    else:
        st, j, err = http_json("https://api.elevenlabs.io/v1/user/subscription", {"xi-api-key": el_key}, proxy=proxy)
        if st == 200:
            rem = int(j.get("character_limit", 0)) - int(j.get("character_count", 0))
            add(
                "ElevenLabs (optional STS/VC v2)",
                "OK" if el_vid else "WARN",
                f"tier={j.get('tier')} | remaining={rem:,} chars | voice_id={'set' if el_vid else 'MISSING'}",
                "" if el_vid else "Добавьте ELEVENLABS_VOICE_ID=... в .env для работы `--polish-vc2`.",
            )
        else:
            add("ElevenLabs (optional STS/VC v2)", "WARN", f"HTTP {st} ({err or str(j)[:100]})", "Проверьте ELEVENLABS_API_KEY на https://elevenlabs.io (или оставьте пустым).")

    # 7. Zero-GitHub upload smoke test
    if not args.skip_upload_test:
        checks.extend(test_zero_github_uploads(proxy=proxy))

    # 8. Summary
    has_fail = any(c["status"] == "FAIL" for c in checks)
    deps_ok = all(c["status"] == "OK" for c in checks if c["name"] in ("python3", "ffmpeg/ffprobe"))

    if args.json:
        print(json.dumps({"ok": deps_ok and live_providers > 0, "live_providers": live_providers, "checks": checks}, ensure_ascii=False, indent=2))
    else:
        print("=== MUSE2 AI MONTAGE KIT — DOCTOR ===")
        icon = {"OK": "[OK]  ", "WARN": "[WARN]", "FAIL": "[FAIL]"}
        for c in checks:
            print(f"{icon[c['status']]} {c['name']}: {c['detail']}")
            if c.get("hint"):
                print(f"       -> {c['hint']}")
        print("-" * 50)
        if deps_ok and live_providers > 0:
            print(f"ИТОГ: ГОТОВО К РАБОТЕ! Доступно живых провайдеров Muse 2: {live_providers}/4 (приоритет auto: BeatAPI -> SCAPI -> Boyesir -> IOOAI).")
            print("Следующий шаг: python3 scripts/muse2_render.py --provider beatapi --image me.jpg --prompt-file prompt.txt --dry-run")
        else:
            print("ИТОГ: ЕСТЬ ПРОБЛЕМЫ. Исправьте пункты [FAIL]/[WARN] выше и запустите `python3 scripts/doctor.py` снова.")
            if not has_fail and live_providers == 0:
                print("Подсказка: добавьте BEATAPI_API_KEY в `.env` (https://beatapi.io/sign-up?aff=XXkM) — оплата в рублях/СБП.")

    return 0 if (deps_ok and live_providers > 0) else 1


if __name__ == "__main__":
    raise SystemExit(main())
