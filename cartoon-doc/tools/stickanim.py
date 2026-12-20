#!/usr/bin/env python3
"""Процедурная рисованная анимация для cartoon-doc (без нейросетей).

Персонаж — стик-фигурка: огромная белая круглая голова с тушевой обводкой и штриховкой,
усталые глаза с веками, чёрное тело-палочка, одежда по роли. Тёмные фоны с штриховкой,
«живая» дрожащая линия (перерисовка каждые 3 кадра), зерно бумаги, виньетка, камера.

Сцена описывается словарём:
  {"bg": "cafe", "actors": [...], "props": [...], "fx": ["rain"], "cam": "in"}
actor: {"x":.., "y":.., "s":.., "pose":"stand|walk|run|sit|watch|think|shrug|wave|point|hold|sip|write|lie|ears|carry|reach|hug",
        "face":1|-1, "mood":"neutral|sad|tired|smile|worried|calm|smug", "outfit":"hero|hoodie|suit|pajama|apron|kid|blouse|tweed",
        "vx": px/s, "look": (dx,dy), "skin": "#..", "prop": "cup|phone|book|umbrella|flowers|gift|keys|ball|map|lantern"}
prop: {"k": "clock", "x":.., "y":.., "s":.., ...}
Координаты — в долях кадра (0..1), s — масштаб персонажа (1 ≈ рост 0.45 высоты кадра).
"""
import math
import random
import subprocess

import cairo
import numpy as np

W, H, FPS = 1920, 1080, 30
INK = (0.06, 0.06, 0.07)
PAPER = (0.93, 0.92, 0.88)


# ---------------------------------------------------------------- utils
def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


class Pen:
    """Дрожащая «рукописная» линия: сид зависит от элемента и кадра (boil раз в 3 кадра)."""

    def __init__(self, ctx, frame):
        self.c = ctx
        self.boil = frame // 3
        self.k = 0

    def rnd(self):
        self.k += 1
        return random.Random(self.k * 7919 + self.boil * 104729)

    def line(self, pts, w=4, col=INK, j=1.2, close=False, fill=None, alpha=1):
        r = self.rnd()
        c = self.c
        p = [(x + r.uniform(-j, j), y + r.uniform(-j, j)) for x, y in pts]
        c.move_to(*p[0])
        for i in range(1, len(p)):
            # слегка изогнутый сегмент
            x0, y0 = p[i - 1]
            x1, y1 = p[i]
            mx, my = (x0 + x1) / 2 + r.uniform(-j, j), (y0 + y1) / 2 + r.uniform(-j, j)
            c.curve_to(mx, my, mx, my, x1, y1)
        if close:
            c.close_path()
        if fill is not None:
            c.set_source_rgba(*fill, alpha)
            c.fill_preserve()
        c.set_source_rgba(*col, alpha)
        c.set_line_width(w)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke()

    def circle(self, x, y, r, w=4, col=INK, fill=None, j=1.0, alpha=1, n=28):
        rr = self.rnd()
        ph = rr.uniform(0, 6.28)
        pts = []
        for i in range(n):
            a = ph + 2 * math.pi * i / n
            d = r + rr.uniform(-j, j)
            pts.append((x + d * math.cos(a), y + d * math.sin(a)))
        c = self.c
        c.move_to(*pts[0])
        for i in range(1, n + 1):
            c.line_to(*pts[i % n])
        c.close_path()
        if fill is not None:
            c.set_source_rgba(*fill, alpha)
            c.fill_preserve()
        if w:
            c.set_source_rgba(*col, alpha)
            c.set_line_width(w)
            c.stroke()
        else:
            c.new_path()

    def hatch(self, x0, y0, x1, y1, step=10, ang=0.8, w=1.2, col=INK, alpha=0.35, clip=None):
        c = self.c
        c.save()
        if clip:
            clip(c)
            c.clip()
        else:
            c.rectangle(x0, y0, x1 - x0, y1 - y0)
            c.clip()
        r = self.rnd()
        L = (x1 - x0) + (y1 - y0)
        dx, dy = math.cos(ang), math.sin(ang)
        k = -L
        c.set_source_rgba(*col, alpha)
        c.set_line_width(w)
        while k < L:
            bx, by = x0 + k, y0
            c.move_to(bx + r.uniform(-1, 1), by)
            c.line_to(bx + dx * L * 2 + r.uniform(-2, 2), by + dy * L * 2)
            k += step * r.uniform(0.8, 1.2)
        c.stroke()
        c.restore()


def rect(pen, x, y, w, h, fill, lw=3, col=INK, j=1.0, alpha=1):
    pen.line([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], w=lw, col=col, fill=fill, close=True, j=j, alpha=alpha)


# ---------------------------------------------------------------- backgrounds (статичные, рисуются один раз)
def grad(c, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, col in stops:
        g.add_color_stop_rgb(o, *col)
    return g


def bg_base(c, top, bottom):
    c.set_source(grad(c, 0, 0, 0, H, [(0, rgb(top)), (1, rgb(bottom))]))
    c.paint()


def glow(c, x, y, r, col, a=0.5):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a)
    g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.fill()


def floor(pen, y, col, line=True):
    c = pen.c
    c.set_source_rgb(*rgb(col))
    c.rectangle(0, y, W, H - y)
    c.fill()
    if line:
        pen.line([(0, y), (W, y)], w=4)
    pen.hatch(0, y, W, H, step=16, ang=2.6, alpha=0.18)


def window(pen, x, y, w, h, sky=("#2c3640", "#47525c"), panes=2, frame="#2a2622"):
    c = pen.c
    c.set_source(grad(c, 0, y, 0, y + h, [(0, rgb(sky[0])), (1, rgb(sky[1]))]))
    c.rectangle(x, y, w, h)
    c.fill()
    rect(pen, x, y, w, h, None, lw=10, col=rgb(frame))
    rect(pen, x, y, w, h, None, lw=4)
    for i in range(1, panes):
        pen.line([(x + w * i / panes, y), (x + w * i / panes, y + h)], w=6, col=rgb(frame))
    pen.line([(x, y + h * 0.45), (x + w, y + h * 0.45)], w=6, col=rgb(frame))
    return (x, y, w, h)


def buildings(pen, y, col="#23272c", lit=0.25, seed=3, hmin=150, hmax=420):
    r = random.Random(seed)
    c = pen.c
    x = -20
    while x < W:
        bw = r.randint(120, 260)
        bh = r.randint(hmin, hmax)
        pen.line([(x, y), (x, y - bh), (x + bw, y - bh), (x + bw, y)], w=3, fill=rgb(col), close=True)
        for wy in range(int(y - bh + 25), int(y - 20), 38):
            for wx in range(int(x + 16), int(x + bw - 20), 34):
                if r.random() < lit:
                    c.set_source_rgba(0.95, 0.78, 0.42, 0.85)
                else:
                    c.set_source_rgba(0.1, 0.11, 0.12, 0.8)
                c.rectangle(wx, wy, 16, 22)
                c.fill()
        x += bw + r.randint(-10, 20)


def tree(pen, x, y, h, col="#3d4a3c", bare=False):
    pen.line([(x, y), (x - 6, y - h * 0.45), (x + 4, y - h * 0.6)], w=14, col=rgb("#2a221c"))
    if bare:
        for a in (-0.9, -0.4, 0.3, 0.8):
            pen.line([(x, y - h * 0.5), (x + math.sin(a) * h * 0.35, y - h * 0.5 - math.cos(a) * h * 0.4)], w=6, col=rgb("#2a221c"))
        return
    r = random.Random(int(x))
    for i in range(7):
        pen.circle(x + r.uniform(-h * 0.25, h * 0.25), y - h * 0.65 + r.uniform(-h * 0.2, h * 0.15), h * r.uniform(0.16, 0.24),
                   w=3, fill=mix(rgb(col), (0, 0, 0), r.uniform(0, 0.3)))


