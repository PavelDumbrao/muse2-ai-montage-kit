# Каталог проверенных приёмов Meta Muse Video 2 (35+ рецептов)

Каждый приём ниже прошёл живую проверку на реальных 15-секундных роликах `9:16` (`720p`, `24 fps`) с сохранением 100% внешности героя и непрерывного русского липсинка. Используй формулировки-ядра прямо в своих промптах, подставляя реальные таймкоды из `analyze_audio.py`.

---

## Часть 1. 20 монтажных приёмов (камера, композитинг, аналог, Reels)

### Группа A — Камера и переходы (1–5)
| № | Приём | Рабочая формулировка для промпта Muse 2 | Как сажать на таймлайн |
|---|---|---|---|
| 1 | **Crash Zoom (Zoom Blur)** | `rapid high-energy crash zoom straight into a tight close-up of eyes with strong radial motion blur streaks radiating outward, snapping into crisp focus` | Лучше ставить на вход кадра (`0.000s`) или в чистую паузу с резким `snap cut`. |
| 2 | **Whip Pan → Новая локация** | `12-frame horizontal whip pan across a dark wall with 180px full-frame directional motion blur, resolving sharply inside a bright sunlit panoramic glass office` | Строго в паузу речи (`0.17–0.50 s`). Физический проезд через тёмную стену даёт настоящий смаз. |
| 3 | **Extreme Hitchcock Dolly Zoom (Вертиго)** | `Physically race the camera backward while aggressively zooming from 18mm wide-angle to 105mm telephoto. Lock speaker's head at the exact same size and center coordinates. Behind them, window grids, ceiling lines and distant towers surge forward and grow 2.5x larger` | Обязательно указывать `18mm → 105mm` и `2.5x` — без цифр эффект получается слишком слабым. |
| 4 | **Eye-Locked Match Cut** | `Instant hard cut to a rainy neon city street at night. Both pupils remain at identical screen coordinates and head size. Cyan and magenta reflections, wet pavement, gentle camera drift` | Сажать в паузу. Работает идеально в любую контрастную локацию без потери липсинка. |
| 5 | **Invisible Foreground Wipe** | `A dark defocused vertical foreground pillar sweeps smoothly left-to-right across the entire lens (protecting the speaking face), concealing a seamless return to the original studio` | Идеальный плавный возврат в исходную студию к финальной фразе. |

### Группа B — Композитинг и раскладки (6–10) — самая надёжная группа
| № | Приём | Рабочая формулировка для промпта Muse 2 | Как сажать на таймлайн |
|---|---|---|---|
| 6 | **3D Text Behind Subject (Ротоскопинг)** | `Enormous bold white 3D letters reading exactly 'MUSE 2' scale 65% to 125% BEHIND the speaker's moving head and shoulders. Precise frame-by-frame silhouette occlusion. Fine amber rim light separates silhouette from typography` | 1–2 коротких слова. Работает даже когда герой шагает вперёд! |
| 7 | **50/50 Horizontal Split Screen** | `Two equal stacked rectangles with a razor-thin crisp white horizontal divider. Top half shows speaker front-facing; bottom half shows the exact same speaker from a 45-degree side angle beside an open laptop. Both speak in perfect simultaneous synchronization` | Обе половины реально держат синхронный липсинк к одной дорожке. |
| 8 | **Circular PiP + AI Editing B-Roll** | `Full-screen animated futuristic video-editing timeline with moving audio waveform, generation previews and speaker video thumbnails. Speaker continues talking inside a perfectly circular live inset at bottom right, 34% of screen width, thin white border` | Один из самых эффектных приёмов для экспертных и tech-рилсов. |
| 9 | **Volumetric Spotlight Vignette** | `Background falls into pure pitch black. A hard overhead theatrical spotlight creates a visible cone of luminous haze, sculpted cheekbones, bright eye catchlights and deep shadows` | Слова `visible cone of luminous haze` дают объёмный театральный луч вместо плоской темноты. |
| 10 | **Triple Triptych + Eased Expansion** | `Three equal horizontal cinema strips show synchronized left 3/4, frontal and right 3/4 views. At T smoothly expand the central strip vertically with eased motion, pushing outer strips offscreen to full frame` | Эффектная кульминация или переход в финал. |

