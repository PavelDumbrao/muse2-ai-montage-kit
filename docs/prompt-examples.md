# Эталонные готовые промпты для Meta Muse Video 2

Все шаблоны ниже прошли живую генерацию на **IOOAI** (`¥2.50`) и **Boyesir** (`¥4.50`) с проверкой кадров и прослушиванием ушами.
Замени описание внешности героя в шапке на своё (`@Image1`).

> **Важно по выбору шаблона:**
> - Для длинных роликов **10–20 секунд** используй **Шаблон 0 (Режим 1: БЕЗ `@Audio1` + точный русский текст в кавычках → `--polish-vc2`)** — ноль заиканий на плотной русской речи.
> - Для шаблонов с готовым **`@Audio1`** (Шаблоны 1–4) подавай аудио **кусками строго до 10 секунд** (либо используй `--overlay-original-audio` для возврата чистого исходника на монтаже).

---

## Шаблон 0. РЕЖИМ 1 (БЕЗ `@Audio1`, 15–20 с) — Фото + точный русский текст + 4 монтажных трюка → Voice Changer v2
> Проверено на живом 20-секундном тесте 18.12.2026: 3D-текст за спиной → 50/50 сплит-скрин с серверами → наезд с голограммами → финальный отъезд. Запускать **БЕЗ `--audio`**, с флагом `--polish-vc2`.

```text
16:9 high-end cinematic tech montage, 20s, 720p, 24 fps. Subject is the exact person from @Image1 (identical facial geometry across every cut, describe hair/beard/eye color/outfit clearly, eyes fully open from frame 00:00 looking directly into the camera, rare brief blinking). He/She speaks clearly and energetically in Russian (calm confident voice, crystal clear articulation, steady unhurried pace, zero background music, zero sound effects, zero subtitles), saying verbatim: "Ваш точный русский текст до 35–40 слов. Сложные англицизмы пишите понятной русской фонетикой." Visual montage synced smoothly while the mouth stays clearly visible and speech flows uninterrupted:
00:00–00:05: Dark obsidian studio with warm amber backlight; huge glossy 3D metallic amber letters 'VPS 24/7' slide smoothly BEHIND head and shoulders with crisp depth rotoscoping.
00:05–00:10: Clean 50/50 vertical split screen divided by a thin glowing amber line — left side shows glowing server rack blades in a dark cloud datacenter, right side frames speaker talking directly to camera with confident hand gestures.
00:10–00:15: Fast energetic push-in into a sleek dark studio with subtle glowing amber holographic icons floating softly in deep bokeh behind shoulders, never blocking the face.
00:15–00:20: Smooth cinema pull-back to hero medium shot with warm Rembrandt key light and a confident approving smile as speech ends. Clean studio silence after the final word.
```

---

## Шаблон 1. Композитинг и раскладки (Режим 2 с `@Audio1`, резать кусками до 10 с или с `--overlay-original-audio`)
> Ротоскопинг 3D-текста за спиной → 50/50 сплит-скрин → PiP-кружок поверх AI-таймлайна → театральный прожектор → триптих с раскрытием.

```text
15s vertical 9:16, 720p, 24fps. Premium editorial compositing with precise masks and clean motion graphics. The exact person from @Image1, identical face in every panel and cut (describe hair/beard/eye color/outfit clearly). Eyes fully open from frame 00:00 looking directly into the lens, rare brief blinking. Confident expressive delivery, restrained chest-level gestures.

@Audio1 is the immutable master clock. Preserve the complete Russian monologue at original speed, every word, syllable and pause intact. Never skip, repeat, compress or accelerate speech. All visible versions of the speaker share exact simultaneous lip sync to one continuous voice track. Silence after 13.82s through 15s. No background music, no sound effects.

0.000–1.583s | TEXT BEHIND SUBJECT. Original dark studio from @Image1. Enormous bold white 3D letters reading exactly 'MUSE 2' scale forward behind the speaker. Their precisely rotoscoped head and shoulders occlude the middle of the lettering. Fine amber rim light separates silhouette from typography.

1.583–3.125s | HORIZONTAL SPLIT. Two equal stacked rectangles with a razor-thin white horizontal divider. Upper half shows speaker front-facing. Lower half shows the same speaker from a 45-degree side angle beside an open laptop. Both speak in perfect synchronization.

3.125–7.833s | PICTURE-IN-PICTURE. Expand a futuristic video editing timeline across the entire screen. Animated video thumbnails of the speaker, AI generation previews and moving audio waveform appear in sequence. Speaker continues talking inside a perfectly circular live inset at bottom right, 34% of screen width, thin white border.

7.833–10.833s | SPOTLIGHT. Return to full-frame speaker. Background falls into pure pitch black. A hard overhead theatrical spotlight creates a visible cone of luminous haze, sculpted cheekbones and bright eye catchlights.

10.833–15.000s | TRIPTYCH. Three equal horizontal strips show synchronized left 3/4, frontal and right 3/4 views. At 11.917s smoothly expand the central strip vertically with eased motion, pushing outer strips offscreen. Reach full frame at 13.833s and hold a warm confident smile.

Keep the original voice and speech audio from @Audio1 verbatim without alteration.
```