def draw_bg(name, frame=0):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    pen = Pen(c, 0)
    zones = {}
    if name == "cafe":
        bg_base(c, "#3b352f", "#2a2622")
        pen.hatch(0, 0, W, 640, step=14, alpha=0.12)
        zones["window"] = window(pen, 120, 140, 620, 480, sky=("#1d252c", "#36414a"), panes=3)
        c.set_source_rgb(*rgb("#4a3a2c")); c.rectangle(0, 640, W, 60); c.fill()
        pen.line([(0, 640), (W, 640)], w=4)
        floor(pen, 860, "#2e2822")
        rect(pen, 1250, 560, 640, 300, rgb("#3f3024"), lw=4)  # стойка
        pen.hatch(1250, 560, 1890, 860, step=12, alpha=0.25)
        for lx in (500, 1000, 1500):
            pen.line([(lx, 0), (lx, 120)], w=3)
            pen.line([(lx - 50, 170), (lx - 30, 120), (lx + 30, 120), (lx + 50, 170)], w=3, fill=rgb("#5a4a30"), close=True)
            glow(c, lx, 200, 260, (1, 0.8, 0.45), 0.28)
        for bx in range(1300, 1860, 70):  # бутылки на полке
            pen.line([(bx, 470), (bx, 410), (bx + 10, 390), (bx + 20, 410), (bx + 20, 470)], w=2, fill=rgb(random.choice(["#3d5a52", "#6a4a2a", "#4a4f3a"])), close=True)
        pen.line([(1270, 475), (1880, 475)], w=6, col=rgb("#2a1e16"))
    elif name == "room":
        bg_base(c, "#3a3e42", "#2a2d30")
        pen.hatch(0, 0, W, 760, step=18, alpha=0.1)
        zones["window"] = window(pen, 1250, 150, 460, 420, sky=("#141a22", "#2a3440"))
        floor(pen, 760, "#2f2a26")
        rect(pen, 140, 260, 380, 24, rgb("#4a3a2c"))
        for bx in range(160, 500, 42):
            rect(pen, bx, 170, 30, 90, rgb(random.choice(["#6a3a30", "#3d5a52", "#5a5a3a", "#4a4a5a"])), lw=2)
        pen.line([(760, 760), (760, 520)], w=5)
        pen.line([(700, 520), (720, 460), (800, 460), (820, 520)], w=3, fill=rgb("#8a7a50"), close=True)
        glow(c, 760, 500, 330, (1, 0.82, 0.5), 0.3)
    elif name == "hall":
        bg_base(c, "#3e3a34", "#2c2925")
        pen.hatch(0, 0, W, 780, step=16, alpha=0.1)
        rect(pen, 1300, 170, 330, 610, rgb("#3a2a1e"), lw=5)
        pen.circle(1580, 490, 12, fill=rgb("#b09a5a"))
        floor(pen, 780, "#2a2420")
        pen.line([(380, 300), (700, 300)], w=6, col=rgb("#2a1e16"))
        for hx in (430, 530, 630):
            pen.line([(hx, 300), (hx, 330), (hx + 12, 340)], w=4)
        rect(pen, 760, 600, 280, 20, rgb("#4a3a2c"))
        pen.line([(780, 620), (780, 780)], w=5)
        pen.line([(1020, 620), (1020, 780)], w=5)
        glow(c, 900, 120, 420, (1, 0.85, 0.55), 0.22)
    elif name in ("street", "street_day"):
        night = name == "street"
        bg_base(c, "#10151b" if night else "#6f7a80", "#2a323a" if night else "#a7a89c")
        buildings(pen, 760, col="#1c2026" if night else "#555c60", lit=0.3 if night else 0.0)
        floor(pen, 760, "#25282b" if night else "#5a5a55")
        pen.line([(0, 860), (W, 860)], w=3, alpha=0.5)
        if night:
            pen.line([(1500, 860), (1500, 300), (1430, 280)], w=10)
            pen.circle(1430, 300, 22, fill=(1, 0.9, 0.6))
            glow(c, 1430, 320, 420, (1, 0.85, 0.5), 0.35)
            zones["lamp"] = (1430, 300)
    elif name == "office":
        bg_base(c, "#5a5f62", "#3c4044")
        for i in range(3):
            window(pen, 160 + i * 560, 120, 460, 440, sky=("#9fb0b8", "#d8d6c8"), panes=2, frame="#3a3a3a")
        glow(c, 960, 300, 900, (1, 0.95, 0.8), 0.18)
        floor(pen, 760, "#3a3632")
    elif name == "hall_meeting":
        bg_base(c, "#585c60", "#3e4246")
        for i in range(2):
            window(pen, 260 + i * 900, 110, 520, 470, sky=("#b8c4c8", "#e8e2cc"), panes=3, frame="#3a3a3a")
        glow(c, 700, 300, 800, (1, 0.95, 0.8), 0.25)
        floor(pen, 740, "#45403a")
        for row in range(2):
            for k in range(7):
                x = 220 + k * 230 + row * 60
                y = 820 + row * 120
                rect(pen, x, y - 120, 110, 18, rgb("#2a2a2a"), lw=3)
                pen.line([(x, y - 102), (x, y)], w=5)
                pen.line([(x + 110, y - 102), (x + 110, y)], w=5)
                pen.line([(x + 8, y - 120), (x + 8, y - 210), (x + 100, y - 210), (x + 100, y - 120)], w=4, fill=rgb("#33363a"), close=True)
    elif name == "station":
        bg_base(c, "#2a2e32", "#1c1f22")
        for px in (300, 900, 1500):
            rect(pen, px, 0, 60, 700, rgb("#33373b"))
        rect(pen, 620, 120, 680, 160, rgb("#111214"), lw=5)
        for r_ in range(4):
            c.set_source_rgba(0.95, 0.75, 0.3, 0.7)
            c.rectangle(650, 140 + r_ * 34, 620, 18)
            c.fill()
        floor(pen, 700, "#3a3d40")
        c.set_source_rgb(*rgb("#141517")); c.rectangle(0, 880, W, 200); c.fill()
        pen.line([(0, 880), (W, 880)], w=6, col=rgb("#c9b45a"))
        for x in range(0, W, 80):
            pen.line([(x, 960), (x + 40, 960)], w=8, col=rgb("#2a2a2a"))
    elif name in ("park", "dawn"):
        bg_base(c, "#c8b08a" if name == "dawn" else "#7a8a8a", "#e8d8b0" if name == "dawn" else "#b8bca8")
        glow(c, 1500, 420, 600, (1, 0.9, 0.6), 0.6)
        pen.circle(1500, 420, 80, w=3, fill=(1, 0.92, 0.7))
        buildings(pen, 640, col="#8a8a84", lit=0, hmin=60, hmax=220, seed=8)
        floor(pen, 640, "#6a7458")
        for tx in (180, 420, 1750):
            tree(pen, tx, 700, 420)
        pen.line([(700, H), (900, 640), (1020, 640), (1400, H)], w=3, fill=rgb("#a89a78"), close=True)
    elif name == "hilltop":
        bg_base(c, "#c9a877", "#f0dcb2")
        glow(c, 1300, 520, 700, (1, 0.9, 0.6), 0.6)
        pen.circle(1300, 540, 90, w=3, fill=(1, 0.93, 0.72))
        buildings(pen, 720, col="#9a9286", lit=0, hmin=40, hmax=200, seed=5)
        c.set_source_rgba(1, 1, 1, 0.25); c.rectangle(0, 560, W, 200); c.fill()
        pen.line([(0, 800), (500, 720), (1100, 800), (W, 760), (W, H), (0, H)], w=4, fill=rgb("#5a5a48"), close=True)
    elif name == "school":
        bg_base(c, "#8a8a80", "#b6ae96")
        rect(pen, 700, 220, 1100, 480, rgb("#7a5a48"), lw=4)
        for wx in range(760, 1760, 140):
            for wy in (280, 450):
                rect(pen, wx, wy, 80, 110, rgb("#3a3a3a"), lw=3)
        floor(pen, 700, "#6a6252")
        for fx in range(0, 600, 40):
            pen.line([(fx, 700), (fx, 520)], w=6)
        pen.line([(0, 560), (600, 560)], w=6)
        tree(pen, 450, 720, 460, col="#a87a2a")
    elif name == "void":
        bg_base(c, "#1e2124", "#0f1113")
        c.set_source(grad(c, 960, 0, 960, H, [(0, (0.8, 0.8, 0.75)), (1, (0.3, 0.3, 0.3))]))
        c.move_to(820, 0); c.line_to(1100, 0); c.line_to(1400, H); c.line_to(520, H); c.close_path()
        c.save(); c.clip(); c.paint_with_alpha(0.12); c.restore()
        pen.hatch(0, 0, W, H, step=22, alpha=0.08)
        floor(pen, 860, "#18191b", line=False)
    elif name == "dark_room":
        bg_base(c, "#202326", "#121416")
        pen.hatch(0, 0, W, H, step=14, alpha=0.12)
        floor(pen, 800, "#1a1b1d")
        glow(c, 700, 560, 420, (1, 0.85, 0.5), 0.35)
    elif name == "board":  # школьная доска / лекция
        bg_base(c, "#4a4038", "#33302a")
        rect(pen, 220, 120, 1480, 560, rgb("#26332c"), lw=10, col=rgb("#5a4030"))
        floor(pen, 820, "#3a3028")
    elif name == "clinic":
        bg_base(c, "#5a6e62", "#3e4c44")
        rect(pen, 1350, 200, 300, 560, rgb("#d8d4c4"), lw=5)
        floor(pen, 760, "#4a4a44")
        for k in range(4):
            x = 200 + k * 220
            rect(pen, x, 640, 150, 20, rgb("#2a3a5a"))
            pen.line([(x + 10, 660), (x + 10, 760)], w=5)
            pen.line([(x + 140, 660), (x + 140, 760)], w=5)
    elif name == "cinema":
        bg_base(c, "#5a2a2a", "#2a1414")
        rect(pen, 260, 80, 1400, 480, rgb("#d8d4c8"), lw=6)
        glow(c, 960, 100, 900, (1, 0.9, 0.7), 0.25)
        for row in range(3):
            for k in range(9):
                x = 80 + k * 200 + (row % 2) * 60
                y = 760 + row * 120
                pen.line([(x, y), (x, y - 110), (x + 150, y - 110), (x + 150, y)], w=4, fill=rgb("#7a1e22"), close=True)
    elif name == "bath":
        bg_base(c, "#8a948e", "#6a706c")
        for ty in range(0, 800, 60):
            pen.line([(0, ty), (W, ty)], w=1.5, alpha=0.3)
        for tx in range(0, W, 60):
            pen.line([(tx, 0), (tx, 800)], w=1.5, alpha=0.3)
        floor(pen, 800, "#5a5a56")
    elif name == "lake":
        bg_base(c, "#b8c0c0", "#dcdccc")
        buildings(pen, 560, col="#8a948e", lit=0, hmin=40, hmax=140, seed=11)
        c.set_source(grad(c, 0, 560, 0, H, [(0, rgb("#6a8288")), (1, rgb("#3a4e54"))]))
        c.rectangle(0, 560, W, H); c.fill()
        pen.line([(0, 560), (W, 560)], w=3)
        pen.line([(0, 820), (500, 780), (700, H), (0, H)], w=3, fill=rgb("#5a5a48"), close=True)
        zones["water"] = 560
    elif name == "mountain":
        bg_base(c, "#a8b4bc", "#e2dccc")
        pen.line([(200, 900), (960, 120), (1750, 900)], w=5, fill=rgb("#6a6a66"), close=True)
        pen.line([(820, 260), (960, 120), (1090, 250), (1000, 230), (930, 280)], w=3, fill=rgb("#eeeeea"), close=True)
        pen.hatch(200, 120, 1750, 900, step=14, alpha=0.2, clip=lambda c: (c.move_to(200, 900), c.line_to(960, 120), c.line_to(1750, 900), c.close_path()))
        floor(pen, 900, "#5a5a48")
    elif name == "bridge":
        bg_base(c, "#5a646a", "#9aa0a0")
        buildings(pen, 680, col="#4a5054", lit=0, hmin=60, hmax=260, seed=21)
        c.set_source_rgb(*rgb("#3a464c")); c.rectangle(0, 680, W, 400); c.fill()
        rect(pen, 0, 760, W, 40, rgb("#3a3a3a"))
        for x in range(0, W, 90):
            pen.line([(x, 760), (x, 640)], w=5)
        pen.line([(0, 640), (W, 640)], w=6)
        floor(pen, 800, "#4a4a48")
    elif name == "kitchen":
        bg_base(c, "#5a5448", "#3e3a32")
        zones["window"] = window(pen, 1250, 160, 420, 380, sky=("#8aa0b0", "#c8c8b8"))
        rect(pen, 150, 200, 300, 220, rgb("#d8d4c4"), lw=4)  # календарь
        for k in range(5):
            pen.line([(180, 250 + k * 34), (420, 250 + k * 34)], w=2, alpha=0.5)
        floor(pen, 800, "#3a3430")
    else:
        bg_base(c, "#2a2d30", "#1a1c1e")
        floor(pen, 820, "#202224")
    return surf, zones


