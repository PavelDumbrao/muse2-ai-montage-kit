# Muse Video 2 + FlowAPI + ElevenLabs STS + Авто-монтаж (v3 — теперь на BeatAPI с оплатой в рублях!)

Этот пакет научит **любого вашего ИИ-агента** (Antigravity, Claude Code, Codex, Cursor, OpenCode, OpenClaw и др.) делать **под ключ**:
- **Создание видео** (`9:16` / `16:9`, `4–30 с`) на **BeatAPI Meta Muse Video 2** (`$0.01/с` ≈ **8 ₽ / 10 с**, оплата **СБП / карты РФ / SberPay / Т-Банк / ЮMoney**, **без китайских иероглифов и без GitHub**) + бесплатные черновики/B-roll через **FlowAPI** и портреты в **Nano Banana 3** (`0 ₽`);
- **Свой настоящий голос 1-в-1** через **ElevenLabs MCP / `eleven_voice_changer_v2` (48 kHz)**;
- **Видеообработку и авто-монтаж** (склейки, паузы, `-14 LUFS`, 35+ монтажных приёмов, гибридный ритм, QA-листы `2 fps` / `8 fps`).

---

## ⚡ Ультра-короткий старт (просто скопируй агенту!)

```text
Скачай и установи обновлённый скилл (v3 — BeatAPI + FlowAPI + ElevenLabs STS + монтаж):
curl -L https://github.com/PavelDumbrao/muse2-ai-montage-kit/archive/refs/heads/main.zip -o muse2-kit.zip && unzip -o muse2-kit.zip
Прочитай SKILL.md и docs/beatapi-flowapi-montage.md. НЕ требуй GitHub.
Запусти python3 scripts/doctor.py и скажи по пунктам, что готово и куда вставить BEATAPI_API_KEY (и при желании ELEVENLABS_API_KEY / ELEVENLABS_VOICE_ID) в .env.
По умолчанию используй BeatAPI (model:muse-video-2, оплата в рублях/СБП), баланс проверяй через GET /v1/usage?period=7d. После проверки помоги собрать мой первый ролик под ключ!
```

> **Главный гайд v3 (BeatAPI + FlowAPI + ElevenLabs STS + монтаж):** [`docs/beatapi-flowapi-montage.md`](docs/beatapi-flowapi-montage.md)
> **Резервные китайские шлюзы (если понадобятся):** [`docs/registration-step-by-step.md`](docs/registration-step-by-step.md)
> **Важно:** в **Antigravity** включи справа режим **`Turbo`**, в **Claude Code** — **«Разрешить все»**, чтобы агент не зависал на вопросах.

---

## 🔗 Быстрые ссылки (главный шлюз №1 — BeatAPI!)

1. **🥇 BeatAPI (`$0.01/с` ≈ 8 ₽ за 10 с, 4–30 с, БЕЗ китайских иероглифов, оплата в рублях!):**
   - Регистрация и пополнение (карты РФ, **СБП**, SberPay, Т-Банк, ЮMoney): **https://beatapi.io/sign-up?aff=XXkM**
   - API-ключи (`API Keys` → вставить в `BEATAPI_API_KEY`): https://beatapi.io/dashboard/apikeys
   - Баланс через API: `GET https://api.beatapi.io/v1/usage?period=7d` (`data.credit_balance`)
   - Бонус по тому же ключу: `muse-image-2` (`$0.008`/фото), `mj-v9 hd` (`$0.085` за 4 кадра 2K **только локации/предметка БЕЗ людей**), нативная загрузка `POST /v1/files`, бесшовный `extend` и **100% автовозврат** при ошибке.
2. **ElevenLabs (свой настоящий голос 1-в-1 через MCP и Speech-to-Speech):**
   - Сайт: https://elevenlabs.io · MCP-адрес: `https://api.elevenlabs.io/v1/mcp` (`Connect MCP → Other MCP Client`).
3. **Резервные шлюзы (по желанию, авто-failover `BeatAPI → SCAPI → Boyesir → IOOAI`):**
   - **SCAPI** (`¥0.10/с`): https://api.scapi.net/user/register?cps=FnxNbOaE (`Account balance`, БЕЗ VIP, ключ БЕЗ `Bearer `)
   - **Boyesir** (`¥4.50` фикс): https://boyesir.com/register?aff=bWK6 (`default 1x`)
   - **IOOAI** (`¥0.10/с`): https://console.iooai.cn/register?aff=7rGC (`default 1x`)

---

## Что понадобится (никаких `pip install` и никакого GitHub!)

1. **Любой ИИ-агент** с терминалом (работайте в одном агенте, не мешайте два на одной папке).
2. **`python3` (3.9+) и `ffmpeg`** *(внешние Python-библиотеки не нужны, `gh` CLI НЕ нужен!)*:
   - macOS: `brew install ffmpeg`
   - Windows: `winget install Gyan.FFmpeg`
3. **Провайдеры Muse Video 2 (авто-порядок failover: `BeatAPI → SCAPI → Boyesir → IOOAI`):**
   - **№1 BeatAPI** (`$0.01/с` ≈ 8 ₽/10 с, 4–30 с, **СБП / карты РФ / SberPay / Т-Банк / ЮMoney**, нативный `POST /v1/files`, бесшовный `extend`, автовозврат): https://beatapi.io/sign-up?aff=XXkM
   - **Резерв №2–4:** SCAPI (`¥0.10/с`), Boyesir (`¥4.50` фикс), IOOAI (`¥0.10/с`).
