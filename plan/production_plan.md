# Ellora Caves: Production Plan (approved; preview rendered, final pending)

Master audio: `ఎల్లోరా audio final.m4a`, 64.83 s, used untouched (stream-copied AAC, no edits, no level change).
Output: 1920x1080, 30 fps, H.264 High, yuv420p, total length exactly 64.83 s.
Shot list and exact times: `plan/shot_list.json` (23 shots, each image used once).

## Visual identity
- Grade: one shared warm documentary look on all 23 images: slight desaturation (-8%), soft highlight roll-off, gentle vignette, very light film grain. Upscaled 1672x941 to frame size with Lanczos plus mild sharpening.
- Palette: ivory #F4EDE0 text, antique gold #D4A955 accents and rules, charcoal #141210 at 70% for panels.
- Type: Cinzel (titles), Cormorant Garamond italic (subtitles), Montserrat (labels and numbers, letter-spaced), Noto Sans Telugu (captions). All fonts are open-licensed and stored in `fonts/`.
- Motion: one move per shot, with a maximum scale change of 4%. Mostly pans, tilts and trucks. Easing: ease-in-out (cubic). Motion is rendered per frame with sub-pixel resampling, so there is no zoompan jitter.
- Transitions: 0.5 s dissolve centred on each cut point; the cuts sit in the narration pauses. Paragraph changes use a 0.7 s dissolve. Fade from black 0 to 0.4 s; fade to black 64.45 to 64.83 s.

## Telugu captions (burned in, libass + HarfBuzz shaping, conjuncts verified)
Noto Sans Telugu, 50 px, ivory, 2 px dark outline, soft shadow, and a subtle bottom gradient band for legibility. Bottom-centre, at most 2 lines. Each caption fades in and out over 120 ms.

| # | Start | End | Text |
|---|---|---|---|
| 1 | 0.20 | 1.49 | ఒక కొండను చూస్తే… |
| 2 | 1.49 | 4.71 | అది కేవలం రాళ్లతో నిండిన పర్వతంలా కనిపిస్తుంది. |
| 3 | 4.71 | 6.80 | కానీ అదే కొండను చెక్కి… |
| 4 | 6.80 | 9.78 | భారీ దేవాలయాలు, అద్భుతమైన శిల్పాలు, |
| 5 | 9.78 | 12.27 | ఎన్నో అంతస్తుల నిర్మాణాలు సృష్టిస్తే? |
| 6 | 12.27 | 15.08 | అలాంటి అద్భుతమే మహారాష్ట్రలోని ఎల్లోరా గుహలు! |
| 7 | 15.08 | 19.01 | దాదాపు 1,500 సంవత్సరాల చరిత్ర కలిగిన ఈ నిర్మాణాలు |
| 8 | 19.01 | 22.94 | క్రీ.శ. 6వ శతాబ్దం నుంచి 12వ శతాబ్దం వరకు / వివిధ దశల్లో రూపుదిద్దుకున్నాయి. |
| 9 | 22.94 | 24.51 | ఇక్కడ మొత్తం 34 గుహలు ఉన్నాయి. |
| 10 | 24.51 | 26.42 | వాటిలో బౌద్ధమతానికి చెందినవి 12, |
| 11 | 26.42 | 28.55 | హిందూ మతానికి చెందినవి 17, |
| 12 | 28.55 | 31.29 | జైన మతానికి చెందినవి 5. |
| 13 | 31.29 | 35.40 | కానీ వీటన్నింటిలో ప్రపంచాన్ని ఆశ్చర్యపరిచే అద్భుతం… |
| 14 | 35.40 | 36.56 | కైలాస దేవాలయం! |
| 15 | 36.56 | 41.01 | 16వ గుహలో ఉన్న ఈ దేవాలయాన్ని ఒకే భారీ రాతి కొండను / పై నుంచి కిందకు చెక్కుతూ నిర్మించారు. |
| 16 | 41.01 | 43.40 | ఇందులో శివపార్వతుల శిల్పాలు, |
| 17 | 43.40 | 45.50 | ఏనుగుల విగ్రహాలు, |
| 18 | 45.50 | 48.70 | రామాయణ మహాభారత ఘట్టాలు అద్భుతంగా కనిపిస్తాయి. |
| 19 | 48.70 | 53.81 | 1983లో యునెస్కో ప్రపంచ వారసత్వ ప్రదేశంగా గుర్తించిన ఎల్లోరా… |
| 20 | 53.81 | 57.10 | భారతీయ శిల్పకళా వైభవానికి చిరస్థాయిగా నిలిచిపోయింది. |
| 21 | 57.10 | 59.06 | రాళ్లలో ప్రాణం పోసి… (bold, gold tint) |
| 22 | 59.06 | 63.61 | చరిత్రను చెక్కిన మన పూర్వీకుల అద్భుత ప్రతిభకు / నిలువెత్తు సాక్ష్యం… (bold, gold tint) |
| 23 | 63.61 | 64.70 | ఎల్లోరా గుహలు! (bold, gold tint) |