# ---------------------------------------------------------------- props
def p_clock(pen, x, y, r, t, speed=1.0, hh=6.75, wall=True):
    c = pen.c
    pen.circle(x, y, r, w=max(4, r * 0.08), fill=rgb("#e8e4d6"))
    for i in range(12):
        a = i * math.pi / 6
        pen.line([(x + math.cos(a) * r * 0.78, y + math.sin(a) * r * 0.78), (x + math.cos(a) * r * 0.9, y + math.sin(a) * r * 0.9)], w=max(2, r * 0.04), j=0.3)
    m = (hh % 1) * 60 + t * speed
    h = math.floor(hh) + m / 60
    am = -math.pi / 2 + m / 60 * 2 * math.pi
    ah = -math.pi / 2 + (h % 12) / 12 * 2 * math.pi
    pen.line([(x, y), (x + math.cos(ah) * r * 0.5, y + math.sin(ah) * r * 0.5)], w=max(3, r * 0.07), j=0.3)
    pen.line([(x, y), (x + math.cos(am) * r * 0.75, y + math.sin(am) * r * 0.75)], w=max(2, r * 0.045), j=0.3)
    sa = -math.pi / 2 + math.floor(t) / 60 * 2 * math.pi * 6
    pen.line([(x, y), (x + math.cos(sa) * r * 0.8, y + math.sin(sa) * r * 0.8)], w=max(1, r * 0.02), col=rgb("#a03020"), j=0.2)
    pen.circle(x, y, r * 0.05, w=0, fill=INK)


def p_steam(pen, x, y, t, s=1.0):
    for k in range(3):
        ph = t * 1.3 + k * 2.1
        pts = [(x + (k - 1) * 12 * s + math.sin(ph + i * 0.9) * 8 * s, y - i * 16 * s) for i in range(6)]
        pen.line(pts, w=3 * s, col=(0.9, 0.9, 0.86), alpha=0.35 + 0.2 * math.sin(ph), j=0.5)


def p_cup(pen, x, y, s=1.0, t=0, steam=True):
    pen.line([(x - 22 * s, y - 40 * s), (x - 18 * s, y), (x + 18 * s, y), (x + 22 * s, y - 40 * s)], w=3, fill=rgb("#e6e2d6"), close=True)
    pen.line([(x + 22 * s, y - 30 * s), (x + 34 * s, y - 26 * s), (x + 32 * s, y - 12 * s), (x + 19 * s, y - 10 * s)], w=3)
    if steam:
        p_steam(pen, x, y - 50 * s, t, s)


def p_table(pen, x, y, w=420, h=200):
    rect(pen, x - w / 2, y - h, w, 22, rgb("#4a3424"))
    pen.line([(x - w / 2 + 30, y - h + 22), (x - w / 2 + 30, y)], w=8)
    pen.line([(x + w / 2 - 30, y - h + 22), (x + w / 2 - 30, y)], w=8)


def p_chair(pen, x, y, face=1, s=1.0, col="#3a2a20"):
    seat = y - 150 * s
    rect(pen, x - 60 * s, seat, 120 * s, 14 * s, rgb(col))
    pen.line([(x - 50 * s, seat), (x - 50 * s, y)], w=6)
    pen.line([(x + 50 * s, seat), (x + 50 * s, y)], w=6)
    bx = x - 55 * s * face
    pen.line([(bx, seat), (bx, seat - 170 * s)], w=7)


def p_bench(pen, x, y, w=420):
    rect(pen, x - w / 2, y - 150, w, 18, rgb("#4a3a2a"))
    rect(pen, x - w / 2, y - 260, w, 14, rgb("#4a3a2a"))
    rect(pen, x - w / 2, y - 225, w, 14, rgb("#4a3a2a"))
    for xx in (x - w / 2 + 30, x + w / 2 - 30):
        pen.line([(xx, y - 260), (xx, y)], w=8)


def p_door(pen, x, y, w=300, h=560, open_=0.0, light=False):
    c = pen.c
    if light:
        c.set_source_rgba(1, 0.9, 0.65, 0.8)
        c.rectangle(x, y - h, w, h)
        c.fill()
    dw = w * (1 - open_)
    rect(pen, x, y - h, dw, h, rgb("#3a2a1e"), lw=5)
    pen.circle(x + dw - 30, y - h / 2, 10, fill=rgb("#b09a5a"))


def p_phone(pen, x, y, s=1.0, t=0, bubbles=2):
    rect(pen, x - 30 * s, y - 55 * s, 60 * s, 110 * s, rgb("#151618"), lw=3)
    c = pen.c
    c.set_source_rgba(0.55, 0.7, 0.75, 0.9)
    c.rectangle(x - 24 * s, y - 47 * s, 48 * s, 92 * s)
    c.fill()
    for k in range(bubbles):
        if t > k * 1.2:
            c.set_source_rgba(0.95, 0.95, 0.92, 1)
            c.rectangle(x - 20 * s + (k % 2) * 10 * s, y - 40 * s + k * 26 * s, 30 * s, 18 * s)
            c.fill()


def p_umbrella(pen, x, y, r=170):
    pts = [(x + r * math.cos(a), y - r * 0.55 * math.sin(a)) for a in np.linspace(0, math.pi, 14)]
    pts += [(x - r + k * r / 3, y + 10 * (k % 2)) for k in range(7)]
    pen.line(pts, w=4, fill=rgb("#1f2a30"), close=True)


def p_hourglass(pen, x, y, s=1.0, t=0, hearts=False):
    c = pen.c
    w, h = 110 * s, 170 * s
    rect(pen, x - w * 0.6, y - h - 14 * s, w * 1.2, 14 * s, rgb("#6a4a2a"))
    rect(pen, x - w * 0.6, y + h, w * 1.2, 14 * s, rgb("#6a4a2a"))
    pen.line([(x - w / 2, y - h), (x + w / 2, y - h), (x + 6 * s, y), (x + w / 2, y + h), (x - w / 2, y + h), (x - 6 * s, y)], w=4, fill=(0.8, 0.85, 0.85), close=True, alpha=0.9)
    lvl = 0.6 - 0.3 * ((t / 8) % 1)
    sand = (0.85, 0.3, 0.3) if hearts else (0.82, 0.68, 0.4)
    c.set_source_rgb(*sand)
    c.move_to(x - w / 2 * lvl, y - h * lvl); c.line_to(x + w / 2 * lvl, y - h * lvl); c.line_to(x, y); c.close_path(); c.fill()
    c.move_to(x - w / 2, y + h); c.line_to(x + w / 2, y + h); c.line_to(x, y + h * 0.55); c.close_path(); c.fill()
    for k in range(6):
        py = y + ((t * 1.4 + k / 6) % 1) * h * 0.5
        if hearts:
            heart(c, x, py, 7 * s)
        else:
            c.arc(x, py, 3 * s, 0, 6.3); c.fill()


def heart(c, x, y, r):
    c.move_to(x, y + r)
    c.curve_to(x - r * 2, y - r * 0.2, x - r, y - r * 1.6, x, y - r * 0.5)
    c.curve_to(x + r, y - r * 1.6, x + r * 2, y - r * 0.2, x, y + r)
    c.fill()


def p_gears(pen, x, y, r, t):
    c = pen.c
    for (gx, gy, gr, sp) in ((x - r * 0.25, y, r * 0.38, 1), (x + r * 0.32, y - r * 0.25, r * 0.26, -1.45), (x + r * 0.25, y + r * 0.33, r * 0.2, -1.9)):
        a0 = t * sp * 0.8
        pts = []
        n = 10
        for i in range(n * 2):
            a = a0 + i * math.pi / n
            rr = gr * (1.0 if i % 2 == 0 else 0.8)
            pts.append((gx + rr * math.cos(a), gy + rr * math.sin(a)))
        pen.line(pts, w=3, fill=rgb("#b8944a"), close=True, j=0.4)
        pen.circle(gx, gy, gr * 0.25, w=3, fill=rgb("#6a5028"))


def p_qcloud(pen, x, y, s, t):
    k = 1 + 0.03 * math.sin(t * 2)
    for (dx, dy, r) in ((-120, 0, 110), (0, -40, 140), (130, 0, 110), (60, 50, 100), (-60, 50, 100)):
        pen.circle(x + dx * s * k, y + dy * s * k, r * s * k, w=4, fill=rgb("#3a3e44"))
    c = pen.c
    c.set_source_rgb(0.85, 0.85, 0.8)
    c.set_line_width(26 * s)
    c.arc(x, y - 30 * s, 55 * s, math.pi * 1.1, math.pi * 2.25)
    c.line_to(x, y + 40 * s)
    c.stroke()
    c.arc(x, y + 95 * s, 15 * s, 0, 6.3); c.fill()


