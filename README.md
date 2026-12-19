# Muse Video 2: AI-монтаж, движение и кино-VFX под ключ (скилл для учеников)

Этот пакет научит **любого вашего ИИ-агента** (Claude Code, Antigravity, Codex, Cursor, OpenCode, OpenClaw и др.) создавать из **1 фотографии + голоса или текста** готовые Reels/Shorts (`9:16`) и горизонтальные ролики (`16:9`) на **4–30 секунд** с нативным монтажом, живым движением и VFX-эффектами **от 6 ₽ за 5 с до 37 ₽ за 30 с** — **без After Effects, без VPS и БЕЗ аккаунта GitHub!**

---

## ⚡ Ультра-короткий непробиваемый старт (просто скопируй агенту!)

```text
Скачай и установи скилл БЕЗ GitHub:
curl -L https://github.com/PavelDumbrao/muse2-ai-montage-kit/archive/refs/heads/main.zip -o muse2-kit.zip && unzip -o muse2-kit.zip
Прочитай SKILL.md и docs/registration-step-by-step.md. НЕ требуй GitHub (режим zero-GitHub уже включён по умолчанию!).
Запусти python3 scripts/doctor.py, скажи по пунктам чего не хватает (и куда вставить мои ключи SCAPI / Boyesir / IOOAI / ElevenLabs в .env).
Модель видео НЕ подменять (только Muse Video 2, failover строго SCAPI -> Boyesir -> IOOAI). После проверки помоги мне сделать первый ролик!
```

> **Где взять ключи за 5 минут (со всеми кнопками на компьютере и телефоне):** [`docs/registration-step-by-step.md`](docs/registration-step-by-step.md)
> **Важно:** в **Antigravity** включи справа (замочек) режим **`Turbo`**, в **Claude Code** — **«Разрешить все»**, чтобы агент не зависал на вопросах.

---

## 🔗 Все прямые ссылки на регистрацию, пополнение и API-ключи

> **Главное правило при регистрации:** когда сервис отправляет код подтверждения на почту (в **SCAPI** — кнопка `Send code`, а также в **Boyesir / IOOAI**, если включено поле Email), **сразу проверяйте папку «СПАМ»** — письмо с 6-значным кодом почти всегда падает туда! Вводите код из письма **ДО** решения капчи.

1. **SCAPI (`¥0.10/с`, 4–30 с, основной шлюз):**
   - Регистрация (ввести почту → `Send code` → **код из письма / папки СПАМ до капчи** → короткий пароль 8–12 букв/цифр без дефисов): https://api.scapi.net/user/register?cps=FnxNbOaE
   - Вход в кабинет: https://api.scapi.net/user/login?lang=en-US
   - Пополнение именно **`Account balance`** на `¥30–100` *(НЕ покупать VIP!)*: https://api.scapi.net/user/usercenter
   - Получение API-ключа (`Key Management`, в `.env` без слова `Bearer`!): https://api.scapi.net/user/key
2. **Boyesir (`¥4.50` фикс, 4–20 с, русский интерфейс — главный резерв):**
   - Регистрация (на русском; если попросит код на почту — проверить Входящие и СПАМ): https://boyesir.com/register?aff=bWK6
   - Пополнение (`Кошелек` — Alipay / WeChat QR или код → `Обменять квоту`): https://boyesir.com/wallet
   - Создание API-ключа (`+ Создать ключ API` → группа **`default (1x)`**): https://boyesir.com/keys
   - Витрина моделей (`lec-mvd-muse-video-2`): https://boyesir.com/pricing
3. **IOOAI (`¥0.10/с`, 4–20 с, бесплатный upload без GitHub + авто-резолв живого slug):**
   - Регистрация (пароль строго `8–20` символов; если попросит код на почту — проверить СПАМ): https://console.iooai.cn/register?aff=7rGC
   - Шаг 1 пополнения — купить код активации (`Purchase center`, `¥30–50`): https://console.iooai.cn/purchase
   - Шаг 2 пополнения — активировать код (`Wallet & redemption` → `ЕСТЬ КОД?` → `Обменять квоту`): https://console.iooai.cn/wallet
   - Создание API-ключа (`+ Создать ключ API` → группа **`default (1x)`**): https://console.iooai.cn/keys
   - Витрина моделей (`muse-Video-2.0-NW-按秒-720p`): https://console.iooai.cn/pricing

---

## Что понадобится (никаких `pip install` и никакого GitHub!)

1. **Любой ИИ-агент** с терминалом (работайте в одном агенте, не мешайте два на одной папке).
2. **`python3` (3.9+) и `ffmpeg`** *(внешние Python-библиотеки не нужны, `gh` CLI НЕ нужен!)*:
   - macOS: `brew install ffmpeg`
   - Windows: `winget install Gyan.FFmpeg`