### Группа C — Аналоговые и mixed-media эффекты (11–15)
| № | Приём | Рабочая формулировка для промпта Muse 2 | Как сажать на таймлайн |
|---|---|---|---|
| 11 | **35mm Film Grain + Halation** | `Authentic 35mm cinema film stock, organic moving silver grain, warm red-orange halation blooming around highlights, subtle gate weave and rounded vintage 16mm borders` | Дорогой кино-старт ролика. |
| 12 | **Explosive Chemical Film Burn Flash** | `During this silent 12-frame interval, a violent chemical emulsion burn erupts from the film edge. Bubbling scarlet blisters and molten orange-white patches consume 70–90% of the picture, peaking in blinding white-orange overexposure flash, then clearing sharply` | Строго в паузу (`12 frames = 0.50 s`). Без `bubbling scarlet blisters` и `70–90%` получается лишь мягкий блик. |
| 13 | **Paper Rip + Stop-Motion Collage** | `Rough kraft paper tears diagonally across the background, exposing layered magazine clippings, ripped white fibers, halftone dots, masking tape and hand-drawn white/yellow chalk arrows animating at stepped 8fps around the continuous 24fps live speaker cutout` | Лучше работает на спокойном портрете/ходьбе, не поверх быстрого бега по лестнице (чтобы лист бумаги не наехал на лицо). |
| 14 | **Aggressive Datamosh + RGB Split → Teal & Orange** | `During pause (0.33s) violently slice entire frame into horizontally displaced bars jumping 80 pixels left and right. Split red and cyan channels 24–36 pixels apart. Heavy blocky datamosh and jitter. Snap instantly into stable high-contrast teal shadows and warm orange skin grade` | Пиксельные пороги (`80px`, `24–36px`) и короткое окно в паузе пробивают жёсткий кибер-глитч. |
| 15 | **Retro Camcorder `● REC` Viewfinder** | `White viewfinder corner brackets, blinking red '● REC' top left, battery icon top right. Lower-right digital timecode advances every frame at 24fps from '00:00:11:22' to '00:00:14:23'` | Muse 2 реально тикает покадровый таймкод с верными секундами! |

### Группа D — Вирусные Reels-трюки (16–20)
| № | Приём | Рабочая формулировка для промпта Muse 2 | Как сажать на таймлайн |
|---|---|---|---|
| 16 | **Freeze Frame + White Sticker Cutout** | `At exact silence start, shutter flash captures speaker with closed lips and slight smile. HOLD ONE IDENTICAL STILL IMAGE for 12 frames. Zero facial movement or blinking. Cut entire silhouette into a glossy paper sticker with a thick continuous 15px pure white outline. Replace background with bold yellow-black halftone poster. Pop rigid sticker to 108% scale, tilt 4 degrees, hard drop shadow. Snap back to live footage before speech resumes` | **Критично:** ставить ТОЛЬКО в паузу тишины (`0.45–0.60 s`) с закрытым ртом! Во время речи модель игнорирует заморозку. |
| 17 | **Kinetic Pop-Up Typography (Кириллица)** | `Display one bold uppercase yellow-white title at a time below chin (never covering mouth), elastic scale pop (70%→115%→100%) synced to its exact spoken word: T1–T2 'MUSE 2', T3–T4 'ГОЛОС', T5–T6 'ФОТО'. Clear each title completely between cues. Preserve all intervening spoken words. Exact spelling only.` | Таймкоды слов обязаны совпадать с реальной дорожкой до 0.2 с — иначе модель проглотит слова! |
| 18 | **Color Snap → B&W Noir** | `Instant hard snap into dramatic high-contrast monochrome cinema noir with deep blacks, crisp silver eye catchlights and bold side lighting` | Сажать на смысловой акцент или в паузу. |
| 19 | **Push Slide Wipe + Instant Outfit Match Cut** | `A sharp vertical seam pushes the previous shot left, revealing full-color speaker in a stylish beige hoodie, identical pose, eye coordinates and uninterrupted lip movements` | Отличный вирусный приём смены образа без обрыва фразы. |
| 20 | **Speed Ramp Finale + Glowing Bokeh Swell** | `Warm golden bokeh orbs swell and glow behind speaker. Ramp background motion only until speech ends at T_end. Then ease speaker into graceful slow motion and confident smile` | Замедлять самого спикера **только после последнего слова**, иначе сломается синхрон голоса. |

---

## Часть 2. Живое движение героя и работа с реквизитом (8 проверенных приёмов)

1. **Steadicam Walk & Talk:** `28mm stabilized camera dollies backward at walking speed as speaker strides forward through a bright glass tech-office corridor, natural foot contact, weight transfer and alternating chest-level hand gestures.`
2. **Action Match Cut в фазе шага:** `Hard action match cut mid-stride during pause. Match the advancing foot, shoulder angle, hand position, scale and walking velocity exactly, seamlessly teleporting from glass office onto a sunny metropolitan street.`
3. **360° Orbital Tracking вокруг идущего героя:** `Fast smooth 360-degree gimbal orbit on rainy neon streets. Speaker follows the lens with coordinated turning steps, hips, torso and head, maintaining frontal eye contact and readable lips.`
4. **5-пальцевый реквизит (чашка, смартфон, ноутбук, стакан кофе):** всегда писать `natural wrists, exactly five fingers per hand, accurate grips, rigid undeformed props` — отлично держит чашку эспрессо, смартфон с текстом на экране (например `'MUSE 2'` + аудиоволна), печать двумя руками на ноутбуке в сплит-скрине и крафтовый стаканчик кофе на ходу.
5. **Hand-Swipe / Hand-Over-Lens Wipe (ладонь героя через объектив!):** `During silence, speaker sweeps open palm across the lens with 160px directional blur, physically wiping away the scene and revealing a new outfit/location.` **Важно:** длительность перекрытия линзы строго `≤ 0.30 s` внутри паузы, иначе подрежет первое слово следующей фразы. Работает даже с «пробоем четвёртой стены» — выходом ладони из круглого PiP-окошка наружу!
6. **Подъём по лестнице в полный рост:** `Bright architectural staircase with glass railings. Low-angle 24mm camera glides upward ahead of speaker climbing briskly, planting alternating feet on successive steps, gesturing naturally.`
7. **Салон движущегося автомобиля (пассажир):** `Moving premium car, speaker seated in the REAR passenger seat (never driving). Evening city lights streak past windows, teal and amber reflections travel across the cabin as speaker leans forward and gestures.`
8. **Low-Angle B&W Power Walk:** `High-contrast monochrome noir, low-angle camera tracking backward as speaker strides powerfully toward lens through architectural corridor with sharp diagonal light shafts.`