def p_bricks(pen, x, y, n, bw=90, bh=40, cols=6, stairs=False):
    for i in range(int(n)):
        r_, k = divmod(i, cols)
        if stairs:
            bx, by = x + i * bw * 0.8, y - (i + 1) * bh
        else:
            bx = x + k * bw + (bw / 2 if r_ % 2 else 0)
            by = y - (r_ + 1) * bh
        rect(pen, bx, by, bw - 4, bh - 4, rgb("#8a4a34"), lw=3)


def p_mirror(pen, x, y, w=420, h=560):
    rect(pen, x - w / 2, y - h, w, h, rgb("#9aa6a8"), lw=10, col=rgb("#5a4030"))
    c = pen.c
    c.set_source_rgba(1, 1, 1, 0.12)
    c.move_to(x - w / 2 + 40, y - h + 40); c.line_to(x - w / 2 + 140, y - h + 40); c.line_to(x - w / 2 + 40, y - h + 200); c.close_path(); c.fill()


def p_lamp(pen, x, y, h=420, on=True):
    pen.line([(x, y), (x, y - h)], w=6)
    pen.line([(x - 60, y - h + 10), (x - 40, y - h - 50), (x + 40, y - h - 50), (x + 60, y - h + 10)], w=3, fill=rgb("#8a7a50"), close=True)
    if on:
        glow(pen.c, x, y - h, 360, (1, 0.82, 0.5), 0.35)


def p_book(pen, x, y, s=1.0):
    pen.line([(x - 40 * s, y), (x, y - 10 * s), (x + 40 * s, y), (x + 40 * s, y - 50 * s), (x, y - 60 * s), (x - 40 * s, y - 50 * s)], w=3, fill=rgb("#e8e2d0"), close=True)
    pen.line([(x, y - 10 * s), (x, y - 60 * s)], w=2)


def p_gift(pen, x, y, s=1.0, t=0, glowing=True):
    if glowing:
        glow(pen.c, x, y - 40 * s, 200 * s, (1, 0.85, 0.5), 0.4 + 0.1 * math.sin(t * 3))
    rect(pen, x - 50 * s, y - 80 * s, 100 * s, 80 * s, rgb("#a03a30"))
    pen.line([(x, y - 80 * s), (x, y)], w=8 * s, col=rgb("#e8c860"))
    pen.line([(x - 20 * s, y - 95 * s), (x, y - 80 * s), (x + 20 * s, y - 95 * s)], w=5 * s, col=rgb("#e8c860"))


def p_flowers(pen, x, y, s=1.0):
    for k in range(5):
        a = -0.6 + k * 0.3
        tx, ty = x + math.sin(a) * 70 * s, y - math.cos(a) * 90 * s
        pen.line([(x, y), (tx, ty)], w=3, col=rgb("#3a5a3a"))
        pen.circle(tx, ty, 14 * s, w=2, fill=rgb(["#c84a4a", "#e8c860", "#e8e2d8"][k % 3]))


def p_lantern(pen, x, y, s, t):
    glow(pen.c, x, y, 160 * s, (1, 0.85, 0.5), 0.5 + 0.1 * math.sin(t * 4))
    rect(pen, x - 18 * s, y - 25 * s, 36 * s, 50 * s, (1, 0.88, 0.6), lw=3)


def p_board(pen, x, y, t, rows=4):  # табло отправлений
    c = pen.c
    for r_ in range(rows):
        flick = (int(t * 3) + r_) % 5 == 0
        c.set_source_rgba(0.95, 0.75 if not flick else 0.4, 0.3, 0.85)
        c.rectangle(x, y + r_ * 34, 620, 18)
        c.fill()


def p_calendar_pages(pen, t, n=7):
    c = pen.c
    for k in range(n):
        u = (t * 0.25 + k / n) % 1
        px = 200 + u * 1700
        py = 300 + math.sin(u * 9 + k) * 120 + k * 40
        c.save()
        c.translate(px, py)
        c.rotate(u * 6 + k)
        rect(pen, -40, -50, 80, 100, rgb("#e8e4d6"), lw=2)
        c.restore()


def p_trapdoor(pen, x, y, w=300):
    pen.line([(x - w / 2, y), (x + w / 2, y), (x + w / 2 - 40, y + 60), (x - w / 2 + 40, y + 60)], w=4, fill=(0.03, 0.03, 0.03), close=True)


def p_map(pen, x, y, w=700, h=420, t=0, route=True):
    rect(pen, x - w / 2, y - h / 2, w, h, rgb("#d8ccaa"), lw=4)
    pen.hatch(x - w / 2, y - h / 2, x + w / 2, y + h / 2, step=40, ang=0.3, alpha=0.15)
    for k in range(4):
        pen.line([(x - w / 2, y - h / 2 + (k + 1) * h / 5), (x + w / 2, y - h / 2 + (k + 0.6) * h / 5)], w=2, alpha=0.4)
    if route:
        u = min(1, t / 3)
        pts = [(x - w * 0.4 + i / 20 * w * 0.8 * u, y + h * 0.3 - math.sin(i / 20 * 3.2) * h * 0.4 * u) for i in range(21)]
        c = pen.c
        c.set_dash([10, 10])
        pen.line(pts, w=4, col=rgb("#a03020"), j=0.3)
        c.set_dash([])
        pen.circle(*pts[0], 12, fill=rgb("#3a5a8a"))
        pen.circle(*pts[-1], 12, fill=rgb("#a03020"))


def p_radio(pen, x, y, t, waves=True):
    rect(pen, x - 110, y - 120, 220, 120, rgb("#6a4a30"))
    pen.circle(x - 45, y - 60, 35, w=3, fill=rgb("#3a2a20"))
    pen.circle(x + 55, y - 60, 15, w=3, fill=rgb("#c8b070"))
    if waves:
        for k in range(3):
            r = 60 + ((t * 80 + k * 40) % 120)
            c = pen.c
            c.set_source_rgba(0.9, 0.9, 0.85, max(0, 0.6 - r / 200))
            c.set_line_width(3)
            c.arc(x, y - 60, r, -0.6, 0.6); c.stroke()


def p_steer(pen, x, y, r, t):
    a = math.sin(t * 1.2) * 0.6
    pen.circle(x, y, r, w=r * 0.12, fill=None, col=rgb("#6a4a2a"))
    for k in range(3):
        aa = a + k * 2 * math.pi / 3
        pen.line([(x, y), (x + math.cos(aa) * r, y + math.sin(aa) * r)], w=r * 0.08, col=rgb("#6a4a2a"))


def p_chess(pen, x, y, t):
    for i in range(4):
        for j in range(8):
            if (i + j) % 2:
                pen.c.set_source_rgba(0.15, 0.15, 0.15, 0.9)
                pen.c.rectangle(x + j * 60, y + i * 30, 60, 30)
                pen.c.fill()
    rect(pen, x, y, 480, 120, None, lw=4)
    u = min(1, t / 2)
    px = x + 210 + u * 0
    py = y + 75 - u * 30
    pen.line([(px - 18, py), (px + 18, py), (px + 10, py - 30), (px, py - 60), (px - 10, py - 30)], w=3, fill=rgb("#e8e2d0"), close=True)


def p_anvil(pen, x, y, t):
    pen.line([(x - 160, y - 120), (x + 120, y - 120), (x + 160, y - 160), (x + 160, y - 120), (x + 80, y - 80), (x + 60, y), (x - 60, y), (x - 80, y - 80), (x - 160, y - 100)], w=4, fill=rgb("#33363a"), close=True)
    hot = 0.6 + 0.4 * math.sin(t * 6)
    rect(pen, x - 40, y - 140, 80, 20, (1, 0.5 * hot + 0.3, 0.1), lw=2)
    c = pen.c
    ph = (t * 1.5) % 1
    if ph < 0.35:
        r = random.Random(int(t * 1.5))
        for k in range(14):
            a = r.uniform(-3, 0)
            d = ph * r.uniform(200, 420)
            c.set_source_rgba(1, 0.75, 0.3, 1 - ph * 2.5)
            c.arc(x + math.cos(a) * d, y - 140 + math.sin(a) * d, 4, 0, 6.3)
            c.fill()


def p_scroll(pen, x, y, t):
    h = 120 + min(1, t / 2) * 260
    rect(pen, x - 110, y, 220, h, rgb("#e8e0c8"), lw=3)
    for k in range(int(h / 26) - 1):
        pen.line([(x - 80, y + 24 + k * 26), (x + 80 - (k % 3) * 30, y + 24 + k * 26)], w=2, alpha=0.5)
    pen.circle(x - 110, y, 16, fill=rgb("#c8b890"))
    pen.circle(x + 110, y, 16, fill=rgb("#c8b890"))


def p_cloudpet(pen, x, y, s, t, bright=0.0):
    k = 1 + 0.05 * math.sin(t * 2.5)
    yy = y + math.sin(t * 2) * 8
    col = mix(rgb("#7a7e84"), (0.95, 0.92, 0.8), bright)
    for (dx, dy, r) in ((-30, 0, 34), (0, -18, 42), (32, 0, 32)):
        pen.circle(x + dx * s * k, yy + dy * s * k, r * s * k, w=3, fill=col)
    pen.circle(x - 12 * s, yy - 10 * s, 4 * s, w=0, fill=INK)
    pen.circle(x + 14 * s, yy - 10 * s, 4 * s, w=0, fill=INK)


def p_clockdog(pen, x, y, s, t):
    step = math.sin(t * 8)
    rect(pen, x - 70 * s, y - 90 * s, 140 * s, 50 * s, rgb("#c8a060"))
    for k, lx in enumerate((-55, -25, 25, 55)):
        sw = step * (1 if k % 2 else -1) * 12 * s
        pen.line([(x + lx * s, y - 42 * s), (x + lx * s + sw, y)], w=5)
    p_clock(pen, x + 90 * s, y - 110 * s, 42 * s, t * 3)
    pen.line([(x - 70 * s, y - 80 * s), (x - 100 * s, y - 110 * s + step * 6)], w=4)


