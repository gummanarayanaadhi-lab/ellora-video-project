#!/usr/bin/env python3
"""Ellora Caves cinematic documentary renderer.

Renders the 23-shot plan in plan/shot_list.json over the untouched Telugu
narration. Every frame (camera move, grade, dissolves, light blooms, dust,
English motion graphics) is drawn here and piped to ffmpeg for H.264
encoding; the original AAC narration is stream-copied bit-for-bit.
No Telugu text is ever drawn on screen (enforced by an assertion).

  python3 render/build.py --scale 1.0 --final --out output/ellora_caves_cinematic_documentary.mp4
  python3 render/build.py --scale 0.5 --out output/preview.mp4
  python3 render/build.py --scale 1.0 --stills 13.8,24.0 --stills-dir /tmp/x
"""
import argparse, json, math, os, subprocess, sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "fonts")
AUDIO = os.path.join(ROOT, "ఎల్లోరా audio final.m4a")
FPS = 30
DURATION = 64.83
BASE_W, BASE_H = 1920, 1080

IVORY = (244, 237, 224)
GOLD = (212, 169, 85)
GOLD_LIGHT = (236, 206, 140)
# major historical scene changes: longer dissolve plus a soft warm light bloom
MAJOR = (12.27, 31.29, 48.70, 57.10)
ATMOS = {"16", "01", "03", "15", "12", "05", "06"}  # shots with drifting dust in the light
BRONZE = (176, 128, 74)
BRONZE_LIGHT = (205, 158, 104)
REPRO = {"Ellora_Caves_02.png", "Ellora_Caves_05.png", "Ellora_Caves_08.png", "Ellora_Caves_19.png"}

