# Ellora Caves: Final Production Script

**Deliverable:** `output/ellora_caves_cinematic_documentary.mp4`. 1920×1080, 16:9, 30 fps, H.264 High@4.1, about 10 Mbps. The audio is AAC-LC, 44.1 kHz stereo, 193 kbps.
**Master timeline:** `ఎల్లోరా audio final.m4a`, 64.83 s. It is stream-copied into the MP4 unchanged (MD5 identical): nothing is cut, sped up, rearranged or re-encoded.
**On-screen text:** English only. No Telugu captions or overlays; the renderer refuses to draw any Telugu character.
**Rebuild:** `python3 render/build.py --scale 1.0 --final --out output/ellora_caves_cinematic_documentary.mp4`

Supporting files:
- `plan/shot_list.json`: the 23 shots and their times.
- `plan/audio_timing.json`: the measured pauses in the narration.
- `plan/narration_phrases.json`: the narration phrase timings. It is used only for sync and is never displayed.
- `fonts/`: the open-licensed fonts, with their OFL licence files.
- `plan/qc_report.md`: the quality-control results.

## Shots (each image used once; every change centred in a narration pause)
| # | Image | Subject | Para | Start | End | Camera | Graphics |
|---|---|---|---|---|---|---|---|
| 1 | 16 | Hillside with cave facades, sunrise | P1 | 0.00 | 4.71 | pan right | fade from black; dust in the light |
| 2 | 02 | Artisans chiselling the rock | P1 | 4.71 | 6.80 | push-in | Artistic Reconstruction |
| 3 | 01 | Pillared Buddhist hall | P1 | 6.80 | 9.78 | pan left | dust in the light |
| 4 | 20 | Multi-storey cave facades | P1 | 9.78 | 12.27 | push-in | |
| 5 | 17 | Aerial of the Ellora complex | P2 | 12.27 | 15.08 | pan | **ELLORA CAVES / MAHARASHTRA, INDIA**; light transition in |
| 6 | 07 | Kailasa from above | P3 | 15.08 | 19.01 | push-in | NEARLY 1,500 YEARS OF HISTORY (counter) |
| 7 | 19 | Raw rock → finished temple | P3 | 19.01 | 22.94 | pan | **6TH – 12TH CENTURY CE** timeline; Artistic Reconstruction |
| 8 | 23 | Buddhist, Hindu and Jain shrines | P4 | 22.94 | 24.51 | push-in | **34 CAVES** count-up |
| 9 | 03 | Buddhist chaitya hall | P4 | 24.51 | 26.42 | pan | **12 BUDDHIST** |
| 10 | 15 | Hindu shrine, linga, Ganesha | P4 | 26.42 | 28.55 | push-in | **17 HINDU** |
| 11 | 12 | Jain hall, Tirthankara | P4 | 28.55 | 31.29 | pan | **5 JAIN**; proportion bar complete |
| 12 | 18 | Kailasa facade with elephants | P5 | 31.29 | 35.28 | push-in | light transition in |
| 13 | 14 | Grand aerial of Kailasa | P5 | 35.28 | 36.56 | pan | **KAILASA TEMPLE** reveal with light sweep |
| 14 | 22 | Monolith in its rock pit | P6 | 36.56 | 39.62 | push-in | **CAVE 16 / Carved from a single rock** |
| 15 | 08 | Carving from the top down | P6 | 39.62 | 41.01 | vertical pan downward | CARVED TOP TO BOTTOM arrow; Artistic Reconstruction |
| 16 | 10 | Shiva and Parvati relief | P7 | 41.01 | 43.40 | push-in | SHIVA & PARVATI |
| 17 | 04 | Elephant sculptures | P7 | 43.40 | 45.50 | pan | ELEPHANT SCULPTURES |
| 18 | 09 | Ramayana relief | P7 | 45.50 | 46.95 | push-in | RAMAYANA |
| 19 | 11 | Mahabharata relief | P7 | 46.95 | 48.70 | pan | MAHABHARATA |
| 20 | 21 | Kailasa with visitors | P8 | 48.70 | 53.81 | push-in | **UNESCO WORLD HERITAGE SITE / 1983**; light transition in |
| 21 | 13 | Kailasa framed by pillars | P8 | 53.81 | 57.10 | pan | |
| 22 | 05 | Master sculptors at sunset | P9 | 57.10 | 61.18 | push-in | Artistic Reconstruction; dust; light transition in |
| 23 | 06 | Kailasa at sunset | P9 | 61.18 | 64.83 | pan | ELLORA CAVES end title; fade to black 64.40–64.83 |

## Transitions
- Eased crossfade dissolves centred on each pause: 0.6 s within a paragraph and 0.8 s between paragraphs.
- 1.1 s at the four major scene changes (12.27, 31.29, 48.70, 57.10), each with a soft warm light bloom that peaks at +20%. It swells and recedes over about 1 s, with no flashes.
- Fade from black at the start; fade to black at the end.

## Camera and look
- Push-ins and sideways pans alternate from shot to shot. Pans travel at constant scale. A push-in changes scale by at most 4%.
- Each frame is resampled once, in a way that keeps the image's proportions. There is no stretching.
- Shared warm documentary grade: −14% saturation, highlight roll-off, vignette and fine film grain.
- Slow golden dust motes on the sunlit interior and sunset shots.

## Typography
- Fonts: Cinzel (titles), Cormorant Garamond italic, and Montserrat (labels and numbers).
- Colours: ivory, gold and bronze.
- Information graphics sit on frosted panels with gold hairlines.

## Sync method
The pauses were measured from the narration's waveform in 10 ms steps, with stop-consonant and fricative markers used to place word boundaries. Three cut points that first fell between pauses were moved onto real gaps: 35.28 (before "కైలాస"), 39.62 (before "పై నుంచి") and 46.95 (after "మహాభారత").