def p_photo(pen, x, y, t):
    rect(pen, x - 200, y - 150, 400, 300, rgb("#c8bc9a"), lw=8, col=rgb("#5a4030"))
    figure(pen, {"x": (x - 30) / W, "y": (y + 120) / H, "s": 0.45, "pose": "stand", "outfit": "kid", "mood": "neutral"}, t)
    figure(pen, {"x": (x + 80) / W, "y": (y + 120) / H, "s": 0.6, "pose": "stand", "outfit": "suit", "mood": "neutral"}, t)


def p_sound(pen, x, y, r, t):
    c = pen.c
    for k in range(5):
        rr = r + ((t * 90 + k * 30) % 150)
        c.set_source_rgba(0.9, 0.9, 0.85, max(0, 0.7 - (rr - r) / 150))
        c.set_line_width(3)
        pts = [(x + rr * math.cos(a), y + rr * math.sin(a) + 6 * math.sin(a * 9 + t * 8)) for a in np.linspace(0, 6.3, 60)]
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.stroke()


def p_tower(pen, x, y, t):
    for r_ in range(16):
        for k in range(4):
            rect(pen, x - 160 + k * 80 + (40 if r_ % 2 else 0), y - (r_ + 1) * 46, 76, 42, rgb("#8a4a34"), lw=2)


def p_box(pen, x, y, s=1.0):
    rect(pen, x - 60 * s, y - 80 * s, 120 * s, 80 * s, rgb("#a8845a"))
    pen.line([(x - 60 * s, y - 60 * s), (x + 60 * s, y - 60 * s)], w=2)


def p_watch_big(pen, x, y, r, t, sector=False):
    rect(pen, x - r * 0.45, y - r * 2.1, r * 0.9, r * 4.2, rgb("#4a3424"), lw=4)
    p_clock(pen, x, y, r, t * 1.0, hh=6.75)
    if sector:
        c = pen.c
        c.set_source_rgba(1, 0.8, 0.4, 0.35 + 0.15 * math.sin(t * 3))
        c.move_to(x, y)
        c.arc(x, y, r * 0.85, -math.pi / 2, -math.pi / 2 + 0.52)
        c.close_path()
        c.fill()


def p_brain(pen, x, y, s, t):
    for k in range(9):
        a = k / 9 * math.pi * 2
        pen.circle(x + math.cos(a) * 70 * s, y + math.sin(a) * 50 * s, 48 * s, w=3, fill=rgb("#d89a9a"))
    pen.circle(x, y, 60 * s, w=3, fill=rgb("#d89a9a"))
    glow(pen.c, x, y, 260 * s, (1, 1, 0.9), 0.15 + 0.08 * math.sin(t * 2))


def p_keys(pen, x, y, s=1.0):
    pen.circle(x, y, 18 * s, w=3)
    for k in range(3):
        a = 0.6 + k * 0.5
        ex, ey = x + math.cos(a) * 70 * s, y + math.sin(a) * 70 * s
        pen.line([(x + math.cos(a) * 18 * s, y + math.sin(a) * 18 * s), (ex, ey)], w=5 * s, col=rgb("#c8a850"))


def p_train(pen, x, y, lit=True):
    rect(pen, x, y - 300, 900, 280, rgb("#3a4a52"), lw=5)
    for k in range(5):
        rect(pen, x + 40 + k * 170, y - 260, 120, 100, rgb("#e8d090") if lit else rgb("#1a1e20"), lw=3)


def p_shelf_items(pen, x, y):
    rect(pen, x - 200, y, 400, 20, rgb("#4a3a2c"))
    for k in range(8):
        rect(pen, x - 190 + k * 48, y - 100, 38, 100, rgb(["#6a3a30", "#3d5a52", "#5a5a3a", "#4a4a5a"][k % 4]), lw=2)


def p_sun(pen, x, y, r, t):
    glow(pen.c, x, y, r * 5, (1, 0.85, 0.5), 0.5 + 0.05 * math.sin(t))
    pen.circle(x, y, r, w=3, fill=(1, 0.92, 0.7))


PROPS = {
    "clock": lambda pen, p, t: p_clock(pen, p["x"] * W, p["y"] * H, p.get("r", 90), t, p.get("speed", 1.0), p.get("hh", 6.75)),
    "cup": lambda pen, p, t: p_cup(pen, p["x"] * W, p["y"] * H, p.get("s", 1), t, p.get("steam", True)),
    "table": lambda pen, p, t: p_table(pen, p["x"] * W, p["y"] * H, p.get("w", 420), p.get("h", 200)),
    "chair": lambda pen, p, t: p_chair(pen, p["x"] * W, p["y"] * H, p.get("face", 1), p.get("s", 1)),
    "bench": lambda pen, p, t: p_bench(pen, p["x"] * W, p["y"] * H, p.get("w", 420)),
    "door": lambda pen, p, t: p_door(pen, p["x"] * W, p["y"] * H, p.get("w", 300), p.get("h", 560), min(1, p.get("open", 0) * (t / 2 if p.get("anim") else 1)), p.get("light", False)),
    "phone": lambda pen, p, t: p_phone(pen, p["x"] * W, p["y"] * H, p.get("s", 1), t, p.get("n", 2)),
    "umbrella": lambda pen, p, t: p_umbrella(pen, p["x"] * W, p["y"] * H, p.get("r", 170)),
    "hourglass": lambda pen, p, t: p_hourglass(pen, p["x"] * W, p["y"] * H, p.get("s", 1), t, p.get("hearts", False)),
    "gears": lambda pen, p, t: p_gears(pen, p["x"] * W, p["y"] * H, p.get("r", 120), t),
    "qcloud": lambda pen, p, t: p_qcloud(pen, p["x"] * W, p["y"] * H, p.get("s", 1), t),
    "bricks": lambda pen, p, t: p_bricks(pen, p["x"] * W, p["y"] * H, p.get("n", 12) + (t * p.get("grow", 0)), p.get("bw", 90), p.get("bh", 40), p.get("cols", 6), p.get("stairs", False)),
    "mirror": lambda pen, p, t: p_mirror(pen, p["x"] * W, p["y"] * H, p.get("w", 420), p.get("h", 560)),
    "lamp": lambda pen, p, t: p_lamp(pen, p["x"] * W, p["y"] * H, p.get("h", 420)),
    "book": lambda pen, p, t: p_book(pen, p["x"] * W, p["y"] * H, p.get("s", 1)),
    "gift": lambda pen, p, t: p_gift(pen, p["x"] * W, p["y"] * H, p.get("s", 1), t),
    "flowers": lambda pen, p, t: p_flowers(pen, p["x"] * W, p["y"] * H, p.get("s", 1)),
    "lantern": lambda pen, p, t: p_lantern(pen, p["x"] * W, p["y"] * H, p.get("s", 1), t),
    "board": lambda pen, p, t: p_board(pen, p["x"] * W, p["y"] * H, t),
    "pages": lambda pen, p, t: p_calendar_pages(pen, t),
    "trapdoor": lambda pen, p, t: p_trapdoor(pen, p["x"] * W, p["y"] * H, p.get("w", 300)),
    "map": lambda pen, p, t: p_map(pen, p["x"] * W, p["y"] * H, p.get("w", 700), p.get("h", 420), t),
    "radio": lambda pen, p, t: p_radio(pen, p["x"] * W, p["y"] * H, t, t < p.get("off", 99)),
    "steer": lambda pen, p, t: p_steer(pen, p["x"] * W, p["y"] * H, p.get("r", 80), t),
    "chess": lambda pen, p, t: p_chess(pen, p["x"] * W, p["y"] * H, t),
    "anvil": lambda pen, p, t: p_anvil(pen, p["x"] * W, p["y"] * H, t),
    "scroll": lambda pen, p, t: p_scroll(pen, p["x"] * W, p["y"] * H, t),
    "cloudpet": lambda pen, p, t: p_cloudpet(pen, p["x"] * W, p["y"] * H, p.get("s", 1), t, min(1, t / 3) if p.get("brighten") else 0),
    "clockdog": lambda pen, p, t: p_clockdog(pen, (p["x"] + p.get("vx", 0) * t) * W, p["y"] * H, p.get("s", 1), t),
    "photo": lambda pen, p, t: p_photo(pen, p["x"] * W, p["y"] * H, t),
    "sound": lambda pen, p, t: p_sound(pen, p["x"] * W, p["y"] * H, p.get("r", 140), t),
    "tower": lambda pen, p, t: p_tower(pen, p["x"] * W, p["y"] * H, t),
    "box": lambda pen, p, t: p_box(pen, p["x"] * W, p["y"] * H, p.get("s", 1)),
    "watch": lambda pen, p, t: p_watch_big(pen, p["x"] * W, p["y"] * H, p.get("r", 200), t, p.get("sector", False)),
    "brain": lambda pen, p, t: p_brain(pen, p["x"] * W, p["y"] * H, p.get("s", 1), t),
    "keys": lambda pen, p, t: p_keys(pen, p["x"] * W, p["y"] * H, p.get("s", 1)),
    "train": lambda pen, p, t: p_train(pen, p["x"] * W, p["y"] * H),
    "shelf": lambda pen, p, t: p_shelf_items(pen, p["x"] * W, p["y"] * H),
    "sun": lambda pen, p, t: p_sun(pen, p["x"] * W, p["y"] * H, p.get("r", 80), t),
    "trafficlight": lambda pen, p, t: (rect(pen, p["x"] * W - 30, p["y"] * H - 200, 60, 160, rgb("#1a1a1a")), [pen.circle(p["x"] * W, p["y"] * H - 170 + k * 50, 18, fill=((0.3, 0.9, 0.4) if k == 2 else (0.25, 0.25, 0.25))) for k in range(3)], pen.line([(p["x"] * W, p["y"] * H - 40), (p["x"] * W, p["y"] * H + 300)], w=8)),
    "glowspot": lambda pen, p, t: glow(pen.c, p["x"] * W, p["y"] * H, p.get("r", 120), (1, 0.85, 0.5), 0.55 + 0.1 * math.sin(t * 3)),
}