---

## Шаблон 2. Вирусные Reels + кириллические титры + стоп-кадр стикер
> Freeze Frame со стикером строго в паузе → 3 кириллических поп-ап титра ровно под слова → ч/б нуар → свайп-шторка со сменой одежды → golden bokeh slow-mo.

```text
15s vertical 9:16, 720p, 24fps. Premium viral Reels editing. Exact person from @Image1, identical face across every edit, original outfit until the wardrobe swap. Eyes fully open from frame 00:00 looking directly into the lens, rare brief blinking. Confident expressive delivery, restrained gestures.

@Audio1 dictates every visual cue. Preserve the complete Russian monologue at original speed, every word, syllable and pause intact. Never skip, repeat, shorten or accelerate speech to fit graphics. Maintain precise continuous lip sync whenever speaking. Titles are silent overlays. Speech ends at 13.82s, silence through 15s. No background music, no sound effects.

0.000–2.083s | FREEZE FRAME STICKER. Live studio greeting. At exactly 1.583s during silence, a visual shutter flash captures the speaker with closed lips and slight smile. HOLD ONE IDENTICAL STILL IMAGE for 12 frames. Zero facial movement or blinking. Cut entire silhouette into a glossy paper sticker with a thick continuous 15px pure white outline. Replace background with a bold yellow-black halftone poster. Pop rigid sticker to 108% scale, tilt 4 degrees, hard drop shadow. At 2.083s snap back to live studio footage before speech resumes.

2.083–7.792s | KINETIC TYPOGRAPHY. Uninterrupted speaking portrait. Keep titles absent until 4.417s. Display one bold uppercase yellow-white title at a time below chin (never covering mouth), fast elastic scale pop synchronized to its exact spoken word:
4.417–5.292s 'MUSE 2'
6.125–6.792s 'ГОЛОС'
6.917–7.583s 'ФОТО'
Clear each title completely between cues. Preserve all intervening spoken words. Exact spelling only.

7.792–10.833s | COLOR SNAP. Instant hard switch to high-contrast monochrome noir with deep blacks, crisp silver eye highlights and dramatic side lighting.

10.833–12.625s | PUSH WIPE. A sharp vertical seam pushes the monochrome shot left, revealing full-color speaker in a stylish warm beige hoodie, identical pose, eye coordinates and ongoing lip movements.

12.625–15.000s | SPEED RAMP. Warm golden bokeh swells behind them. Ramp background motion only until 13.833s. Then ease speaker into graceful slow motion and a confident smile.

Keep the original voice and speech audio from @Audio1 verbatim without alteration.
```

---

## Шаблон 3. Живое движение (Walk & Talk + Match-Cut в шаге + Орбита 360°)
> Шаг вперёд + 3D-текст за движущимся героем → Whip Pan → ходьба по стеклянному офису → Action Match Cut на солнечную улицу → 360° орбита на дождливой неоновой улице → возврат колонной в студию.

