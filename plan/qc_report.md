# Quality-control report: output/ellora_caves_cinematic_documentary.mp4

| Check | Result |
|---|---|
| Video | H.264 High@4.1, 1920×1080, yuv420p, 30 fps, 1945 frames, 64.833 s, about 10.1 Mbps |
| Audio | AAC-LC, 44.1 kHz stereo, 193 kbps, 64.830 s |
| Narration unchanged | Audio stream MD5 `650e9c0be8a29f9a499fa6f7028f259b`, identical to the original file |
| Duration | Video 64.833 s (1945 frames) vs narration 64.830 s: matches within one frame |
| Plays correctly | A full decode with ffmpeg completed with no errors |
| Loudness | −12.0 LUFS integrated, LRA 2.1 LU. The peak of 0.0 dBFS is the source's own; 6 of 5.7 million samples touch full scale. Nothing was added, since the audio was not processed. |
| Images | All 23 used exactly once, in plan order (checked against frames taken from the video) |
| Sync | 22 of 22 picture changes are centred in narration pauses, with silence 22–40 dB below speech |
| Transitions | No hard cuts: the largest single-frame change is 1.55× its local average. Opens from black and ends on black. |
| Telugu text | None. A frame every 2 s was checked across the whole video, and the renderer has an assertion that refuses Telugu characters |
| Title cards | ELLORA CAVES / MAHARASHTRA, INDIA · 6TH – 12TH CENTURY CE · 34 CAVES / 12 BUDDHIST / 17 HINDU / 5 JAIN · KAILASA TEMPLE · CAVE 16 / CARVED FROM A SINGLE ROCK · UNESCO WORLD HERITAGE SITE / 1983. All checked in the final file. |