# ---------------------------------------------------------------- figure
OUTFITS = {
    "hero": {"coat": "#3c4044", "scarf": "#2e6e6a", "len": 1.15},
    "hoodie": {"coat": "#5a6066", "hood": True, "len": 0.95},
    "suit": {"coat": "#2a2c30", "tie": "#7a2a2a", "len": 1.0},
    "pajama": {"coat": "#6a7a9a", "len": 0.95, "stripes": True},
    "apron": {"coat": "#e2ded0", "len": 1.2},
    "kid": {"coat": "#3a5a7a", "len": 0.9, "backpack": True},
    "blouse": {"coat": "#8a4a5a", "len": 1.0},
    "tweed": {"coat": "#6a5a40", "len": 1.0},
    "sweater": {"coat": "#4a5a4a", "len": 0.95},
    "trunks": {"coat": None, "len": 0.5},
    "black": {"coat": None},
}


def limb(pen, x, y, L, a1, a2, face, w, rim):
    """Двухзвенная конечность от (x,y). Углы от вертикали вниз, + — вперёд по направлению взгляда."""
    x1 = x + math.sin(a1) * L * face
    y1 = y + math.cos(a1) * L
    x2 = x1 + math.sin(a1 + a2) * L * face
    y2 = y1 + math.cos(a1 + a2) * L
    if rim:
        pen.line([(x, y), (x1, y1), (x2, y2)], w=w * 2.2, col=(0.82, 0.82, 0.78), alpha=0.22, j=0.6)
    pen.line([(x, y), (x1, y1), (x2, y2)], w=w, j=0.6)
    return x2, y2


def pose_angles(pose, t, f, act):
    """Возвращает словарь углов: arm L/R (верх, низ), leg L/R, наклон туловища, наклон головы, подъём головы."""
    s = math.sin
    br = 0.015 * s(t * 2.2)  # дыхание
    A = dict(al=(0.15, -0.1), ar=(-0.12, -0.1), ll=(0.08, 0.0), lr=(-0.08, 0.0), lean=br, tilt=0.0, sit=False, lie=False, bob=0.0)
    if pose == "walk" or pose == "run":
        k = 1.0 if pose == "walk" else 1.7
        sp = 5.5 if pose == "walk" else 9
        ph = t * sp
        A["ll"] = (0.38 * k * s(ph), 0.25 * max(0, -s(ph + 0.6)) * 1.6)
        A["lr"] = (-0.38 * k * s(ph), 0.25 * max(0, s(ph + 0.6)) * 1.6)
        A["al"] = (-0.35 * k * s(ph), -0.3 * k)
        A["ar"] = (0.35 * k * s(ph), -0.3 * k)
        A["bob"] = abs(s(ph)) * 6 * k
        A["lean"] = 0.04 if pose == "walk" else 0.18
    elif pose in ("sit", "sip", "write", "think_sit", "watch_sit", "phone_sit"):
        A["sit"] = True
        A["ll"] = (1.5, -1.45)
        A["lr"] = (1.4, -1.35)
        A["al"] = (0.6, -0.6)
        A["ar"] = (0.5, -0.5)
        if pose == "sip":
            u = (s(t * 0.9) + 1) / 2
            A["al"] = (0.4 + 0.5 * u, -1.6 - 0.6 * u)
            A["tilt"] = -0.05 * u
        if pose == "write":
            A["al"] = (0.9, -0.5 + 0.12 * s(t * 9))
            A["ar"] = (0.8, -0.6)
            A["tilt"] = 0.18
        if pose == "think_sit":
            A["al"] = (0.5, -2.4)
            A["tilt"] = 0.08
        if pose == "watch_sit":
            A["al"] = (0.8, -1.7)
            A["tilt"] = 0.2
        if pose == "phone_sit":
            A["al"] = (0.7, -1.5)
            A["ar"] = (0.6, -1.4)
            A["tilt"] = 0.2
    elif pose == "watch":
        u = min(1, t / 0.8)
        A["al"] = (0.15 + 0.75 * u, -0.1 - 1.6 * u)
        A["tilt"] = 0.18 * u
    elif pose == "think":
        A["al"] = (0.35, -2.45)
        A["tilt"] = 0.06 + 0.02 * s(t)
    elif pose == "shrug":
        u = (s(t * 2.4) + 1) / 2
        A["al"] = (0.3 + 0.2 * u, -1.4)
        A["ar"] = (-0.3 - 0.2 * u, -1.4)
        A["tilt"] = 0.05 * s(t * 2.4)
    elif pose == "wave":
        A["al"] = (2.5, 0.3 * s(t * 7))
    elif pose == "point":
        A["al"] = (1.5, 0.0)
    elif pose == "hold":
        A["al"] = (0.9, -0.9)
        A["ar"] = (0.8, -0.9)
    elif pose == "carry":
        A["al"] = (0.7, -1.0)
        A["ar"] = (0.6, -1.0)
    elif pose == "reach":
        u = min(1, t / 1.2)
        A["al"] = (0.3 + 1.0 * u, -0.2)
        A["lean"] = 0.08 * u
    elif pose == "ears":
        A["al"] = (2.6, 0.9)
        A["ar"] = (-2.6, -0.9)
    elif pose == "lie":
        A["lie"] = True
    elif pose == "hunch":
        A["lean"] = 0.35
        A["al"] = (0.5, -1.2)
        A["ar"] = (0.4, -1.3)
        A["tilt"] = 0.3
    elif pose == "hands_hips":
        A["al"] = (0.6, -2.0)
        A["ar"] = (-0.6, 2.0)
    elif pose == "stretch":
        u = (s(t * 1.5) + 1) / 2
        A["al"] = (2.8 * u + 0.2, 0)
        A["ar"] = (-2.8 * u - 0.2, 0)
    elif pose == "hammer":
        u = (t * 1.5) % 1
        A["al"] = (2.4 - 2.0 * min(1, u * 3), -0.3)
    elif pose == "swim":
        A["al"] = (1.5 + 0.3 * s(t * 2), 0)
        A["ar"] = (-1.5 - 0.3 * s(t * 2), 0)
    elif pose == "tie":
        A["sit"] = True
        A["lean"] = 0.6
        A["ll"] = (1.6, -2.0)
        A["lr"] = (0.4, 0.0)
        A["al"] = (1.4, -0.3 + 0.2 * s(t * 6))
        A["ar"] = (1.3, -0.2)
        A["tilt"] = 0.3
    return A