```text
15s vertical 9:16, 720p, 24fps. Cinematic action commercial. Lock exact @Image1 identity across every location. Eyes fully open from frame 00:00 looking directly into the lens, rare brief blinking. Stable facial geometry, natural joints, exactly five fingers per hand. Real foot contact, weight transfer and natural arm swing.

@Audio1 is the immutable master clock. Preserve the complete Russian monologue at original speed, every word, syllable and pause intact. Never skip, repeat, compress or accelerate speech. No background music, no sound effects. Exact Russian lip sync throughout speech. Keep speaking lips unobstructed. Real-time performance until 13.833s.

0.000–1.583s: Dark studio from @Image1. Speaker pushes away from desk edge, steps energetically toward camera and opens one palm. Huge extruded white 'MUSE 2' scales 65% to 125% BEHIND their moving head and shoulders with precise silhouette masking.

1.583–2.083s SILENCE: 12-frame horizontal whip pan, 180px directional streaks, resolving sharply.

2.083–5.333s: Bright glass tech-office corridor. 28mm stabilized camera dollies backward at walking speed. Speaker strides forward, alternating expressive chest-level gestures.

5.333–5.500s SILENCE: Hard action match cut mid-stride. Match advancing foot, shoulder angle, hand position, scale and velocity exactly.

5.500–7.708s: Continue the exact same uninterrupted step on a sunny metropolitan street with cafes, trees and defocused pedestrians.

7.708–8.083s SILENCE: Eye-locked hard cut to rainy neon city street. Match pupil coordinates and face size.

8.083–11.917s: Fast smooth 360-degree gimbal orbit. Speaker follows the lens with coordinated turning steps, hips, torso and head, maintaining frontal eye contact and readable lips.

11.917–13.833s: Blurred dark pillar wipes background back to original studio, protecting the speaking face. Speaker takes final step and settles.

13.833–15.000s SILENCE: Confident nod and warm slow-motion smile.

Keep the original voice and speech audio from @Audio1 verbatim without alteration.
```

---

## Шаблон 4. Хардкор-VFX (Bullet-Time + Огонь/Молнии + Зрачок + Невесомость)
> Подброшенная чашка кофе в Bullet-Time + касание капли в 1× → огонь и синие молнии в ладонях → пролёт сквозь зрачок на арену → невесомость с парящими объектами.

```text
15s vertical 9:16, 720p, 24fps. @Audio1 is the immutable master clock. Preserve the complete Russian monologue at original speed, every word, syllable and pause intact. Never skip, repeat, compress or accelerate speech. No background music, no sound effects.

Exact person from @Image1, eyes fully open from frame 00:00, direct lens gaze, rare brief blinks, exactly five fingers per hand. Speaker always moves and speaks at 1x with precise Russian lip sync and clear mouth visibility.

0.000–1.583s: Dark studio from @Image1. Speaker holds a steaming espresso cup. At 1.530s they toss it upward beside their face.

1.583–5.333s: Coffee erupts into a spectacular amber liquid fan. Freeze the cup, curved liquid sheets and hundreds of spherical droplets absolutely motionless in 3D world space. Clear facial sightline by 2.042s. Camera smoothly orbits 90 degrees around the frozen splash while speaker moves and speaks normally at 1x, lightly touching one suspended droplet with index fingertip while all other droplets remain fixed.

5.333–7.708s: Hard cut into dramatic darkness. Both palms open at chest level (five distinct fingers each). Real orange flames curl above left palm with rising embers; branching blue electrical arcs flicker above right palm. Authentic warm orange and cold blue dual lighting sculpts cheeks and clothing.

7.708–8.083s: Rapid 8-frame macro dive into speaker's iris, past radial fibers and through the black pupil. Emerge fully by 8.042s.

8.083–10.833s: Vast futuristic auditorium. Speaker strides beneath volumetric spotlights, giant screen and thousands of defocused audience lights.

10.833–13.833s: Gravity switches off. Speaker's feet lift smoothly off the stage. A laptop, cinema camera, microphone and paper sheets drift and rotate independently around them while speaking face stays centered and clear.

13.833–15.000s: Restore gravity and original studio. Speaker lands softly, nods and smiles confidently.

Keep the original voice and speech audio from @Audio1 verbatim without alteration.
```

---

## Шаблон 5. Живой диалог с физической сферой ИИ-ассистента (20 с, «Джарвис», SCAPI)
> Спикер вживую переговаривается с настольной светящейся сферой ИИ-помощника: киношный `rack focus` на пульсирующую сферу (красный → циан → изумруд), пока спикер реально слушает с закрытым ртом и реагирует мимикой, затем возврат оригинальной 48 кГц мастер-дорожки (`--overlay-original-audio`).