4. **Проверка за 10 секунд:** `python3 scripts/doctor.py` (проверит `ffmpeg`, ключи без их вывода, **живой баланс BeatAPI через `GET /v1/usage?period=7d`**, резервные шлюзы и загрузки).
5. **ElevenLabs** (свой настоящий голос 1-в-1 через MCP и `eleven_voice_changer_v2` 48 kHz): https://elevenlabs.io (free тест или Starter с клонированием).

---

## Как устроен авто-режим «дуракоустойчивости» (v3 от 21.12.2026)

- **BeatAPI №1 по умолчанию (`DEFAULT_PROVIDER=beatapi`):** без китайских иероглифов, оплата в рублях, нативная загрузка `POST /v1/files` с явным MIME, ретраи `Connection: close` (6×) и живой баланс `GET /v1/usage?period=7d`.
- **Гибрид `FlowAPI` + `BeatAPI Muse 2` + `Nano Banana 3`:** бесплатные черновики и портреты людей — внутри Antigravity (`0 ₽`), финальные живые сцены, VFX, V2V и `extend` — на BeatAPI Muse 2.
- **Авто-порядок `BeatAPI → SCAPI → Boyesir → IOOAI`:** плюс защита от зависаний SCAPI (`status=0` > 8 мин), preflight `Content-Type` и авто-резолв живого slug IOOAI.

---

## 3 готовых сценария (скопируй после `doctor.py`)

### 1. Реалистичный 50/50 сплит `9:16` «Я + открытый MacBook с кругляшком Джарвиса» (`0 мс` липсинк!)
```text
Используй скилл muse2-ai-montage (Шаблон 7 и scripts/build_split_jarvis_sts.py). Сделай реалистичный 15-сек вертикальный сплит 50/50 (9:16): сверху спокойный живой я с телефоном БЕЗ переигрывания (строго фото + промпт БЕЗ @Audio1, естественные глаза без свечения → Scribe v2 → eleven_voice_changer_v2 1-в-1 для 0 мс липсинка), снизу живая камера в комнате снимает открытый MacBook на столе (без лишней клавиатуры) — экран просыпается, загорается кругляшок Джарвиса, отвечает голосом с Jarvis HUD FX и перещёлкивает тумблеры. Задай мне 3 коротких вопроса (фото, тема, что показать на экране) и собери под ключ.
```

### 2. Связка «Astra 6.3 сценарист + Muse 2 рендерер» (золотой стандарт эфира 19.12.2026)
Открой **`Шаблон 8`** в [`docs/prompt-examples.md`](docs/prompt-examples.md) — он учит агента делегировать сценарий, раскадровку и `24 fps`-таймкоды модели Astra 6.3 и запрещает молча подменять Muse 2!

### 3. Пересборка залетевшего Reels в 5–10 стилях (пластилин, лего, вязаные куклы, киберпанк, нуар)
```text
Используй скилл muse2-ai-montage и docs/montage-catalog.md. Предложи 5 вирусных стилей переделки моего ролика/сценария (реализм, пластилин, вязаный stop-motion, киберпанк, нуар) в рамках Muse Video 2 (failover SCAPI -> Boyesir -> IOOAI), покажи цену каждого варианта в юанях и рублях и после моего «да» отрендери с QA-листами 2 fps.
```

---

## Структура пакета
- `SKILL.md` — главный регламент для вашего агента (все грабли и обходы от 19.12.2026).
- `.env.example` — шаблон ключей (`SCAPI_NO_GITHUB=1`, `DEFAULT_PROVIDER=auto`, без секретов).
- `docs/beatapi-flowapi-montage.md` — **новый главный гайд v3: BeatAPI (СБП/рубли) + бесплатный FlowAPI + ElevenLabs STS + видеообработка и авто-монтаж**.
- `docs/registration-step-by-step.md` — пошаговый гайд регистрации резервных шлюзов SCAPI, Boyesir и IOOAI (десктоп + телефон).
- `docs/provider-guide.md` — сравнение провайдеров, тарифы, failover `SCAPI → Boyesir → IOOAI` и диагностика.
- `docs/montage-catalog.md` — каталог 35+ проверенных приёмов (монтаж, экшен, VFX).
- `docs/prompt-examples.md` — 9 готовых шаблонов промптов (включая **Шаблон 7: 50/50 сплит `0 мс`** и **Шаблон 8: Astra 6.3 + Muse 2**).
- `scripts/doctor.py` — **единая автопроверка среды, ключей, живых API, `muse-Video-2.0*` slug и zero-GitHub загрузки**.
- `scripts/muse2_render.py` — универсальный рендерер (`zero-GitHub`, preflight `Content-Type`, авто-резолв IOOAI, детектор кириллицы Boyesir, `SCAPI → Boyesir → IOOAI` failover с 8-мин таймером `status=0`, `eleven_voice_changer_v2`, QA-листы `2 fps` + `8 fps`).
- `scripts/scapi_voice.py` — клон голоса (`¥6` разово, автозакрепление, без GitHub!) и озвучка `MiniMax speech-2.8-hd`.
- `scripts/jarvis_fx.py` — пресет «Джарвис HUD FX» (`-14 LUFS`, 48 kHz).
- `scripts/build_split_jarvis_sts.py` — конвейер `0 мс` липсинка для сплита 50/50 (`Scribe v2` → `eleven_voice_changer_v2` → сборка `1080×1920`).
- `scripts/analyze_audio.py` — анализ пауз речи в кадрах `24 fps`.