def figure(pen, a, t):
    c = pen.c
    face = a.get("face", 1)
    s = a.get("s", 1.0) * H * 0.45 / 3.6  # u: рост ≈ 3.6u
    x = (a["x"] + a.get("vx", 0) * t) * W
    y = a["y"] * H
    pose = a.get("pose", "stand")
    A = pose_angles(pose, t + a.get("ph", 0), face, a)
    outfit = OUTFITS.get(a.get("outfit", "hero"), OUTFITS["hero"])
    lw = max(3, 0.11 * s)
    rim = a.get("rim", True)
    if A["lie"]:
        hip = (x, y - 0.4 * s)
        neck = (x - 1.4 * s * face, y - 0.55 * s)
        limb(pen, *hip, 0.7 * s, 1.5, 0.1, face * -1, lw, rim)
        limb(pen, *hip, 0.7 * s, 1.6, -0.1, face * -1, lw, rim)
        pen.line([hip, neck], w=lw * 1.2)
        if outfit.get("coat"):
            pen.line([(hip[0] + 0.1 * s * face, hip[1] - 0.2 * s), (neck[0], neck[1] - 0.25 * s), (neck[0], neck[1] + 0.2 * s), (hip[0], hip[1] + 0.2 * s)], w=3, fill=rgb(outfit["coat"]), close=True)
        limb(pen, neck[0] + 0.2 * s * face, neck[1], 0.55 * s, -1.2, -1.3, face, lw, rim)
        head(pen, neck[0] - 0.55 * s * face, neck[1] - 0.45 * s, s * 0.62, a, t, A, face)
        return
    bob = A["bob"]
    if A["sit"]:
        hip = (x, y - 1.25 * s)
    else:
        hip = (x, y - 1.35 * s - bob)
    lean = A["lean"]
    tl = 1.25 * s
    neck = (hip[0] + math.sin(lean) * tl * face, hip[1] - math.cos(lean) * tl)
    sh = (neck[0] + math.sin(lean) * 0.12 * s * face, neck[1] + 0.12 * s)
    # руки за телом (дальняя)
    far_arm = limb(pen, *sh, 0.58 * s, *A["ar"], face, lw * 0.95, rim)
    # ноги
    legL = A["ll"]
    legR = A["lr"]
    fL = limb(pen, hip[0] - 0.05 * s * face, hip[1], 0.66 * s, legR[0], legR[1], face, lw, rim)
    fR = limb(pen, hip[0] + 0.05 * s * face, hip[1], 0.66 * s, legL[0], legL[1], face, lw, rim)
    for fx, fy in (fL, fR):
        pen.line([(fx - 0.04 * s * face, fy), (fx + 0.16 * s * face, fy)], w=lw * 1.5)
    # туловище
    pen.line([hip, neck], w=lw * 1.15)
    coat = outfit.get("coat")
    if coat:
        L = outfit.get("len", 1.0)
        hw = 0.26 * s
        bx, by = hip[0], hip[1] + 0.2 * s * (L - 0.6)
        if A["sit"]:
            pts = [(neck[0] - hw * 0.8, neck[1] + 0.05 * s), (neck[0] + hw * 0.8, neck[1] + 0.05 * s), (hip[0] + hw, hip[1]), (hip[0] + 0.55 * s * face + hw * 0.3, hip[1] + 0.05 * s), (hip[0] - hw, hip[1] + 0.1 * s)]
        else:
            pts = [(neck[0] - hw * 0.8, neck[1] + 0.05 * s), (neck[0] + hw * 0.8, neck[1] + 0.05 * s), (bx + hw * 1.15, by), (bx - hw * 1.15, by)]
        pen.line(pts, w=3, fill=rgb(coat), close=True)
        if outfit.get("stripes"):
            for k in range(3):
                pen.line([(neck[0] - hw * 0.7, neck[1] + (k + 1) * 0.3 * s), (neck[0] + hw * 0.7, neck[1] + (k + 1) * 0.3 * s)], w=3, col=rgb("#e8e8e0"))
        if outfit.get("tie"):
            pen.line([(neck[0], neck[1] + 0.05 * s), (neck[0] + 0.05 * s, neck[1] + 0.4 * s), (neck[0], neck[1] + 0.5 * s), (neck[0] - 0.05 * s, neck[1] + 0.4 * s)], w=2, fill=rgb(outfit["tie"]), close=True)
        if outfit.get("backpack"):
            rect(pen, neck[0] - 0.55 * s * face - 0.15 * s, neck[1] + 0.1 * s, 0.32 * s, 0.6 * s, rgb("#a8743a"))
        if outfit.get("scarf"):
            pen.line([(neck[0] - 0.22 * s, neck[1] - 0.02 * s), (neck[0] + 0.22 * s, neck[1] - 0.02 * s)], w=0.14 * s, col=rgb(outfit["scarf"]))
            wind = a.get("wind", 0)
            sx = neck[0] + 0.1 * s * face
            tail = [(sx, neck[1]), (sx - 0.1 * s * face - wind * s * 0.6 * (1 + 0.2 * math.sin(t * 9)), neck[1] + 0.45 * s - wind * s * 0.3 + 0.05 * s * math.sin(t * 9))]
            pen.line(tail, w=0.11 * s, col=rgb(outfit["scarf"]))
        if outfit.get("hood"):
            pen.line([(neck[0] - 0.3 * s * face, neck[1] + 0.05 * s), (neck[0] - 0.4 * s * face, neck[1] - 0.25 * s)], w=0.12 * s, col=rgb(coat))
    # голова
    hx = neck[0] + math.sin(lean + A["tilt"]) * 0.55 * s * face
    hy = neck[1] - math.cos(lean + A["tilt"]) * 0.68 * s
    head(pen, hx, hy, s * 0.7, a, t, A, face)
    # ближняя рука (поверх)
    hand = limb(pen, *sh, 0.58 * s, *A["al"], face, lw, rim)
    pen.circle(*hand, 0.075 * s, w=2, fill=INK)
    pen.circle(*far_arm, 0.07 * s, w=2, fill=INK)
    held = a.get("prop")
    if held:
        hx2, hy2 = hand
        if held == "cup":
            p_cup(pen, hx2 + 0.1 * s * face, hy2 + 0.1 * s, s / 140, t, True)
        elif held == "phone":
            p_phone(pen, hx2 + 0.05 * s * face, hy2 - 0.1 * s, s / 160, t)
        elif held == "book":
            p_book(pen, hx2 + 0.1 * s * face, hy2 + 0.05 * s, s / 110)
        elif held == "umbrella":
            pen.line([(hx2, hy2), (hx2, hy2 - 2.4 * s)], w=lw * 0.8)
            p_umbrella(pen, hx2, hy2 - 2.4 * s, 1.5 * s)
        elif held == "flowers":
            p_flowers(pen, hx2, hy2, s / 120)
        elif held == "gift":
            p_gift(pen, hx2 + 0.1 * s * face, hy2 + 0.3 * s, s / 140, t)
        elif held == "keys":
            p_keys(pen, hx2, hy2, s / 140)
        elif held == "lantern":
            p_lantern(pen, hx2 + 0.1 * s * face, hy2 + 0.1 * s, s / 140, t)
        elif held == "box":
            p_box(pen, hx2 - 0.1 * s * face, hy2 + 0.3 * s, s / 120)
        elif held == "map":
            rect(pen, hx2 - 0.3 * s, hy2 - 0.4 * s, 0.6 * s, 0.45 * s, rgb("#d8ccaa"), lw=3)
        elif held == "hourglass":
            p_hourglass(pen, hx2, hy2 - 0.2 * s, s / 400, t)
        elif held == "brick":
            rect(pen, hx2 - 0.2 * s, hy2 - 0.15 * s, 0.4 * s, 0.18 * s, rgb("#8a4a34"), lw=3)
        elif held == "hammer":
            pen.line([(hx2, hy2), (hx2 + 0.5 * s * face, hy2 - 0.1 * s)], w=lw)
            rect(pen, hx2 + 0.45 * s * face - 0.08 * s, hy2 - 0.25 * s, 0.16 * s, 0.3 * s, rgb("#3a3a3a"), lw=3)
        elif held == "ball":
            pen.circle(hx2 + 0.15 * s * face, hy2, 0.22 * s, w=3, fill=(0.92, 0.92, 0.88))
        elif held == "watchup":
            pass


def head(pen, hx, hy, r, a, t, A, face):
    c = pen.c
    skin = rgb(a.get("skin", "#ecebe2"))
    if a.get("dark"):
        skin = rgb("#141516")
    pen.circle(hx, hy, r * 1.04, w=0, fill=(0.85, 0.85, 0.8), alpha=0.18)  # ореол
    pen.circle(hx, hy, r, w=max(3, r * 0.06), fill=skin, j=r * 0.012)
    # тень-полумесяц и штриховка
    if not a.get("dark"):
        c.save()
        c.arc(hx, hy, r * 0.97, 0, 2 * math.pi)
        c.clip()
        g = cairo.RadialGradient(hx - r * 0.35 * face, hy - r * 0.35, r * 0.2, hx, hy, r * 1.05)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.0)
        g.add_color_stop_rgba(0.75, 0.3, 0.3, 0.3, 0.08)
        g.add_color_stop_rgba(1, 0.2, 0.2, 0.2, 0.45)
        c.set_source(g)
        c.paint()
        c.restore()
        c.save()
        c.arc(hx, hy, r * 0.97, 0, 6.3)
        c.clip()
        c.new_path()
        c.arc(hx - r * 0.25 * face, hy + r * 0.35, r * 0.85, 0, 6.3)
        c.clip()
        pen.hatch(hx - r, hy - r, hx + r, hy + r, step=max(5, r * 0.085), ang=0.9, w=1.2, alpha=0.28)
        c.restore()
    mood = a.get("mood", "neutral")
    look = a.get("look", (0.25, 0.0))
    ex = hx + r * 0.22 * face
    ey = hy - r * 0.02
    gap = r * 0.36
    ew, eh = r * 0.2, r * 0.16
    # моргание
    bt = (t + a.get("ph", 0) * 3.1) % 3.7
    blink = bt < 0.12
    lid = {"neutral": 0.35, "sad": 0.45, "tired": 0.55, "smile": 0.3, "worried": 0.2, "calm": 0.6, "smug": 0.5, "angry": 0.4, "closed": 1.0}.get(mood, 0.35)
    if blink:
        lid = 1.0
    eyecol = (0.98, 0.98, 0.95) if not a.get("dark") else (0.95, 0.95, 0.9)
    for k, dx in enumerate((-gap / 2, gap / 2)):
        cx = ex + dx
        if a.get("dark"):
            c.set_source_rgba(1, 1, 1, 0.9)
            c.save(); c.translate(cx, ey); c.scale(ew, eh * 0.6); c.arc(0, 0, 1, 0, 6.3); c.restore(); c.fill()
            continue
        c.save(); c.translate(cx, ey); c.scale(ew, eh); c.arc(0, 0, 1, 0, 6.3); c.restore()
        c.set_source_rgb(*eyecol); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(max(2, r * 0.03)); c.stroke()
        if lid < 1:
            c.save(); c.translate(cx, ey); c.scale(ew, eh); c.arc(0, 0, 0.98, 0, 6.3); c.restore(); c.save(); c.clip()
            px = cx + look[0] * ew * 0.6 * face
            py = ey + look[1] * eh * 0.6 + eh * 0.15
            c.set_source_rgb(*INK); c.arc(px, py, eh * 0.55, 0, 6.3); c.fill()
            c.set_source_rgb(1, 1, 1); c.arc(px - eh * 0.18, py - eh * 0.2, eh * 0.15, 0, 6.3); c.fill()
            c.restore()
        # веко
        c.save(); c.translate(cx, ey); c.scale(ew, eh); c.arc(0, 0, 1.02, 0, 6.3); c.restore(); c.save(); c.clip()
        c.set_source_rgb(*mix(skin, (0, 0, 0), 0.12))
        c.rectangle(cx - ew * 1.2, ey - eh * 1.2, ew * 2.4, eh * 2.4 * lid)
        c.fill()
        c.restore()
        pen.line([(cx - ew * 1.05, ey - eh + eh * 2 * lid), (cx + ew * 1.05, ey - eh + eh * 2 * lid)], w=max(2.5, r * 0.04), j=0.3)
        # брови
        tilt = {"sad": 0.35, "worried": 0.45, "angry": -0.4, "smug": -0.2, "tired": 0.15}.get(mood, 0.0)
        side = -1 if k == 0 else 1
        by = ey - eh * 1.9
        inner = by - side * face * tilt * eh * 0.0 + (tilt * eh if side * face < 0 else 0)
        bx0, bx1 = cx - ew * 0.9, cx + ew * 0.9
        y0 = by + (tilt * eh * 0.9 if (side * face) > 0 else -tilt * eh * 0.9) * 0
        if mood in ("sad", "worried", "tired"):
            yin, yout = by - tilt * eh, by + tilt * eh * 0.4
        elif mood in ("angry", "smug"):
            yin, yout = by - tilt * eh, by + tilt * eh * 0.6
        else:
            yin = yout = by
        if (dx < 0) == (face > 0):
            pen.line([(bx0, yout), (bx1, yin)], w=max(2.5, r * 0.035), j=0.3)
        else:
            pen.line([(bx0, yin), (bx1, yout)], w=max(2.5, r * 0.035), j=0.3)
    # рот
    mx = hx + r * 0.25 * face
    my = hy + r * 0.42
    mw = r * 0.15
    curve = {"smile": 0.6, "sad": -0.5, "worried": -0.35, "tired": -0.15, "smug": 0.45, "calm": 0.25, "angry": -0.4}.get(mood, 0.0)
    if a.get("dark"):
        if mood in ("smile", "smug"):
            c.set_source_rgba(1, 1, 1, 0.9); c.set_line_width(r * 0.05)
            c.arc(mx, my - r * 0.25, r * 0.3, 0.3, math.pi - 0.3); c.stroke()
        return
    pen.line([(mx - mw, my - curve * mw * 0.3), (mx, my + curve * mw * 0.5), (mx + mw, my - curve * mw * 0.3)], w=max(2.5, r * 0.035), j=0.3)
    if a.get("sweat"):
        pen.line([(hx - r * 0.5 * face, hy - r * 0.6), (hx - r * 0.55 * face, hy - r * 0.45)], w=r * 0.05, col=(0.6, 0.8, 0.95))
    if a.get("glasses"):
        for dx in (-gap / 2, gap / 2):
            pen.circle(ex + dx, ey, ew * 1.5, w=max(2, r * 0.03))