```text
Cinematic 20s dialogue between the speaker (@Image1) and their physical desk AI orb assistant, lip-synced to @Audio1.
Keep the speaker's exact likeness, natural realistic human eyes matching @Image1 (strictly NO glowing eyes), clothing, walnut desk, closed laptop (NO external keyboard).

0.0–3.5s: Speaker smiles leaning toward the matte-obsidian desk orb and speaks synced to @Audio1.
3.6–9.5s: AI ORB SPEAKS — SPEAKER'S LIPS STAY COMPLETELY CLOSED listening with surprised furrowed brows; camera rack-focuses to the orb pulsing amber-red light onto the desk in sync with @Audio1.
9.6–12.4s: HARD CUT to tighter medium shot — speaker reacts surprised, gestures and speaks synced to @Audio1.
12.5–17.5s: AI ORB SPEAKS — SPEAKER'S LIPS STAY COMPLETELY CLOSED listening as the orb ring shifts calm emerald-cyan, pulsing light onto the desk; speaker nods slightly and smiles impressed.
17.6–18.8s: Speaker nods decisively and speaks synced to @Audio1.
18.8–20.0s: Orb flashes crisp emerald-gold confirmation pulse, speaker leans back smiling.

Audio track matches @Audio1 verbatim, no background music.
```

---

## Шаблон 7. ЭТАЛОН: Реалистичный 50/50 сплит `9:16` «Живой спокойный разговор + комнатная камера на открытый MacBook с кругляшком Джарвиса» (`0 мс` липсинк, 15 с)
> **Золотой стандарт реализма:** сверху — живой, абсолютно спокойный человек (без театра и переигрывания!) говорит в телефон; снизу — реальная камера в комнате снимает открытый MacBook на столе, который **сам просыпается из спящего экрана** на голосе человека, включает светящийся кругляшок Джарвиса, отвечает голосом и прямо на экране перещёлкивает кнопки.
>
> **Железный порядок сборки (`0 мс` липсинка!):**
> 1. **Верх (человек)** генерируй **СТРОГО БЕЗ `@Audio1`** (`только фото + Промпт 7А` с ударениями `U+0301`) — так Muse 2 даёт 100% нативный липсинк и спокойную игру.
> 2. Прогони звук верха через `scripts/build_split_jarvis_sts.py analyze` (Scribe v2 снимет точные пословные паузы) и затем `sts-dialog` (прогонит реплики человека 1-в-1 через `eleven_voice_changer_v2` с дельтой `0–10 мс`, а ответы AI — через голос Джарвиса + HUD FX).
> 3. **Низ (открытый MacBook в комнате)** генерируй через SCAPI `video_muse_2` с `first_frame` (тёмный спящий экран того же MacBook), `images: [фото MacBook с кругляшком]` и **`audios: [master_sts_jarvis.mp3]`** (в нижнем кадре нет человеческих губ, поэтому `@Audio1` безопасно синхронизирует пульсацию кругляшка Джарвиса с каждым словом!).
> 4. Склей обе половины через `scripts/build_split_jarvis_sts.py stack` в `1080×1920`, `30 fps`.

### Промпт 7А (Верхняя половина `16:9`, 15 с — СТРОГО БЕЗ `@Audio1`!)
```text
Ultra-realistic candid real-life video of the person from @Image1 sitting calmly in a quiet cafe holding their black smartphone in voice-assistant mode.
Natural realistic human eyes matching @Image1 (strictly NO glowing eyes).
ACTING STYLE: Very calm, understated, grounded everyday behavior of a real busy founder — minimal natural micro-expressions, NO exaggerated smiling, NO wide eyes, NO theatrical acting, NO big gestures. Subtle natural handheld camera feel.
Russian dialogue only, clear natural Russian pronunciation with proper word stress, NO background music:
0-3s: The person speaks casually and calmly into the phone: «Герме́с, ну что там по зака́зам за вчера́?»
3-8s: The person's LIPS STAY COMPLETELY CLOSED as they calmly listen looking down at the phone screen while the cyan voice wave pulses and a calm male AI voice replies from the phone speaker: «Зака́зов реко́рд. Но чёрная футбо́лка ушла́ в ми́нус на се́мьдесят рубле́й.»
8-10.5s: The person calmly, matter-of-factly says into the phone: «Выключа́й тогда́ всю рекла́му.»
10.5-15s: The person's LIPS STAY COMPLETELY CLOSED as they listen calmly and give one tiny natural nod at the end while the phone AI voice replies: «Всю не на́до, бе́лая в плю́се. Шесть убы́точных уже́ на па́узе.»
```