---

## Часть 3. Хардкорный кино-VFX (12 проверенных «невозможных» приёмов)

1. **Автономное отражение в зеркале + 3D-взрыв осколков:** `Speaker talks calmly beside a tall wall mirror; reflection independently turns head, smirks and winks. During pause mirror bursts outward into dozens of rotating beveled glass shards sweeping past lens (clear within 0.30s).`
2. **2–3 клона одного человека с физической передачей предмета:** `Three identical @Image1 faces in one continuous backward Steadicam shot. Main speaking clone walks forward carrying a luminous glass tablet and hands its far edge to a silent clone in a beige hoodie; both briefly grip opposite edges with visible fingertip pressure before release; third clone crosses in background.` (Обязательно указать `Only the main speaker talks; silent clones keep closed mouths`.)
3. **Складывающийся город под 90° (эффект «Начала»):** `Rapid 90-degree horizon roll onto broad boulevard. As speaker walks toward camera, the entire geometric district, asphalt, bridges and skyscrapers hinge upward 90 degrees into a vertical city wall overhead while translucent editing frames float beside him.`
4. **Огненный портал искр:** `A rotating amber spark ring opens behind speaker onto the original studio; camera retreats through the threshold as speaker steps through, tangential sparks curving downward under gravity into golden bokeh.`
5. **Пролёт камеры сквозь экран смартфона:** `Speaker holds smartphone showing miniature live view of himself inside a futuristic lab. During pause (0.30s) camera dives through screen center, glass reflections expand into luminous cyan-amber RGB pixels, emerging inside the lab.`
6. **3D-голограмма между ладонями:** `Rotating holographic cube of cyan and amber video tiles connected by luminous neural filaments floats between open palms. Speaker spreads hands apart and the cube unfolds into three volumetric floating video panels around shoulders with real colored reflections on skin and fingertips.`
7. **Непрерывная смена 3 сезонов + материализация пальто без склейки:** `One continuous tracking shot on open skyline terrace: bright summer sun and green trees → storm clouds and diagonal rain splashing on wet paving → swirling snow as a fitted dark wool overcoat seamlessly materializes over turtleneck with snow accumulating on shoulders.`
8. **50× гиперлапс мира за спиной 1× спикера:** `Rooftop panorama. Environment alone runs at 50x: clouds race overhead, daylight burns into orange-violet sunset then deep night with continuous headlight light ribbons below. Lighting on face physically transitions from daylight to dusk to neon while speaker walks and speaks strictly at 1x.`
9. **Мультивселенная 5 стилей на лету (без копирайтных названий!):**
   - Комикс: `Stylized graphic novel metropolis, bold ink contours, crosshatching, Ben-Day halftone dots, stepped 12fps body poses + 24fps lip sync + comic bubble 'MUSE 2!'`
   - 3D-мультфильм: `Polished 3D animated feature-film character, sculpted eyes, soft skin subsurface scattering, floating golden microphone and vintage camera above palm`
   - Киберпанк-аниме: `Hand-drawn 2D cyberpunk anime, angular cel shadows, rain on neon asphalt, speed lines, windblown coat`
   - Пластилин: `Handmade matte plasticine clay stop-motion at 12fps, tiny sculptor fingerprints, cardboard sets, expressive synchronized clay lips`
   - Возврат: `Reflective liquid chrome flows upward across body and face, melting back into 100% photoreal @Image1 studio.`
10. **Bullet-Time застывших брызг кофе вокруг 1× спикера:** `Speaker tosses steaming espresso cup upward. Liquid erupts into sculptural amber fan and hundreds of spherical droplets frozen absolutely motionless in 3D space. Camera orbits 90 degrees around frozen splash while speaker moves and talks normally at 1x and lightly touches one suspended droplet with index fingertip.`
11. **Живой огонь и синяя молния в двух ладонях:** `Hard cut to dark space, both open palms at chest level (five distinct fingers each). Real orange flames with rising embers curl above left palm; branching blue electrical arcs flicker above right palm. Authentic warm orange and cold blue dual lighting sculpts face and fabric.`
12. **Макропролёт сквозь зрачок глаза + Невесомость:** `Rapid 8-frame macro dive into iris, past radial fibers and through black pupil, emerging onto vast futuristic auditorium stage. Then gravity switches off: speaker's feet lift smoothly off floor, floating in mid-air while laptop, cinema camera, microphone and paper sheets drift and rotate independently around him.`