3. **Провайдеры Muse Video 2 (авто-порядок failover: `SCAPI → Boyesir → IOOAI`):**
   - **№1 SCAPI** (`¥0.10/с`, 4–30 с, `1:1` звук `@Audio1`, `first_frame → last_frame`): https://api.scapi.net → **Account balance** *(НЕ VIP!)* → `Console → Key Management` *(ключ БЕЗ `Bearer `!)*.
   - **№2 Boyesir** (`¥4.50` фикс, 4–20 с — главный резерв при очередях SCAPI!): https://boyesir.com → RU язык → `Кошелек` → ключ `default 1x` (`lec-mvd-muse-video-2`).
   - **№3 IOOAI** (встроенный бесплатный upload, 4–20 с, авто-резолв живого slug `muse-Video-2.0*`): https://console.iooai.cn → RU язык → `Wallet & redemption` → ключ `default 1x`.
4. **Проверка за 10 секунд:** `python3 scripts/doctor.py` (сам проверит `ffmpeg`, ключи без их вывода, живую доступность всех 3 шлюзов, актуальный `muse-Video-2.0*` slug и тест zero-GitHub загрузки `freeimage.host` / `filebin.net`).
5. **Опционально — ElevenLabs** (№1 по качеству голоса и `0 мс` липсинка): https://elevenlabs.io (free или Starter `$5/мес`). Для SCAPI с готовым голосом `@Audio1` не обязателен!

---

## Как устроен авто-режим «дуракоустойчивости» (v2 от 19.12.2026)

- **Zero-GitHub по умолчанию (`SCAPI_NO_GITHUB=1`):** фото автоматически грузятся через `freeimage.host → iili.io` (Cloudflare CDN), аудио/видео — через `filebin.net → S3 Location:`. ZIP-установка одной командой.
- **Preflight `Content-Type` до списания денег:** скрипт сам блокирует `text/html` ссылки (`tmpfiles.org`, `qu.ax`, `temp.sh`) ДО платного `POST`.
- **Авто-резолв живого slug IOOAI:** больше никаких `HTTP 404 model_not_found` — `muse2_render.py` и `doctor.py` сами читают `GET https://api.iooai.cn/v1/models`.
- **Авто-детектор кириллицы на Boyesir:** сразу предупреждает про ошибку переводчика `外语提示词翻译服务暂时不可用` и подсказывает обход (`100% EN` промпт + русский `@Audio1 ≤ 10 с`), а при сбое перекидывает в IOOAI.
- **Failover `SCAPI → Boyesir → IOOAI` + защита от зависания `status=0` (> 8 мин):** печатает заметное предупреждение, сохраняет исходный `scapi_stalled_task_id` в `.ledger.json` и переключается на Boyesir → IOOAI.
- **Авто-срезка случайного `Bearer `** в `SCAPI_API_KEY`.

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
- `docs/registration-step-by-step.md` — **подробный пошаговый гайд регистрации, пополнения и ключей SCAPI, Boyesir и IOOAI (десктоп + телефон)**.
- `docs/provider-guide.md` — сравнение провайдеров, тарифы, failover `SCAPI → Boyesir → IOOAI` и диагностика.
- `docs/montage-catalog.md` — каталог 35+ проверенных приёмов (монтаж, экшен, VFX).
- `docs/prompt-examples.md` — 9 готовых шаблонов промптов (включая **Шаблон 7: 50/50 сплит `0 мс`** и **Шаблон 8: Astra 6.3 + Muse 2**).
- `scripts/doctor.py` — **единая автопроверка среды, ключей, живых API, `muse-Video-2.0*` slug и zero-GitHub загрузки**.
- `scripts/muse2_render.py` — универсальный рендерер (`zero-GitHub`, preflight `Content-Type`, авто-резолв IOOAI, детектор кириллицы Boyesir, `SCAPI → Boyesir → IOOAI` failover с 8-мин таймером `status=0`, `eleven_voice_changer_v2`, QA-листы `2 fps` + `8 fps`).
- `scripts/scapi_voice.py` — клон голоса (`¥6` разово, автозакрепление, без GitHub!) и озвучка `MiniMax speech-2.8-hd`.
- `scripts/jarvis_fx.py` — пресет «Джарвис HUD FX» (`-14 LUFS`, 48 kHz).
- `scripts/build_split_jarvis_sts.py` — конвейер `0 мс` липсинка для сплита 50/50 (`Scribe v2` → `eleven_voice_changer_v2` → сборка `1080×1920`).
- `scripts/analyze_audio.py` — анализ пауз речи в кадрах `24 fps`.