### Промпт 7Б (Нижняя половина `16:9`, 15 с — `first_frame` спящего MacBook + `@Image1` с кругляшком + `@Audio1` мастер-дорожка)
```text
Ultra-realistic candid real-life camera shot in a sunlit modern room filming the open Space Black MacBook Pro resting on a walnut wooden desk, matching the exact framing, desk, mug, plant, and daylight room from @Image1.
STRICT REALISM: Only the open MacBook Pro on the desk — NO hands, NO people, NO external keyboard, NO floating sci-fi holograms outside the display. Subtle natural tripod camera stillness with authentic daylight sheen on the screen glass.
0.0-2.6s: The MacBook screen starts dark and asleep; as the user speaks (@Audio1), around 1.2s-2.6s the display smoothly wakes up and illuminates, and the sleek glowing cyan-gold circular Jarvis AI voice ring from @Image1 blooms brightly in the center of the MacBook screen, casting soft cyan light onto the keyboard.
3.0-8.1s: As the AI voice speaks (@Audio1), the glowing Jarvis ring pulses rhythmically and vividly in sync with every spoken word; at 4.5s the pulsing ring slides neatly to the top-right corner of the MacBook screen while a clean dark Russian dashboard opens showing a red highlighted card 'Чёрная футболка -70 ₽'.
8.1-10.1s: While the user replies, the Jarvis ring glows softly and steadily in calm listening mode on the MacBook screen.
10.1-15.0s: As the AI voice replies (@Audio1), the Jarvis ring pulses actively in emerald-cyan while a green card 'Белая футболка +58 ₽' lights up and a crisp white mouse cursor glides down six red switches on the MacBook screen, clicking them smoothly OFF to dark gray one by one.
```

---

## Шаблон 6. Живой диалог с AR-голограммой в стиле Тони Старка (20 с, SCAPI)
> Парящее золотое ядро ИИ + полупрозрачные карточки цифр `-70 ₽` / `+58 ₽` прямо в воздухе с реальным светом на лице спикера, переключение карточек в такт голосу Джарвиса.

```text
Cinematic 20s Iron Man style dialogue between the speaker (@Image1) and their floating AR hologram assistant, lip-synced to @Audio1.
Keep the speaker's exact likeness, natural realistic human eyes matching @Image1 (strictly NO glowing eyes on the speaker), dark sweatshirt, clean desk (NO extra keyboard).

0.0–3.5s: Speaker smiles looking at the floating golden neural orb hologram on the left and speaks synced to @Audio1.
3.6–9.5s: HOLOGRAM SPEAKS — SPEAKER'S LIPS STAY COMPLETELY CLOSED listening in surprise with raised brows; the golden neural orb pulses brightly to @Audio1 and the crimson '-70 ₽' HUD card floats closer, casting warm light on the speaker's face.
9.6–12.4s: Speaker leans slightly toward the hologram, gestures in surprise and speaks synced to @Audio1.
12.5–17.5s: HOLOGRAM SPEAKS — SPEAKER'S LIPS STAY COMPLETELY CLOSED listening as the emerald '+58 ₽' HUD card lights up forward and the red card dims, casting calm emerald-gold light on the speaker; they smile impressed.
17.6–18.8s: Speaker nods approvingly and speaks synced to @Audio1.
18.8–20.0s: Hologram pulses bright emerald-gold confirmation ring, speaker smiles confidently.

Audio track matches @Audio1 verbatim, no background music.
```

---