# ---------------------------------------------------------------- fx
def fx_rain(c, t, box=None, n=260, a=0.35):
    x0, y0, w, h = box if box else (0, 0, W, H)
    r = random.Random(5)
    c.save()
    c.rectangle(x0, y0, w, h)
    c.clip()
    c.set_source_rgba(0.85, 0.88, 0.9, a)
    c.set_line_width(2)
    for i in range(n):
        sx = r.uniform(0, 1)
        sp = r.uniform(0.9, 1.4)
        yy = ((r.uniform(0, 1) + t * sp * 1.3) % 1.1) * h + y0 - 40
        xx = x0 + sx * w - (yy - y0) * 0.12
        c.move_to(xx, yy)
        c.line_to(xx - 6, yy + 38)
    c.stroke()
    c.restore()


def fx_dust(c, t, cx=960, cy=400, rad=500, n=70):
    r = random.Random(9)
    for i in range(n):
        ang = r.uniform(0, 6.28)
        d = r.uniform(0, rad)
        x = cx + math.cos(ang) * d + math.sin(t * 0.3 + i) * 25
        y = cy + math.sin(ang) * d * 0.7 + ((t * 12 + i * 7) % 60) - 30
        c.set_source_rgba(1, 0.95, 0.8, 0.25 + 0.2 * math.sin(t + i))
        c.arc(x, y, r.uniform(1.5, 3.5), 0, 6.3)
        c.fill()


def fx_leaves(c, t, n=24):
    r = random.Random(4)
    for i in range(n):
        x = (r.uniform(0, 1) * W + math.sin(t * 1.3 + i) * 60) % W
        y = ((r.uniform(0, 1) + t * r.uniform(0.06, 0.12)) % 1) * H
        c.save(); c.translate(x, y); c.rotate(t * 2 + i)
        c.set_source_rgba(0.75, 0.5, 0.15, 0.9)
        c.scale(14, 7); c.arc(0, 0, 1, 0, 6.3); c.restore(); c.fill()


def fx_snow(c, t, n=160, box=None):
    x0, y0, w, h = box if box else (0, 0, W, H)
    r = random.Random(6)
    for i in range(n):
        x = x0 + (r.uniform(0, 1) * w + math.sin(t + i) * 20) % w
        y = y0 + ((r.uniform(0, 1) + t * r.uniform(0.05, 0.1)) % 1) * h
        c.set_source_rgba(1, 1, 1, 0.8)
        c.arc(x, y, r.uniform(2, 4), 0, 6.3)
        c.fill()


def fx_fog(c, t, y=650):
    for k in range(4):
        g = cairo.LinearGradient(0, y - 200, 0, y + 200)
        g.add_color_stop_rgba(0, 1, 1, 1, 0)
        g.add_color_stop_rgba(0.5, 0.9, 0.9, 0.88, 0.16)
        g.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.set_source(g)
        c.rectangle(-200 + (t * 30 * (k + 1)) % 400 - 200, y - 200 + k * 40, W + 400, 400)
        c.fill()


def fx_birds(c, t, n=5):
    for i in range(n):
        x = (300 + i * 260 + t * 120) % (W + 200) - 100
        y = 200 + i * 35 + math.sin(t * 2 + i) * 20
        f = math.sin(t * 10 + i) * 10
        c.set_source_rgb(*INK); c.set_line_width(3)
        c.move_to(x - 18, y - f); c.line_to(x, y); c.line_to(x + 18, y - f); c.stroke()


def fx_flicker(c, t):
    v = 0.08 * (1 if (int(t * 7) % 9 == 0) else 0)
    if v:
        c.set_source_rgba(0, 0, 0, v)
        c.paint()


def fx_light(c, t, x=960):
    c.save()
    c.move_to(x - 120, 0); c.line_to(x + 120, 0); c.line_to(x + 420, H); c.line_to(x - 420, H); c.close_path()
    c.clip()
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, 1, 0.97, 0.85, 0.28 + 0.04 * math.sin(t))
    g.add_color_stop_rgba(1, 1, 0.97, 0.85, 0.02)
    c.set_source(g)
    c.paint()
    c.restore()


def fx_ripples(c, t, x=900, y=700):
    for k in range(4):
        rr = ((t * 60 + k * 50) % 200)
        c.set_source_rgba(1, 1, 1, max(0, 0.5 - rr / 400))
        c.set_line_width(3)
        c.save(); c.translate(x, y); c.scale(1, 0.25); c.arc(0, 0, rr + 60, 0, 6.3); c.restore(); c.stroke()


# ---------------------------------------------------------------- overlays
def make_grain(seed):
    rng = np.random.default_rng(seed)
    n = rng.integers(0, 34, (H, W), dtype=np.uint8)
    a = np.zeros((H, W, 4), dtype=np.uint8)  # тёмные крапинки, premultiplied: rgb=0
    a[..., 3] = n
    s = cairo.ImageSurface.create_for_data(memoryview(np.ascontiguousarray(a)), cairo.FORMAT_ARGB32, W, H)
    return s, a


def make_vignette():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 1.05)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.75)
    c.set_source(g)
    c.paint()
    return s


_GRAIN = None
_VIG = None


def overlays():
    global _GRAIN, _VIG
    if _GRAIN is None:
        _GRAIN = [make_grain(k) for k in range(3)]
        _VIG = make_vignette()
    return _GRAIN, _VIG


# ---------------------------------------------------------------- camera + render
def cam_xform(c, move, u):
    e = 0.5 - 0.5 * math.cos(math.pi * min(1, u))
    z, fx, fy = 1.0, 0.5, 0.5
    if move == "in":
        z = 1.0 + 0.09 * e
    elif move == "out":
        z = 1.09 - 0.09 * e
    elif move == "in_up":
        z = 1.0 + 0.09 * e
        fy = 0.5 - 0.15 * e
    elif move == "pan_right":
        z, fx = 1.08, 0.1 + 0.8 * e
    elif move == "pan_left":
        z, fx = 1.08, 0.9 - 0.8 * e
    elif move == "hold":
        z = 1.0
    ox = (W * z - W) * fx
    oy = (H * z - H) * fy
    c.translate(-ox, -oy)
    c.scale(z, z)


def draw_scene(c, spec, t, frame, bgsurf, zones, u):
    pen = Pen(c, frame)
    c.save()
    cam_xform(c, spec.get("cam", "in"), u)
    c.set_source_surface(bgsurf, 0, 0)
    c.paint()
    fx = spec.get("fx", [])
    if "rain_window" in fx and "window" in zones:
        fx_rain(c, t, zones["window"], n=120, a=0.5)
    if "light" in fx:
        fx_light(c, t, spec.get("light_x", 960))
    for p in spec.get("props_back", []):
        PROPS[p["k"]](pen, p, t)
    for p in spec.get("props", []):
        if not p.get("front"):
            PROPS[p["k"]](pen, p, t)
    for a in spec.get("actors", []):
        figure(pen, a, t)
    for p in spec.get("props", []):
        if p.get("front"):
            PROPS[p["k"]](pen, p, t)
    if "rain" in fx:
        fx_rain(c, t)
    if "snow" in fx:
        fx_snow(c, t)
    if "dust" in fx:
        fx_dust(c, t, *spec.get("dust_at", (960, 420, 520)))
    if "leaves" in fx:
        fx_leaves(c, t)
    if "fog" in fx:
        fx_fog(c, t, spec.get("fog_y", 650))
    if "birds" in fx:
        fx_birds(c, t)
    if "ripples" in fx:
        fx_ripples(c, t, *spec.get("ripple_at", (900, 700)))
    c.restore()
    if "flicker" in fx:
        fx_flicker(c, t)
    tint = spec.get("tint")
    if tint:
        c.set_source_rgba(*rgb(tint[0]), tint[1])
        c.paint()


def render(spec, dur, out, preview_png=None):
    bgsurf, zones = draw_bg(spec.get("bg", "void"))
    grains, vig = overlays()
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    n = max(1, int(round(dur * FPS)))
    if preview_png is not None:
        t = min(dur * 0.6, 2.0)
        draw_scene(c, spec, t, int(t * FPS), bgsurf, zones, t / dur)
        c.set_source_surface(grains[0][0], 0, 0); c.paint_with_alpha(0.5)
        c.set_source_surface(vig, 0, 0); c.paint()
        surf.write_to_png(preview_png)
        return
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", str(out)],
                         stdin=subprocess.PIPE)
    for f in range(n):
        t = f / FPS
        draw_scene(c, spec, t, f, bgsurf, zones, f / max(1, n - 1))
        c.set_source_surface(grains[(f // 2) % 3][0], 0, 0)
        c.paint_with_alpha(0.5)
        c.set_source_surface(vig, 0, 0)
        c.paint()
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    p.wait()