# ---------------------------------------------------------------- shot motion
# window: (cx, cy, zoom, rotation_deg) at start -> end. zoom 1.0 = whole image.
MOTION = {
    # pan  = sideways travel at constant scale (no zoom); push = 1.00 -> 1.04 max
    "16": ((0.46, 0.50, 1.08, 0), (0.54, 0.50, 1.08, 0)),   # pan right along the hill
    "02": ((0.50, 0.50, 1.00, 0), (0.40, 0.52, 1.04, 0)),   # push toward the chisel
    "01": ((0.54, 0.50, 1.08, 0), (0.46, 0.50, 1.08, 0)),   # pan left toward the Buddha
    "20": ((0.50, 0.50, 1.00, 0), (0.56, 0.50, 1.04, 0)),   # push toward the tall facades
    "17": ((0.46, 0.50, 1.08, 0), (0.54, 0.50, 1.08, 0)),   # pan across the complex
    "07": ((0.50, 0.50, 1.00, 0), (0.50, 0.50, 1.04, 0)),   # push into the rock pit
    "19": ((0.46, 0.50, 1.08, 0), (0.54, 0.50, 1.08, 0)),   # pan through the stages
    "23": ((0.50, 0.50, 1.00, 0), (0.50, 0.52, 1.035, 0)),  # push on the three shrines
    "03": ((0.47, 0.50, 1.08, 0), (0.53, 0.50, 1.08, 0)),   # pan in the chaitya hall
    "15": ((0.50, 0.50, 1.00, 0), (0.50, 0.53, 1.035, 0)),  # push to the linga
    "12": ((0.53, 0.50, 1.08, 0), (0.47, 0.50, 1.08, 0)),   # pan in the Jain hall
    "18": ((0.50, 0.50, 1.00, 0), (0.56, 0.54, 1.04, 0)),   # push toward the entrance
    "14": ((0.48, 0.50, 1.08, 0), (0.52, 0.50, 1.08, 0)),   # pan, Kailasa reveal
    "22": ((0.50, 0.50, 1.00, 0), (0.50, 0.50, 1.04, 0)),   # push on the monolith
    "08": ((0.52, 0.46, 1.08, 0), (0.52, 0.54, 1.08, 0)),   # vertical pan: top to bottom
    "10": ((0.50, 0.50, 1.00, 0), (0.52, 0.42, 1.035, 0)),  # push to the faces
    "04": ((0.46, 0.50, 1.08, 0), (0.54, 0.50, 1.08, 0)),   # pan along the elephants
    "09": ((0.50, 0.50, 1.00, 0), (0.44, 0.46, 1.04, 0)),   # push toward Rama
    "11": ((0.46, 0.50, 1.08, 0), (0.54, 0.50, 1.08, 0)),   # pan with the horses
    "21": ((0.50, 0.50, 1.00, 0), (0.50, 0.52, 1.04, 0)),   # push on the courtyard
    "13": ((0.47, 0.50, 1.08, 0), (0.53, 0.50, 1.08, 0)),   # pan through the pillars
    "05": ((0.50, 0.50, 1.00, 0), (0.60, 0.48, 1.04, 0)),   # push toward the temple
    "06": ((0.47, 0.50, 1.08, 0), (0.53, 0.50, 1.08, 0)),   # pan, closing sunset
}


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def smooth(x):  # smoothstep
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_io(x):
    x = clamp(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def camera(x):
    """Camera travel: mostly linear with soft acceleration at both ends."""
    x = clamp(x)
    return 0.55 * x + 0.45 * ease_io(x)


def ramp(t, t0, t1):
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return clamp((t - t0) / (t1 - t0))


def fade_window(t, a0, a1, b0, b1):
    """0 before a0, rises to 1 at a1, holds, falls from b0 to 0 at b1 (eased)."""
    return smooth(ramp(t, a0, a1)) * (1 - smooth(ramp(t, b0, b1)))


# ---------------------------------------------------------------- timeline
def load_plan():
    with open(os.path.join(ROOT, "plan", "shot_list.json"), encoding="utf-8") as f:
        plan = json.load(f)
    shots = plan["shots"]
    for i, s in enumerate(shots):
        s["key"] = s["img"][13:15]
        # dissolve lengths at each boundary: 0.7 s between paragraphs, else 0.5 s
        if i == 0:
            s["xin"] = 0.0
        elif s["start"] in MAJOR:
            s["xin"] = 1.1
        elif shots[i - 1]["para"] != s["para"]:
            s["xin"] = 0.8
        else:
            s["xin"] = 0.6
    for i, s in enumerate(shots):
        s["xout"] = shots[i + 1]["xin"] if i + 1 < len(shots) else 0.0
        s["vis0"] = s["start"] - s["xin"] / 2
        s["vis1"] = s["end"] + s["xout"] / 2
    return shots


def shot_weights(shots, t):
    """List of (shot, weight) visible at t. Weights of the incoming shot follow
    an eased dissolve centred on the boundary."""
    out = []
    for s in shots:
        if s["vis0"] <= t <= s["vis1"]:
            w = 1.0
            if s["xin"] > 0:
                w *= smooth(ramp(t, s["start"] - s["xin"] / 2, s["start"] + s["xin"] / 2))
            if s["xout"] > 0:
                w *= 1 - smooth(ramp(t, s["end"] - s["xout"] / 2, s["end"] + s["xout"] / 2))
            if w > 0:
                out.append((s, w))
    return out


# ---------------------------------------------------------------- imaging
class Renderer:
    def __init__(self, scale, grain=True):
        self.k = scale
        self.W = int(round(BASE_W * scale / 2)) * 2
        self.H = int(round(BASE_H * scale / 2)) * 2
        self.grain = grain
        self.shots = load_plan()
        self.src = {}
        self._fonts = {}
        self._build_masks()

    # fonts -----------------------------------------------------------
    def font(self, name, size, wght=None):
        key = (name, size, wght)
        if key not in self._fonts:
            f = ImageFont.truetype(os.path.join(FONTS, name), max(6, int(round(size * self.k))),
                                   layout_engine=ImageFont.Layout.RAQM)
            if wght is not None:
                try:
                    f.set_variation_by_axes([wght])
                except Exception:
                    pass
            self._fonts[key] = f
        return self._fonts[key]

    def cinzel(self, size, w=600):
        return self.font("Cinzel[wght].ttf", size, w)

    def mont(self, size, w=500):
        return self.font("Montserrat[wght].ttf", size, w)

    def corm_i(self, size, w=500):
        return self.font("CormorantGaramond-Italic[wght].ttf", size, w)

    # source images ----------------------------------------------------
    def source(self, key):
        if key in self.src:
            return self.src[key]
        im = Image.open(os.path.join(ROOT, f"Ellora_Caves_{key}.png")).convert("RGB")
        a = np.asarray(im).astype(np.float32) / 255.0
        a = grade(a)
        im = Image.fromarray((a * 255 + 0.5).clip(0, 255).astype(np.uint8))
        # one high-quality Lanczos resample to working size (8% headroom), then
        # a gentle unsharp mask to restore micro-contrast lost in upscaling.
        tw = int(round(self.W * 1.08))
        th = int(round(tw * im.height / im.width))
        im = im.resize((tw, th), Image.LANCZOS)
        im = im.filter(ImageFilter.UnsharpMask(radius=1.4 * max(self.k, 0.5), percent=45, threshold=2))
        self.src[key] = im
        return im

    def shot_frame(self, s, t):
        im = self.source(s["key"])
        (cx0, cy0, z0, r0), (cx1, cy1, z1, r1) = MOTION[s["key"]]
        p = camera(ramp(t, s["vis0"], s["vis1"]))
        cx, cy = cx0 + (cx1 - cx0) * p, cy0 + (cy1 - cy0) * p
        z, rot = z0 + (z1 - z0) * p, r0 + (r1 - r0) * p
        sw, sh = im.size
        win_w = sw / z
        win_h = win_w * self.H / self.W
        if win_h > sh:  # keep 16:9 window inside the source
            win_h = sh
            win_w = win_h * self.W / self.H
        # rotation needs a little extra margin
        th = math.radians(rot)
        mx = (abs(math.cos(th)) * win_w + abs(math.sin(th)) * win_h) / 2
        my = (abs(math.sin(th)) * win_w + abs(math.cos(th)) * win_h) / 2
        px = clamp(cx * sw, mx, sw - mx)
        py = clamp(cy * sh, my, sh - my)
        sc = win_w / self.W
        c, sn = math.cos(th) * sc, math.sin(th) * sc
        # output (u,v) -> source (x,y)
        a = c; b = -sn; d = sn; e = c
        cxo, cyo = self.W / 2, self.H / 2
        coeffs = (a, b, px - a * cxo - b * cyo, d, e, py - d * cxo - e * cyo)
        return im.transform((self.W, self.H), Image.AFFINE, coeffs, resample=Image.BICUBIC)

    def _build_masks(self):
        W, H = self.W, self.H
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        nx, ny = (x - W / 2) / (W / 2), (y - H / 2) / (H / 2)
        r = np.sqrt(nx ** 2 * 0.85 + ny ** 2 * 1.0)
        vig = 1 - 0.26 * np.clip(r - 0.35, 0, None) ** 1.6
        # gentle bottom weight for a cinematic frame
        band = 1 - 0.16 * np.clip((y / H - 0.80) / 0.20, 0, 1) ** 1.4
        self.vignette = (vig * band)[..., None].astype(np.float32)
        yy = y / H
        self.top_grad = np.clip(1 - yy / 0.50, 0, 1) ** 1.25  # used with an opacity
        self.left_grad = np.clip(1 - x / (W * 0.5), 0, 1) ** 1.3 * np.clip(1 - yy / 0.45, 0, 1) ** 1.2
        cxr = (x - W / 2) / (W * 0.36)
        cyr = (y - H * 0.45) / (H * 0.22)
        self.center_glow = np.exp(-(cxr ** 2 + cyr ** 2) * 1.2)
        cyr2 = (y - H * 0.25) / (H * 0.2)
        self.upper_glow = np.exp(-(cxr ** 2 + cyr2 ** 2) * 1.2)

    # frame ------------------------------------------------------------
    def frame(self, n):
        t = n / FPS
        acc = None
        for s, w in shot_weights(self.shots, t):
            f = np.asarray(self.shot_frame(s, t)).astype(np.float32)
            acc = f * w if acc is None else acc + f * w
        if acc is None:
            acc = np.zeros((self.H, self.W, 3), np.float32)
        # darken behind graphics
        dark = np.zeros((self.H, self.W), np.float32)
        for mask, op in self.darkeners(t):
            if op > 0:
                dark = np.maximum(dark, getattr(self, mask) * op)
        acc = self.atmosphere(acc, t)
        acc = acc * (self.vignette * (1 - dark[..., None]))
        acc = self.light_bloom(acc, t)
        # fade from / to black
        acc *= smooth(ramp(t, 0.0, 0.6)) * (1 - smooth(ramp(t, 64.40, 64.83)))
        if self.grain:
            rng = np.random.default_rng(n)
            g = rng.normal(0, 1.3, (self.H // 2, self.W // 2)).astype(np.float32)
            g = np.repeat(np.repeat(g, 2, 0), 2, 1)[: self.H, : self.W]
            acc += g[..., None]
        img = Image.fromarray(acc.clip(0, 255).astype(np.uint8))
        ov = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        for box, pa in self.panels(t):
            if pa <= 0.003:
                continue
            x0, y0, x1, y1 = [int(round(self.P(v))) for v in box]
            reg = img.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(self.P(16)))
            reg = Image.fromarray((np.asarray(reg).astype(np.float32) * 0.42 + np.array([10, 8, 6]) * 0.58 * 0.0)
                                  .clip(0, 255).astype(np.uint8))
            m = Image.new("L", reg.size, 0)
            ImageDraw.Draw(m).rounded_rectangle([0, 0, reg.width - 1, reg.height - 1], radius=int(self.P(10)),
                                                fill=int(255 * clamp(pa)))
            img.paste(reg, (x0, y0), m)
            ImageDraw.Draw(ov).rounded_rectangle([x0, y0, x1 - 1, y1 - 1], radius=int(self.P(10)),
                                                 outline=GOLD + (int(150 * clamp(pa)),),
                                                 width=max(1, int(round(self.P(1.5)))))
        img = img.convert("RGBA")
        self.graphics(ov, t)
        img.alpha_composite(ov)
        fade = (1 - smooth(ramp(t, 64.40, 64.83)))
        out = img.convert("RGB")
        if fade < 1:
            out = Image.fromarray((np.asarray(out).astype(np.float32) * fade).astype(np.uint8))
        return out

    # ------------------------------------------------------------ atmosphere
    def _sprite(self, r):
        r = max(1, int(round(r)))
        yy, xx = np.mgrid[-2 * r:2 * r + 1, -2 * r:2 * r + 1].astype(np.float32)
        return np.exp(-(xx ** 2 + yy ** 2) / (2 * (r * 0.6) ** 2))

    def atmosphere(self, acc, t):
        """Slow golden dust motes drifting through the light (selected shots)."""
        for s, w in shot_weights(self.shots, t):
            if s["key"] not in ATMOS or w <= 0.01:
                continue
            rng = np.random.default_rng(int(s["key"]) * 7919)
            n = 46
            x0 = rng.uniform(0, 1, n); y0 = rng.uniform(0, 1, n)
            vx = rng.uniform(0.004, 0.012, n); vy = rng.uniform(-0.012, -0.003, n)
            ph = rng.uniform(0, 6.28, n); rad = rng.uniform(1.5, 4.5, n)
            br = rng.uniform(0.25, 0.75, n)
            tt = t - s["vis0"]
            for i in range(n):
                x = ((x0[i] + vx[i] * tt + 0.006 * math.sin(tt * 0.9 + ph[i])) % 1.0) * self.W
                y = ((y0[i] + vy[i] * tt) % 1.0) * self.H
                tw = 0.6 + 0.4 * math.sin(tt * 1.7 + ph[i] * 3)
                spr = self._sprite(rad[i] * self.k * 1.6)
                h = spr.shape[0] // 2
                xi, yi = int(x), int(y)
                ya, yb = max(0, yi - h), min(self.H, yi + h + 1)
                xa, xb = max(0, xi - h), min(self.W, xi + h + 1)
                if ya >= yb or xa >= xb:
                    continue
                sp = spr[ya - yi + h:yb - yi + h, xa - xi + h:xb - xi + h]
                acc[ya:yb, xa:xb] += sp[..., None] * np.array([255, 226, 170], np.float32) * (0.32 * br[i] * tw * w)
        return acc

    def light_bloom(self, acc, t):
        """Soft warm light that swells and recedes across major scene changes."""
        g = 0.0
        for b in MAJOR:
            g = max(g, math.exp(-((t - b) / 0.38) ** 2))
        if g < 0.01:
            return acc
        if not hasattr(self, "_bloom"):
            H, W = self.H, self.W
            y, x = np.mgrid[0:H, 0:W].astype(np.float32)
            d = ((x - W * 0.30) / (W * 0.55)) ** 2 + ((y - H * 0.28) / (H * 0.65)) ** 2
            self._bloom = (np.exp(-d * 1.6)[..., None] * np.array([1.0, 0.80, 0.52], np.float32)).astype(np.float32)
        m = self._bloom * (0.20 * g)
        return 255 - (255 - acc.clip(0, 255)) * (1 - m)

    # -------------------------------------------------------------- graphics
    def panels(self, t):
        out = [
            ((78, 96, 600, 368), fade_window(t, 15.25, 15.75, 18.55, 18.95)),
            ((340, 118, 1580, 314), fade_window(t, 19.0, 19.35, 22.55, 22.95)),
            ((420, 84, 1560, 312), fade_window(t, 22.95, 23.3, 30.85, 31.35)),
            ((520, 88, 1400, 368), fade_window(t, 48.95, 49.4, 53.3, 53.7)),
            ((84, 816, 640, 974), fade_window(t, 36.85, 37.35, 39.25, 39.6)),
            ((1500, 184, 1748, 272), fade_window(t, 39.68, 39.9, 40.6, 41.0)),
        ]
        f = self.mont(24, 600)
        for t0, t1, lab in self.LABELS:
            w = (f.getlength(lab) / self.k) + 7 * (len(lab) - 1)
            out.append(((84, 900, 168 + w + 36, 966), fade_window(t, t0 + 0.2, t0 + 0.55, t1 - 0.3, t1 + 0.05)))
        return out

    def darkeners(self, t):
        return [
            ("center_glow", 0.55 * fade_window(t, 12.35, 12.9, 14.6, 15.1)),
            ("left_grad", 0.30 * fade_window(t, 15.2, 15.7, 18.6, 19.0)),
            ("top_grad", 0.35 * max(fade_window(t, 19.0, 19.4, 22.55, 22.95),
                                     fade_window(t, 22.95, 23.3, 30.9, 31.35),
                                     fade_window(t, 48.9, 49.35, 53.3, 53.75))),
            ("upper_glow", 0.52 * fade_window(t, 35.2, 35.5, 36.35, 36.75)),
            ("center_glow", 0.38 * fade_window(t, 63.55, 64.0, 64.6, 64.83)),
        ]

    def P(self, v):  # base-1080p coordinate -> output pixels
        return v * self.k

    def text(self, layer, xy, s, font, fill, tracking=0, anchor="m", alpha=1.0, shadow=True):
        """Draw tracked text. xy is (x, baseline) in base coords; anchor l/m/r."""
        assert not any("\u0c00" <= ch <= "\u0c7f" for ch in s), "Telugu text is not allowed on screen"
        if alpha <= 0.003:
            return
        d = ImageDraw.Draw(layer)
        tr = self.P(tracking)
        widths = [font.getlength(ch) for ch in s]
        total = sum(widths) + tr * (len(s) - 1)
        x = self.P(xy[0])
        if anchor == "m":
            x -= total / 2
        elif anchor == "r":
            x -= total
        y = self.P(xy[1])
        a = int(255 * clamp(alpha))
        if shadow:
            sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
            sd = ImageDraw.Draw(sh)
            xx = x
            for ch, wd in zip(s, widths):
                sd.text((xx, y + self.P(2)), ch, font=font, fill=(8, 6, 4, int(a * 0.8)), anchor="ls")
                xx += wd + tr
            box = (int(x - 20), int(y - font.size * 1.3), int(x + total + 20), int(y + font.size * 0.5))
            box = (max(0, box[0]), max(0, box[1]), min(layer.width, box[2]), min(layer.height, box[3]))
            if box[2] > box[0] and box[3] > box[1]:
                reg = sh.crop(box)
                halo = reg.filter(ImageFilter.GaussianBlur(self.P(9)))
                layer.alpha_composite(halo, (box[0], box[1]))
                layer.alpha_composite(halo, (box[0], box[1]))
                layer.alpha_composite(reg.filter(ImageFilter.GaussianBlur(self.P(2.5))), (box[0], box[1]))
        xx = x
        for ch, wd in zip(s, widths):
            d.text((xx, y), ch, font=font, fill=fill[:3] + (a,), anchor="ls")
            xx += wd + tr
        return x, total

    def line(self, layer, x0, y0, x1, y1, fill, width, alpha):
        if alpha <= 0.003:
            return
        d = ImageDraw.Draw(layer)
        d.line([(self.P(x0), self.P(y0)), (self.P(x1), self.P(y1))],
               fill=fill[:3] + (int(255 * clamp(alpha)),), width=max(1, int(round(self.P(width)))))

    def dot(self, layer, x, y, r, fill, alpha):
        if alpha <= 0.003:
            return
        d = ImageDraw.Draw(layer)
        R = self.P(r)
        d.ellipse([self.P(x) - R, self.P(y) - R, self.P(x) + R, self.P(y) + R],
                  fill=fill[:3] + (int(255 * clamp(alpha)),))

    def graphics(self, ov, t):
        self.g_main_title(ov, t)
        self.g_years(ov, t)
        self.g_timeline(ov, t)
        self.g_caves(ov, t)
        self.g_kailasa(ov, t)
        self.g_cave16(ov, t)
        self.g_labels(ov, t)
        self.g_unesco(ov, t)
        self.g_end(ov, t)
        self.g_repro(ov, t)

    # P2 main title ----------------------------------------------------
    def g_main_title(self, ov, t):
        a = fade_window(t, 12.55, 13.25, 14.55, 15.05)
        if a <= 0:
            return
        p = ease_out(ramp(t, 12.55, 13.6))
        rule = ease_out(ramp(t, 12.45, 13.05)) * (1 - smooth(ramp(t, 14.55, 15.05)))
        self.line(ov, 960 - 300 * rule, 548, 960 + 300 * rule, 548, GOLD, 2, rule)
        self.dot(ov, 960, 548, 4 * rule, GOLD_LIGHT, rule)
        self.text(ov, (960, 500), "ELLORA CAVES", self.cinzel(124, 600), IVORY,
                  tracking=34 - 20 * p, alpha=a)
        a2 = fade_window(t, 13.0, 13.55, 14.55, 15.05)
        rise = 12 * (1 - ease_out(ramp(t, 13.0, 13.6)))
        self.text(ov, (960, 612 + rise), "MAHARASHTRA, INDIA", self.mont(28, 600), GOLD_LIGHT,
                  tracking=9, alpha=a2)

    # P3 years counter -------------------------------------------------
    def g_years(self, ov, t):
        a = fade_window(t, 15.3, 15.8, 18.55, 18.95)
        if a <= 0:
            return
        grow = ease_out(ramp(t, 15.25, 15.85))
        self.line(ov, 112, 128, 112, 128 + 210 * grow, GOLD, 3, a)
        self.text(ov, (140, 160), "NEARLY", self.mont(22, 700), BRONZE_LIGHT, tracking=8, anchor="l", alpha=a)
        v = int(round(1500 * ease_out(ramp(t, 15.4, 16.5)) / 10) * 10)
        self.text(ov, (134, 282), f"{v:,}", self.cinzel(120, 600), IVORY, tracking=2, anchor="l", alpha=a)
        self.text(ov, (140, 332), "YEARS OF HISTORY", self.mont(23, 600), IVORY, tracking=8, anchor="l", alpha=a)

    # P3 timeline: 6TH - 12TH CENTURY CE ---------------------------------
    def g_timeline(self, ov, t):
        a = fade_window(t, 19.0, 19.3, 22.55, 22.95)
        if a <= 0:
            return
        p = ease_out(ramp(t, 19.05, 19.9))
        self.text(ov, (960, 196), "6TH \u2013 12TH CENTURY CE", self.cinzel(50, 600), IVORY,
                  tracking=12 - 6 * p, alpha=a * smooth(ramp(t, 19.05, 19.55)))
        X0, X1, Y = 440, 1480, 240
        draw = ease_io(ramp(t, 19.2, 20.75))
        xe = X0 + (X1 - X0) * draw
        self.line(ov, X0, Y, X1, Y, IVORY, 1, a * 0.25)
        self.line(ov, X0, Y, xe, Y, GOLD, 3, a)
        for i in range(1, 6):  # 7th-11th centuries
            x = X0 + (X1 - X0) * i / 6
            ta = a * smooth(ramp(xe, x - 5, x + 30))
            self.line(ov, x, Y - 8, x, Y + 8, GOLD_LIGHT, 2, ta * 0.9)
        for i, c in enumerate(range(6, 13)):
            x = X0 + (X1 - X0) * i / 6
            ta = a * smooth(ramp(xe, x - 40, x))
            big = c in (6, 12)
            self.text(ov, (x, 282), f"{c}TH", self.mont(22 if big else 16, 700 if big else 500),
                      GOLD_LIGHT if big else BRONZE_LIGHT, tracking=4, alpha=ta * (1 if big else 0.85))
        n0 = ease_out(ramp(t, 19.05, 19.45))
        self.dot(ov, X0, Y, 15 * n0, GOLD, a * 0.35)
        self.dot(ov, X0, Y, 7 * n0, GOLD_LIGHT, a)
        n1 = ease_out(ramp(t, 20.6, 21.0))
        self.dot(ov, X1, Y, 15 * n1, GOLD, a * 0.35)
        self.dot(ov, X1, Y, 7 * n1, GOLD_LIGHT, a)

    # P4 caves infographic --------------------------------------------
    def g_caves(self, ov, t):
        a = fade_window(t, 22.95, 23.3, 30.85, 31.35)
        if a <= 0:
            return
        BX0, BX1, BY = 760, 1500, 276
        gap = 6
        total_w = BX1 - BX0 - 2 * gap
        segs, x = [], BX0
        for val in (12, 17, 5):
            w = total_w * val / 34
            segs.append((x, x + w))
            x += w + gap
        # left block: 34 caves
        v = int(round(34 * ease_out(ramp(t, 23.0, 23.95))))
        self.text(ov, (560, 222), f"{v}", self.cinzel(132, 600), IVORY, tracking=2, alpha=a)
        self.text(ov, (560, 276), "CAVES", self.mont(22, 600), GOLD_LIGHT, tracking=12, alpha=a)
        dv = ease_out(ramp(t, 23.3, 23.9))
        self.line(ov, 700, 190 - 78 * dv, 700, 190 + 88 * dv, GOLD, 2, a * 0.8)
        rows = [(24.51, 12, "BUDDHIST", (24.7, 25.9)), (26.42, 17, "HINDU", (26.6, 27.9)),
                (28.55, 5, "JAIN", (28.7, 29.6))]
        starts = [r[0] for r in rows] + [99]
        for i, (t0, val, label, (c0, c1)) in enumerate(rows):
            ra = a * smooth(ramp(t, t0 - 0.05, t0 + 0.4))
            if ra <= 0:
                # unrevealed segment as faint track
                self.line(ov, segs[i][0], BY, segs[i][1], BY, IVORY, 5, a * 0.18)
                continue
            active = t < starts[i + 1] - 0.1
            act = 1.0 if active else 0.0
            if not active:
                act = 1 - smooth(ramp(t, starts[i + 1] - 0.1, starts[i + 1] + 0.3))
            xc = (segs[i][0] + segs[i][1]) / 2
            rise = 14 * (1 - ease_out(ramp(t, t0 - 0.05, t0 + 0.5)))
            num = int(round(val * ease_out(ramp(t, c0, c1))))
            col = tuple(int(GOLD_LIGHT[j] * act + IVORY[j] * (1 - act)) for j in range(3))
            self.text(ov, (xc, 200 + rise), f"{num}", self.cinzel(86, 600), col, alpha=ra * (0.72 + 0.28 * act))
            self.text(ov, (xc, 243 + rise), label, self.mont(19, 600), IVORY, tracking=7,
                      alpha=ra * (0.6 + 0.4 * act))
            fill = ease_io(ramp(t, t0 + 0.1, t0 + 0.8))
            self.line(ov, segs[i][0], BY, segs[i][1], BY, IVORY, 5, a * 0.18)
            segcol = tuple(int(GOLD[j] * (0.55 + 0.45 * act) + IVORY[j] * 0.45 * (1 - act)) for j in range(3))
            self.line(ov, segs[i][0], BY, segs[i][0] + (segs[i][1] - segs[i][0]) * fill, BY, segcol, 5, a)

    # P5 Kailasa reveal ------------------------------------------------
    def g_kailasa(self, ov, t):
        a = fade_window(t, 35.3, 35.65, 36.35, 36.72)
        if a <= 0:
            return
        p = ease_out(ramp(t, 35.3, 36.1))
        lay = Image.new("RGBA", ov.size, (0, 0, 0, 0))
        x, w = self.text(lay, (960, 262), "KAILASA", self.cinzel(138, 700), IVORY, tracking=30 - 14 * p, alpha=a)
        self.text(lay, (960, 336), "TEMPLE", self.mont(30, 600), IVORY, tracking=22, alpha=a)
        # light sweep across the lettering
        sp = ramp(t, 35.55, 36.25)
        if 0 < sp < 1:
            arr = np.asarray(lay).astype(np.float32)
            H, W = arr.shape[:2]
            y0, y1 = int(self.P(120)), int(self.P(280))
            yy, xx = np.mgrid[y0:y1, 0:W].astype(np.float32)
            pos = x - self.P(150) + (w + self.P(300)) * sp
            band = np.exp(-((xx - pos - (yy - y0) * 0.35) / self.P(55)) ** 2)
            m = arr[y0:y1, :, 3:4] / 255.0 * band[..., None] * 0.85
            arr[y0:y1, :, :3] = arr[y0:y1, :, :3] * (1 - m) + np.array([255, 244, 214], np.float32) * m
            lay = Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGBA")
        ov.alpha_composite(lay)
        rule = ease_out(ramp(t, 35.5, 36.0))
        self.line(ov, 960 - 150 * rule, 290, 960 + 150 * rule, 290, GOLD, 2, a)

    # P6 Cave 16 card + top-to-bottom arrow -----------------------------
    def g_cave16(self, ov, t):
        a = fade_window(t, 36.85, 37.35, 39.25, 39.6)
        if a > 0:
            sl = 30 * (1 - ease_out(ramp(t, 36.85, 37.45)))
            gx = 112 - sl
            grow = ease_out(ramp(t, 36.85, 37.4))
            self.line(ov, gx, 840, gx, 840 + 112 * grow, GOLD, 4, a)
            self.text(ov, (gx + 28, 892), "CAVE 16", self.cinzel(62, 700), GOLD_LIGHT, tracking=6, anchor="l", alpha=a)
            self.text(ov, (gx + 30, 942), "Carved from a single rock", self.corm_i(38, 500), IVORY,
                      anchor="l", alpha=a)
        b = fade_window(t, 39.68, 39.9, 40.6, 41.0)
        if b > 0:
            X, Y0, Y1 = 1772, 210, 640
            dp = ease_io(ramp(t, 39.7, 40.6))
            ye = Y0 + (Y1 - Y0) * dp
            self.line(ov, X, Y0, X, ye, GOLD, 3, b)
            self.dot(ov, X, Y0, 6, GOLD_LIGHT, b)
            hd = ImageDraw.Draw(ov)
            s = self.P(16)
            hd.polygon([(self.P(X) - s, self.P(ye) - s * 1.4), (self.P(X) + s, self.P(ye) - s * 1.4),
                        (self.P(X), self.P(ye) + s * 0.3)], fill=GOLD + (int(255 * b),))
            self.text(ov, (1724, 222), "CARVED", self.mont(19, 600), IVORY, tracking=7, anchor="r", alpha=b)
            self.text(ov, (1724, 252), "TOP TO BOTTOM", self.mont(19, 600), GOLD_LIGHT, tracking=7, anchor="r", alpha=b)

    # P7 subject labels -------------------------------------------------
    LABELS = [(41.01, 43.40, "SHIVA & PARVATI"), (43.40, 45.50, "ELEPHANT SCULPTURES"),
              (45.50, 46.95, "RAMAYANA"), (46.95, 48.70, "MAHABHARATA")]

    def g_labels(self, ov, t):
        for t0, t1, s in self.LABELS:
            a = fade_window(t, t0 + 0.2, t0 + 0.55, t1 - 0.3, t1 + 0.05)
            if a <= 0:
                continue
            sl = 22 * (1 - ease_out(ramp(t, t0 + 0.2, t0 + 0.75)))
            grow = ease_out(ramp(t, t0 + 0.15, t0 + 0.6))
            self.line(ov, 112, 933, 112 + 40 * grow, 933, GOLD, 3, a)
            self.text(ov, (168 + sl, 946), s, self.mont(24, 600), IVORY, tracking=7, anchor="l", alpha=a)

    # P8 UNESCO ----------------------------------------------------------
    def g_unesco(self, ov, t):
        a = fade_window(t, 48.95, 49.4, 53.3, 53.7)
        if a <= 0:
            return
        self.text(ov, (960, 142), "UNESCO WORLD HERITAGE SITE", self.mont(26, 600), GOLD_LIGHT, tracking=12, alpha=a)
        rule = ease_out(ramp(t, 49.1, 49.7))
        self.line(ov, 960 - 280 * rule, 172, 960 + 280 * rule, 172, GOLD, 2, a)
        v = int(round(1900 + 83 * ease_out(ramp(t, 49.0, 49.9))))
        self.text(ov, (960, 292), f"{v}", self.cinzel(112, 600), IVORY, tracking=6, alpha=a)
        self.text(ov, (960, 340), "INSCRIBED", self.mont(18, 500), IVORY, tracking=10,
                  alpha=a * smooth(ramp(t, 49.9, 50.3)))

    # P9 end title ------------------------------------------------------
    def g_end(self, ov, t):
        a = smooth(ramp(t, 63.62, 64.05))
        if a <= 0:
            return
        p = ease_out(ramp(t, 63.62, 64.83))
        self.text(ov, (960, 505), "ELLORA CAVES", self.cinzel(116, 600), GOLD_LIGHT, tracking=12 + 8 * p, alpha=a)
        rule = ease_out(ramp(t, 63.8, 64.3))
        self.line(ov, 960 - 240 * rule, 548, 960 + 240 * rule, 548, GOLD, 2, a)

    # Artistic reconstruction label ------------------------------------
    def g_repro(self, ov, t):
        for s, w in shot_weights(self.shots, t):
            if s["img"] not in REPRO:
                continue
            a = 0.9 * w * smooth(ramp(t, s["start"], s["start"] + 0.4))
            x, wd = None, None
            res = self.text(ov, (1828, 92), "Artistic Reconstruction", self.corm_i(30, 600), IVORY,
                            tracking=0.6, anchor="r", alpha=a)
            if res:
                x0 = res[0] / self.k
                self.line(ov, x0 - 40, 83, x0 - 14, 83, BRONZE_LIGHT, 2, a)


def grade(a):
    """Shared documentary grade on 0-1 float RGB."""
    luma = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    a = luma[..., None] + (a - luma[..., None]) * 0.86            # -14% saturation
    a = a * np.array([1.02, 1.0, 0.965], np.float32)             # warm
    a = 0.012 + a * 0.985                                          # lifted blacks
    hi = 0.78
    a = np.where(a > hi, hi + (a - hi) / (1 + (a - hi) / 0.26), a)  # highlight roll-off
    a = a + 0.05 * (a - a * a) * (a - 0.5) * 4 * 0.5              # gentle S
    return np.clip(a, 0, 1)


# ---------------------------------------------------------------- driver
_R = None


def _init(scale, grain):
    global _R
    _R = Renderer(scale, grain)


def _render(n):
    return _R.frame(n).tobytes()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", type=float, default=0.5)
    ap.add_argument("--out")
    ap.add_argument("--final", action="store_true")
    ap.add_argument("--stills")
    ap.add_argument("--stills-dir")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--no-grain", action="store_true")
    args = ap.parse_args()

    os.makedirs(os.path.join(ROOT, "output"), exist_ok=True)

    if args.stills:
        r = Renderer(args.scale, not args.no_grain)
        os.makedirs(args.stills_dir, exist_ok=True)
        for tv in args.stills.split(","):
            n = int(round(float(tv) * FPS))
            p = os.path.join(args.stills_dir, f"raw_{float(tv):06.2f}.png")
            r.frame(n).save(p)
            q = os.path.join(args.stills_dir, f"still_{float(tv):06.2f}.png")
            os.replace(p, q)
            print(q)
        return

    r0 = Renderer(args.scale)
    W, H = r0.W, r0.H
    nframes = int(math.ceil(DURATION * FPS))
    crf, preset = ("17", "slow") if args.final else ("20", "medium")
    cmd = ["ffmpeg", "-v", "error", "-stats", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", AUDIO,
           "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", preset, "-crf", crf, "-tune", "film",
           "-maxrate", "10M", "-bufsize", "20M", "-g", "60", "-bf", "3",
           "-profile:v", "high", "-level", "4.1", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
           "-color_primaries", "bt709", "-color_trc", "bt709",
           "-c:a", "copy",
           "-movflags", "+faststart", args.out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(args.jobs, initializer=_init, initargs=(args.scale, not args.no_grain)) as pool:
        for i, buf in enumerate(pool.imap(_render, range(nframes), chunksize=4)):
            proc.stdin.write(buf)
            if i % 150 == 0:
                print(f"frame {i}/{nframes}", file=sys.stderr, flush=True)
    proc.stdin.close()
    sys.exit(proc.wait())


if __name__ == "__main__":
    main()