## Шаблон 7. ЭТАЛОН: Реалистичный 50/50 сплит `9:16` «Живой спокойный разговор + комнатная камера на открытый MacBook с кругляшком Джарвиса» (`0 мс` липсинк, 15 с)
> **Золотой стандарт реализма:** сверху — живой, абсолютно спокойный человек (без театра и переигрывания!) говорит в телефон; снизу — реальная камера в комнате снимает открытый MacBook на столе, который **сам просыпается из спящего экрана** на голосе человека, включает светящийся кругляшок Джарвиса, отвечает голосом и прямо на экране перещёлкивает кнопки.
>
> **Железный порядок сборки (`0 мс` липсинка!):**
> 1. **Верх (человек)** генерируй **СТРОГО БЕЗ `@Audio1`** (`только фото + Промпт 7А` с ударениями `U+0301`) — так Muse 2 даёт 100% нативный липсинк и спокойную игру.
> 2. Прогони звук верха через `scripts/build_split_jarvis_sts.py analyze` (Scribe v2 снимет точные пословные паузы) и затем `sts-dialog` (прогонит реплики человека 1-в-1 через `eleven_voice_changer_v2` с дельтой `0–10 мс`, а ответы AI — через голос Джарвиса + HUD FX).
> 3. **Низ (открытый MacBook в комнате)** генерируй через SCAPI `video_muse_2` с `first_frame` (тёмный спящий экран того же MacBook), `images: [фото MacBook с кругляшком]` и **`audios: [master_sts_jarvis.mp3]`** (в нижнем кадре нет человеческих губ, поэтому `@Audio1` безопасно синхронизирует пульсацию кругляшка Джарвиса с каждым словом!).
> 4. Склей обе половины через `scripts/build_split_jarvis_sts.py stack` в `1080×1920`, `30 fps`.

### Промпт 7А (Верхняя половина `16:9`, 15 с — СТРОГО БЕЗ `@Audio1`!)
```text
Ultra-realistic candid real-life video of the person from @Image1 sitting calmly in a quiet cafe holding their black smartphone in voice-assistant mode.
Natural realistic human eyes matching @Image1 (strictly NO glowing eyes).
ACTING STYLE: Very calm, understated, grounded everyday behavior of a real busy founder — minimal natural micro-expressions, NO exaggerated smiling, NO wide eyes, NO theatrical acting, NO big gestures. Subtle natural handheld camera feel.
Russian dialogue only, clear natural Russian pronunciation with proper word stress, NO background music:
0-3s: The person speaks casually and calmly into the phone: «Герме́с, ну что там по зака́зам за вчера́?»
3-8s: The person's LIPS STAY COMPLETELY CLOSED as they calmly listen looking down at the phone screen while the cyan voice wave pulses and a calm male AI voice replies from the phone speaker: «Зака́зов реко́рд. Но чёрная футбо́лка ушла́ в ми́нус на се́мьдесят рубле́й.»
8-10.5s: The person calmly, matter-of-factly says into the phone: «Выключа́й тогда́ всю рекла́му.»
10.5-15s: The person's LIPS STAY COMPLETELY CLOSED as they listen calmly and give one tiny natural nod at the end while the phone AI voice replies: «Всю не на́до, бе́лая в плю́се. Шесть убы́точных уже́ на па́узе.»
```

### Промпт 7Б (Нижняя половина `16:9`, 15 с — `first_frame` спящего MacBook + `@Image1` с кругляшком + `@Audio1` мастер-дорожка)
```text
Ultra-realistic candid real-life camera shot in a sunlit modern room filming the open Space Black MacBook Pro resting on a walnut wooden desk, matching the exact framing, desk, mug, plant, and daylight room from @Image1.
STRICT REALISM: Only the open MacBook Pro on the desk — NO hands, NO people, NO external keyboard, NO floating sci-fi holograms outside the display. Subtle natural tripod camera stillness with authentic daylight sheen on the screen glass.
0.0-2.6s: The MacBook screen starts dark and asleep; as the user speaks (@Audio1), around 1.2s-2.6s the display smoothly wakes up and illuminates, and the sleek glowing cyan-gold circular Jarvis AI voice ring from @Image1 blooms brightly in the center of the MacBook screen, casting soft cyan light onto the keyboard.
3.0-8.1s: As the AI voice speaks (@Audio1), the glowing Jarvis ring pulses rhythmically and vividly in sync with every spoken word; at 4.5s the pulsing ring slides neatly to the top-right corner of the MacBook screen while a clean dark Russian dashboard opens showing a red highlighted card 'Чёрная футболка -70 ₽'.
8.1-10.1s: While the user replies, the Jarvis ring glows softly and steadily in calm listening mode on the MacBook screen.
10.1-15.0s: As the AI voice replies (@Audio1), the Jarvis ring pulses actively in emerald-cyan while a green card 'Белая футболка +58 ₽' lights up and a crisp white mouse cursor glides down six red switches on the MacBook screen, clicking them smoothly OFF to dark gray one by one.
```