## English motion graphics
1. **Main title, 12.50 to 15.00 (P2):** a gold rule draws out from the centre (0.4 s). "ELLORA CAVES" in Cinzel, 120 px, fades in while its letter spacing tightens from 40 to 12. "Maharashtra · India" in Cormorant italic slides up 12 px. Exit: 0.4 s fade.
2. **Years counter, 15.30 to 18.80 (P3):** upper-left panel. "~1,500" counts up in Montserrat Light, 96 px, with "YEARS OF HISTORY" small caps underneath.
3. **Timeline, 19.10 to 22.80 (P3):** a thin gold line draws left to right across the upper third. The node "6th CENTURY CE" appears with the word "6వ శతాబ్దం" and "12th CENTURY CE" with "12వ శతాబ్దం". Small tick marks appear at each century.
4. **Cave infographic, 22.94 to 31.10 (P4):** upper-right panel.
   - "34" counts 0 to 34 (0.8 s) with "CAVES" underneath.
   - Then three rows appear exactly on the spoken numbers: 12 BUDDHIST at 24.51, 17 HINDU at 26.42 and 5 JAIN at 28.55. Each counts up, and the active row is gold while the others dim.
   - A segmented proportion bar (12 / 17 / 5) fills along with the rows.
5. **Kailasa reveal, 35.40 to 36.50 (P5):** "KAILASA TEMPLE" in Cinzel, 110 px, appears with a quick light-sweep, centred.
6. **Cave 16 card, 36.80 to 40.80 (P6):** lower-left. "CAVE 16" in gold with "Carved from a single rock" in italic. At 39.50 a thin vertical arrow draws downward, labelled "TOP → BOTTOM".
7. **Subject labels (P7):** small lower-left lower-thirds with a gold tick: "Shiva & Parvati", "Elephant Sculptures", "Ramayana", "Mahabharata". Each fades in 0.2 s after its cut.
8. **UNESCO card, 49.00 to 53.60 (P8):** centred upper third. "UNESCO WORLD HERITAGE SITE" in letter-spaced Montserrat, a gold rule, and "1983" in Cinzel, 100 px, counting 1900 to 1983. Text only, no logo.
9. **End title, 63.61 to 64.83 (P9):** "ELLORA CAVES" in gold Cinzel over the sunset, fading to black with the picture.

Some images (02, 05, 08, 19) are illustrated reconstructions of the carving process. A small optional label, "Artistic reconstruction", can be added on these if desired.

## Sync confidence
The boundaries at 4.71, 6.80, 9.78, 12.27, 15.08, 19.01, 22.94, 24.51, 26.42, 28.55, 31.29, 36.56, 41.01, 43.40, 45.50, 48.70, 53.81, 57.10, 59.06, 61.18 and 63.61 are measured pauses in the narration.
The three estimated cuts were checked against the waveform (10 ms energy and consonant markers) and moved onto real word gaps:
- 35.40 → **35.28**: gap 35.23–35.32 between "అద్భుతం…" and "కైలాస".
- 39.50 → **39.62**: gap 39.56–39.68 before "పై నుంచి". Syllable timing from the "ఒకే" gap at 38.61 also lands here.
- 47.00 → **46.95**: gap 46.93–46.97 after "మహాభారత". The double-consonant closure in "ఘట్టాలు" at 47.4 confirms it.

Caption correction: the "s/ś" sounds of "క్రీస్తు శకం" occur at 18.22 and 18.44, before the 19.01 pause, so "క్రీ.శ." ends caption 7. `plan/captions.json` is generated from `script.txt` and checked to reproduce it character for character.

Graphics refinement after the test stills: the information graphics sit on frosted panels (blurred, darkened backdrop with a gold hairline). All English type has a soft dark halo. Caption letter-spacing is 0, which libass needs to keep Telugu shaping intact.

Render: `python3 render/build.py --scale 0.5 --out output/ellora_preview_540p.mp4` (preview) and `--scale 1.0 --final` (master). The narration is stream-copied, and its MD5 matches the original.
