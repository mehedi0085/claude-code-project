"""Drawings made in code for the Lalbagh film. All are schematic and say so on screen ("প্রতীকী"): none is a
survey, a portrait or a copy of a real document."""
import math

import skia

from engine import (HILITE, Item, draw_label, draw_pin, draw_text, drop_anim, ease_in_out, ease_out_cubic, paint, paper_fill,
                    partial_path, ramp)

INK, CREAM = (40, 34, 28), (236, 224, 196)
BRICK, BRICK2, RIVER, GREEN, GOLD = (178, 84, 48), (206, 116, 72), (74, 132, 146), (116, 138, 82), (206, 164, 72)
RED, NIGHT = (190, 30, 24), (20, 24, 34)
R = skia.Rect.MakeXYWH


def lvl(keys, t, dur=0.5):
    """Value that eases from key to key: [(time, value), ...], 0 before the first."""
    v = 0.0
    for tk, vk in keys:
        v += (vk - v) * ease_in_out(ramp(t, tk, dur))
    return v


def mix(a, b, u):
    return tuple(int(p + (q - p) * u) for p, q in zip(a, b))


def arch(x, y, w, h):
    """Pointed Mughal arch standing on (x, y), w wide and h high."""
    p = skia.Path(); s = h * 0.55
    p.moveTo(x - w / 2, y); p.lineTo(x - w / 2, y - s)
    p.cubicTo(x - w / 2, y - h * 0.8, x - w * 0.2, y - h * 0.9, x, y - h)
    p.cubicTo(x + w * 0.2, y - h * 0.9, x + w / 2, y - h * 0.8, x + w / 2, y - s)
    p.lineTo(x + w / 2, y); p.close()
    return p


def dome(x, y, w, h):
    p = skia.Path(); p.moveTo(x - w / 2, y)
    p.cubicTo(x - w * 0.68, y - h * 0.5, x - w * 0.2, y - h * 0.8, x, y - h)
    p.cubicTo(x + w * 0.2, y - h * 0.8, x + w * 0.68, y - h * 0.5, x + w / 2, y); p.close()
    return p


class Sheet(Item):
    """A pinned sheet that a drawing sits on; subclasses paint in local units from the middle of the sheet."""
    z = 12
    k = 1.0                                                   # size on the board; the art keeps its own units

    def __init__(self, x, y, w, h, t_in, t_out=None, rot=0.0, rgb=None, note="প্রতীকী", z=None):
        super().__init__(t_in, t_out, z)
        self.x, self.y, self.w, self.h, self.rot, self.rgb, self.note = x, y, w, h, rot, rgb, note

    def bounds(self, res):
        r = max(self.w, self.h) * 0.8 + 300
        return skia.Rect.MakeLTRB(self.x - r, self.y - r, self.x + r, self.y + r)

    def cues(self):
        return [("pop", self.t_in, 0.7, {})]

    def draw(self, c, res, t):
        s, a, lift = drop_anim(t, self.t_in)
        a *= self.fade(t)
        if a <= 0:
            return
        w, h = self.w, self.h
        c.save(); c.translate(self.x, self.y); c.rotate(self.rot + 2 * lift); c.scale(s * self.k, s * self.k)
        off = 18 + 70 * lift
        c.drawRect(R(-w / 2 + off * 0.4, -h / 2 + off, w, h), paint((0, 0, 0), 0.55 * a, blur=22 + 50 * lift))
        if a < 0.999:
            c.saveLayerAlpha(None, int(255 * a))
        else:
            c.save()
        box = R(-w / 2, -h / 2, w, h)
        if self.rgb:
            c.drawRect(box, paint(self.rgb)); c.drawRect(box.makeInset(24, 24), paint(CREAM, 0.35, stroke=8))
        else:
            paper_fill(c, res, box, 1.0, 1.0)
        c.save(); c.clipRect(box)
        self.art(c, res, t)
        c.restore()
        if self.note:
            draw_text(c, res, self.note, w / 2 - 90, -h / 2 + 190, 118, "labelm", CREAM if self.rgb and sum(self.rgb) < 400 else INK, 0.75, 0, "right")
        c.restore()
        draw_pin(c, 0, -h / 2 + 70, r=40)
        c.restore()


class NameCard(Sheet):
    """A name in a Mughal niche, in place of a portrait: no free, verified portrait was found."""

    def __init__(self, x, y, w, name, role, t_in, t_out=None, rot=0.0, size=None):
        super().__init__(x, y, w, w * 1.18, t_in, t_out, rot, note=None)
        self.name, self.role, self.size = name, role, size or w * 0.135

    def art(self, c, res, t):
        w, h = self.w, self.h
        c.drawRect(R(-w / 2, -h / 2, w, h).makeInset(w * 0.05, w * 0.05), paint((150, 60, 40), 0.9, stroke=w * 0.008))
        for k, (rgb, st) in enumerate((((122, 44, 32), None), ((214, 170, 90), w * 0.012))):
            c.drawPath(arch(0, h * 0.4, w * 0.76, h * 0.78), paint(rgb, 1, stroke=st))
        c.drawPath(arch(0, h * 0.37, w * 0.66, h * 0.70), paint((214, 170, 90), 0.5, stroke=w * 0.005))
        for i in range(8):                                                     # rosette in the head of the niche
            c.save(); c.translate(0, -h * 0.12); c.rotate(45 * i)
            c.drawOval(R(-w * 0.018, -w * 0.1, w * 0.036, w * 0.085), paint((214, 170, 90), 0.9)); c.restore()
        draw_text(c, res, self.name, 0, h * 0.13, self.size, "cond", (250, 240, 214), 1, 0.02, "center")
        for i, line in enumerate((self.role,) if isinstance(self.role, str) else self.role):
            draw_text(c, res, line, 0, h * 0.22 + i * w * 0.085, w * 0.066, "labelm", (236, 214, 170), 0.95, 0, "center")


class FortPlan(Sheet):
    """Schematic plan of the fort, north up. level[part] = [(time, 0..1)]: 0.35 is a pencil outline, 1 is built and lit."""
    PARTS = ("wall", "river", "bastions", "mosque", "tomb", "diwan", "hammam", "tank", "south", "north", "garden", "channels")

    def __init__(self, x, y, t_in, level, t_wall, dur_wall, name_t, double=None, extras=None):
        super().__init__(x, y, 9600, 5700, t_in, note=None)
        self.level, self.tw, self.dw, self.name_t, self.double, self.extras = level, t_wall, dur_wall, name_t, double, extras
        self.wall = skia.Path()
        self.wall.moveTo(4100, 1500); self.wall.lineTo(-4100, 1500); self.wall.lineTo(-4100, -1750); self.wall.lineTo(4100, -1750); self.wall.close()

    AT = {"mosque": (-2950, -150), "tomb": (-1000, -150), "diwan": (1000, -150), "hammam": (640, -150), "tank": (2600, -150),
          "south": (3560, 1500), "north": (2600, -1750), "bastion": (2650, 1500), "garden": (-1950, 800)}

    def at(self, part, dx=0, dy=0):
        px, py = self.AT[part]
        return self.x + px + dx, self.y + py + dy

    def box(self, c, part, r, t, rgb=BRICK):
        v = lvl(self.level.get(part, []), t)
        if v <= 0:
            return 0
        f = max(0.0, (v - 0.35) / 0.65)
        if f > 0:
            c.drawRect(r.makeOutset(50, 50), paint((246, 190, 70), 0.35 * f, blur=60))
            c.drawRect(r, paint(rgb, f))
        c.drawRect(r, paint(INK, min(1, v / 0.35) * 0.85, stroke=16))
        return f

    def art(self, c, res, t):
        g = lvl(self.level.get("garden", []), t)
        if g > 0:
            for gx, gw in ((-2560, 1000), (-420, 700), (-4000, 700)):
                for gy in (-1550, 560):
                    for i in range(2):
                        for j in range(2):
                            c.drawRect(R(gx + i * gw / 2 + 20, gy + j * 420, gw / 2 - 40, 380), paint(GREEN, 0.62 * g))
        ch = lvl(self.level.get("channels", []), t)
        if ch > 0:
            for x0, y0, x1, y1 in ((-2700, -150, 2000, -150), (-1950, -1600, -1950, 1350), (90, -1600, 90, 1350)):
                c.drawLine(x0, y0, x0 + (x1 - x0) * ch, y0 + (y1 - y0) * ch, paint(RIVER, 0.9, stroke=46))
        rv = lvl(self.level.get("river", []), t, 1.0)
        if rv > 0:
            p = skia.Path(); p.moveTo(-4800, 1960)
            for i in range(9):
                p.quadTo(-4800 + 1200 * i + 300, 1900 + 60 * (i % 2), -4800 + 1200 * (i + 1), 1960)
            p.lineTo(4900, 2900); p.lineTo(-4800, 2900); p.close()
            c.drawPath(p, paint(RIVER, 0.85 * rv))
            draw_text(c, res, "বুড়িগঙ্গা", -3400, 2380, 250, "label", (240, 246, 244), rv, 0, "center")
        u = ease_in_out(ramp(t, self.tw, self.dw)); wv = lvl(self.level.get("wall", [(0, 1)]), t)
        if u > 0:
            c.drawPath(partial_path(self.wall, u), paint(mix((120, 108, 92), (112, 50, 32), wv), 0.35 + 0.65 * wv, stroke=56 + 24 * wv))
        if self.double:
            d = ease_in_out(ramp(t, self.double, 0.9))
            if d > 0:
                c.drawLine(4100, 1690, 4100 - 8200 * d, 1690, paint((112, 50, 32), 0.35 + 0.65 * wv, stroke=60))
        b = lvl(self.level.get("bastions", []), t, 0.35)
        if b > 0:
            for i, bx in enumerate((-3500, -2000, -500, 1000, 2650)):
                k = ease_out_cubic(ramp(t, self.level["bastions"][0][0] + 0.28 * i, 0.35)); rr = (300 if i == 4 else 210) * k
                oc = skia.Path()
                for q in range(8):
                    th = math.pi / 8 + q * math.pi / 4
                    (oc.moveTo if q == 0 else oc.lineTo)(bx + rr * math.cos(th), 1640 + rr * math.sin(th))
                oc.close()
                c.drawCircle(bx, 1640, rr * 1.5, paint((246, 190, 70), 0.35 * b, blur=60))
                c.drawPath(oc, paint(mix((170, 150, 126), BRICK, b))); c.drawPath(oc, paint(INK, 0.85, stroke=16))
        f = self.box(c, "tank", R(2050, -700, 1100, 1100), t, RIVER)
        if f > 0:
            for sx in (0, 1):
                for sy in (0, 1):
                    c.drawRect(R(2050 + sx * 900, -700 + sy * 900, 200, 200), paint(CREAM, 0.8 * f))
        f = self.box(c, "mosque", R(-3220, -650, 540, 1000), t)
        for i in range(3):
            c.drawCircle(-2950, -430 + 280 * i, 105, paint(BRICK2, f)); c.drawCircle(-2950, -430 + 280 * i, 105, paint(INK, 0.8 * f, stroke=10))
        f = self.box(c, "tomb", R(-1430, -580, 860, 860), t)
        for sx in (-1, 1):
            for sy in (-1, 1):
                c.drawCircle(-1000 + sx * 430, -150 + sy * 430, 90, paint(BRICK2, f))
        c.drawCircle(-1000, -150, 215, paint((60, 60, 58), f)); c.drawCircle(-1000, -150, 215, paint(GOLD, f, stroke=16))
        self.box(c, "hammam", R(430, -520, 380, 740), t, BRICK2)
        self.box(c, "diwan", R(810, -620, 440, 940), t)
        self.box(c, "south", R(3280, 1250, 560, 480), t)
        self.box(c, "north", R(2360, -1960, 480, 380), t)
        if self.extras:                                         # remains found by digging
            t0, t1 = self.extras; k = 0
            for ex, ey, ew, eh in ((-3900, -1500, 320, 220), (-3500, -1500, 260, 220), (-3900, 900, 260, 380), (-2600, 1050, 420, 200), (-1500, 1050, 300, 240),
                                   (-1050, 1100, 300, 180), (-600, 1030, 260, 260), (250, 1050, 420, 220), (820, 1080, 260, 190), (1250, 1030, 420, 250),
                                   (1850, 1100, 260, 170), (300, -1450, 300, 260), (750, -1450, 300, 260), (1200, -1450, 460, 260), (1500, 420, 260, 330),
                                   (3400, -1450, 480, 300), (3400, -900, 420, 260), (3400, -450, 420, 260), (3400, 0, 420, 260), (3400, 450, 420, 260),
                                   (-3900, -900, 260, 420), (-3900, -100, 260, 420), (-2550, -1500, 300, 200), (-900, -1500, 420, 220)):
                q = ease_out_cubic(ramp(t, t0 + (t1 - t0) * k / 24, 0.3)); k += 1
                if q > 0:
                    r = R(ex + ew * (1 - q) / 2, ey + eh * (1 - q) / 2, ew * q, eh * q)
                    c.drawRect(r, paint(GOLD, 0.9 * q)); c.drawRect(r, paint(INK, 0.8 * q, stroke=12))
        n = ramp(t, self.name_t, 0.5)
        if n > 0:
            draw_text(c, res, "কিল্লা আওরঙ্গাবাদ", 0, -2130, 400, "cond", (122, 44, 32), n, 0.02, "center")
        draw_text(c, res, "নকশা (প্রতীকী)", 4600, 2700, 150, "labelm", (250, 246, 236), 0.85, 0, "right")
        c.drawLine(4500, -2150, 4500, -2560, paint(INK, 0.7, stroke=14))
        c.drawLine(4500, -2560, 4430, -2440, paint(INK, 0.7, stroke=14)); c.drawLine(4500, -2560, 4570, -2440, paint(INK, 0.7, stroke=14))
        draw_text(c, res, "উ", 4330, -2330, 170, "label", INK, 0.8, 0, "center")


class PlanTag(Item):
    """A label on the plan."""
    z = 30

    def __init__(self, text, x, y, t_in, t_out=None, size=230, rgb=(176, 24, 20)):
        super().__init__(t_in, t_out)
        self.text, self.x, self.y, self.size, self.rgb = text, x, y, size, rgb

    def bounds(self, res):
        r = len(self.text) * self.size
        return skia.Rect.MakeLTRB(self.x - r, self.y - r, self.x + r, self.y + r)

    def cues(self):
        return [("tick", self.t_in, 0.5, {})]

    def draw(self, c, res, t):
        a = ramp(t, self.t_in, 0.15) * self.fade(t)
        if a > 0:
            draw_label(c, res, self.text, self.x, self.y, a, size=self.size, reveal=ramp(t, self.t_in, 0.35), rgb=self.rgb)


class NightCamp(Sheet):
    def __init__(self, x, y, t_in, t_walk, t_dark):
        super().__init__(x, y, 4600, 3000, t_in, rgb=NIGHT, rot=-0.8)
        self.tw, self.td = t_walk, t_dark

    def art(self, c, res, t):
        dark = ramp(t, self.td, 0.7)
        c.drawCircle(-1500, -850, 330, paint((250, 240, 200), 0.18, blur=120)); c.drawCircle(-1500, -850, 210, paint((244, 236, 206)))
        c.drawCircle(-1420, -900, 185, paint(NIGHT))
        for i in range(26):
            c.drawCircle(-2200 + (i * 797) % 4400, -1350 + (i * 331) % 1000, 7 + i % 4 * 3, paint((250, 246, 226), 0.7))
        wall = (46, 50, 64)
        c.drawRect(R(-300, -420, 2300, 1200), paint(wall)); c.drawPath(dome(850, -420, 900, 640), paint(wall))
        for i in range(12):
            c.drawPath(arch(-210 + i * 200, -420, 130, 150), paint(wall))
        for x, w, h in ((850, 460, 800), (150, 260, 430), (1550, 260, 430)):
            y = 780 if w > 300 else 420
            g = 1 - dark
            c.drawPath(arch(x, y, w, h), paint((255, 196, 90), 0.4 * g, blur=80)); c.drawPath(arch(x, y, w, h), paint(mix((14, 16, 24), (246, 186, 84), g)))
        c.drawRect(R(-2300, 780, 4600, 800), paint((12, 14, 20)))
        u = ramp(t, self.tw, 2.6)
        for i in range(7):                                      # figures slipping in through the dark
            fx = -2100 - i * 210 + (2900 + i * 210) * ease_in_out(min(1, u * 1.15 - i * 0.02)); fy = 800 + 26 * math.sin(t * 9 + i)
            a = 1 - ramp(fx, 640, 160)
            if a > 0 and u > 0:
                c.drawCircle(fx, fy - 330, 58, paint((4, 5, 8), a))
                c.drawRRect(skia.RRect.MakeRectXY(R(fx - 72, fy - 275, 144, 290), 60, 60), paint((4, 5, 8), a))
                c.drawLine(fx + 50, fy - 170, fx + 170, fy - 330, paint((170, 180, 196), 0.85 * a, stroke=12))


class HandMark(Sheet):
    """A hand print whose finger tips go: a symbol for the injury, not a picture of it."""

    def __init__(self, x, y, t_in, t_cut):
        super().__init__(x, y, 2700, 3000, t_in, rot=1.2)
        self.tc = t_cut

    def art(self, c, res, t):
        ink = (120, 40, 30); c.save(); c.translate(0, 330)
        c.drawRRect(skia.RRect.MakeRectXY(R(-430, -250, 860, 900), 300, 300), paint(ink, 0.9))
        c.save(); c.translate(-420, 180); c.rotate(-48); c.drawRRect(skia.RRect.MakeRectXY(R(-120, -620, 240, 700), 120, 120), paint(ink, 0.9)); c.restore()
        for i, (fx, ln, rot) in enumerate(((-300, 780, -9), (-100, 900, -3), (110, 840, 4), (310, 660, 11))):
            c.save(); c.translate(fx, -160); c.rotate(rot)
            u = ease_out_cubic(ramp(t, self.tc + 0.22 * (i - 1), 0.4)) if i else 0
            tip = ln * 0.45
            c.drawRRect(skia.RRect.MakeRectXY(R(-92, -ln + tip, 184, ln - tip + 90), 40, 40), paint(ink, 0.9))
            full = skia.RRect.MakeRectXY(R(-92, -ln, 184, tip + 60), 92, 92)
            if u < 1:
                c.drawRRect(full, paint(ink, 0.9 * (1 - u)))
            if u > 0:
                p = paint(ink, 0.55 * u, stroke=12); p.setPathEffect(skia.DashPathEffect.Make([34, 26], 0)); c.drawRRect(full, p)
            c.restore()
        c.restore()


class Houses(Item):
    """Small lit houses along a river that go dark one after another."""
    z = 26

    def __init__(self, pts, t_in, t0, t1, t_out=None):
        super().__init__(t_in, t_out)
        self.pts, self.t0, self.t1 = pts, t0, t1

    def cues(self):
        return [("ticks", self.t0, 0.5, {})]

    def draw(self, c, res, t):
        a = ramp(t, self.t_in, 0.4) * self.fade(t)
        if a <= 0:
            return
        for i, (x, y) in enumerate(self.pts):
            on = 1 - ramp(t, self.t0 + (self.t1 - self.t0) * i / len(self.pts), 0.25)
            if on > 0:
                c.drawCircle(x, y, 120, paint((255, 190, 80), 0.4 * a * on, blur=50))
            body = mix((58, 52, 48), (240, 206, 130), on)
            c.drawRect(R(x - 48, y - 30, 96, 74), paint(body, a))
            p = skia.Path(); p.moveTo(x - 72, y - 28); p.lineTo(x, y - 92); p.lineTo(x + 72, y - 28); p.close()
            c.drawPath(p, paint(mix((38, 34, 32), (150, 72, 42), on), a))


class Coin(Item):
    z = 40

    def __init__(self, x, y, r, t_in, text="১ টাকা"):
        super().__init__(t_in)
        self.x, self.y, self.r, self.text = x, y, r, text

    def bounds(self, res):
        return R(self.x - self.r * 1.4, self.y - self.r * 1.4, self.r * 2.8, self.r * 2.8)

    def cues(self):
        return [("pop", self.t_in, 0.7, {})]

    def draw(self, c, res, t):
        u = ease_out_cubic(ramp(t, self.t_in, 0.35))
        if u <= 0:
            return
        r = self.r; c.save(); c.translate(self.x, self.y); c.scale(max(0.05, u), 1)
        c.drawCircle(16, 30, r, paint((0, 0, 0), 0.5 * u, blur=30)); c.drawCircle(0, 0, r, paint((176, 178, 180), u))
        c.drawCircle(0, 0, r * 0.95, paint((214, 216, 216), u)); c.drawCircle(0, 0, r * 0.84, paint((150, 152, 156), u, stroke=r * 0.03))
        for i in range(36):
            th = i * math.pi / 18; c.drawCircle(r * 0.9 * math.cos(th), r * 0.9 * math.sin(th), r * 0.022, paint((140, 142, 146), u))
        draw_text(c, res, self.text, 0, r * 0.16, r * 0.46, "cond", (70, 70, 74), u, 0, "center"); c.restore()


class WallScale(Sheet):
    """The inner south wall (13.72 m) beside a four-storey house and a person, to one scale."""

    def __init__(self, x, y, t_in, t_rise, t_num, t_house):
        super().__init__(x, y, 5600, 3100, t_in)
        self.tr, self.tn, self.th = t_rise, t_num, t_house

    def art(self, c, res, t):
        g, H = 1150, 1980                                        # ground line, height of 13.72 m
        c.drawRect(R(-2800, g, 5600, 500), paint((150, 128, 96)))
        u = ease_out_cubic(ramp(t, self.tr, 1.3))
        c.save(); c.clipRect(R(-2800, g - (H + 160) * u, 5600, (H + 160) * u))
        c.drawRect(R(-2000, g - H, 1500, H), paint(BRICK))
        c.save(); c.clipRect(R(-2000, g - H, 1500, H))
        for r_ in range(18):
            for k in range(10):
                c.drawRect(R(-2000 + k * 180 - (r_ % 2) * 90, g - (r_ + 1) * 110, 170, 100), paint((160, 72, 42) if (r_ * 3 + k) % 4 else (196, 104, 66), 0.6))
        c.restore()
        c.drawRect(R(-2200, g - H, 200, H), paint((232, 220, 194)))
        for k in range(5):
            c.drawPath(arch(-1850 + k * 300, g - H + 6, 220, 150), paint(BRICK))
        c.restore()
        px, k = -260, H / 13.72                                  # a person, 1.7 m
        c.drawCircle(px, g - 1.55 * k, 0.16 * k, paint(INK)); c.drawRRect(skia.RRect.MakeRectXY(R(px - 0.22 * k, g - 1.36 * k, 0.44 * k, 1.36 * k), 26, 26), paint(INK))
        n = ramp(t, self.tn, 0.4)
        if n > 0:
            c.drawLine(120, g, 120, g - H * n, paint(RED, 1, stroke=22))
            for yy in (g, g - H * n):
                c.drawLine(30, yy, 210, yy, paint(RED, 1, stroke=22))
            draw_text(c, res, "১৪ মিটার", 300, g - H * 0.86, 330, "cond", RED, n, 0, "left")
        h = ease_out_cubic(ramp(t, self.th, 0.8))
        if h > 0:
            c.save(); c.clipRect(R(-2800, g - H * 0.74 * h, 5600, H * h)); fl = H * 0.7 / 4
            for i in range(4):
                c.drawRect(R(900, g - (i + 1) * fl, 1300, fl - 14), paint((120, 128, 138)))
                for j in range(4):
                    c.drawRect(R(1000 + j * 300, g - (i + 1) * fl + 80, 180, fl - 180), paint((246, 214, 130)))
            c.restore()


class HammamCut(Sheet):
    """Cutaway idea of the hammam: fire below, hot and cold pipes, water lifted to a roof garden."""

    def __init__(self, x, y, t_in, t_fire, t_pipe, t_roof):
        super().__init__(x, y, 5600, 3600, t_in, rot=0.6)
        self.tf, self.tp, self.tr = t_fire, t_pipe, t_roof

    def art(self, c, res, t):
        g = 500
        c.drawRect(R(-2800, g, 5600, 1500), paint((118, 92, 66)))
        for i in range(60):
            c.drawCircle(-2750 + (i * 613) % 5500, g + 60 + (i * 379) % 1150, 16 + i % 5 * 6, paint((96, 72, 50), 0.8))
        c.drawRect(R(-1700, -700, 3400, 1200), paint(BRICK)); c.drawRect(R(-1560, -560, 3120, 1060), paint((244, 232, 208)))
        c.drawRect(R(-1900, -860, 3800, 170), paint((140, 62, 38)))
        for x in (-950, 0, 950):
            c.drawPath(arch(x, 500, 620, 820), paint((226, 196, 156))); c.drawPath(arch(x, 500, 620, 820), paint((150, 80, 50), 0.8, stroke=14))
        c.drawRect(R(-560, 330, 1120, 170), paint((120, 178, 188))); c.drawRect(R(-620, 300, 1240, 60), paint((250, 246, 236)))
        c.drawPath(arch(0, 1330, 1500, 720), paint((40, 26, 20)))
        f = ramp(t, self.tf, 0.6)
        if f > 0:
            c.drawCircle(0, 1230, 520, paint((255, 140, 40), 0.5 * f, blur=160))
            for i in range(9):
                fx = -400 + i * 100; hh = (250 + 90 * math.sin(t * 8 + i * 1.9) + 60 * math.sin(t * 13 + i)) * f
                for k, rgb in ((1.0, (226, 82, 24)), (0.62, (250, 170, 50))):
                    p = skia.Path(); p.moveTo(fx - 90 * k, 1330); p.quadTo(fx - 60 * k, 1330 - hh * k * 0.6, fx + 14 * math.sin(t * 9 + i), 1330 - hh * k)
                    p.quadTo(fx + 60 * k, 1330 - hh * k * 0.6, fx + 90 * k, 1330); p.close(); c.drawPath(p, paint(rgb, f))
            draw_text(c, res, "চুল্লি", -1270, 1190, 300, "cond", (255, 206, 120), f, 0, "center")
        u = ease_in_out(ramp(t, self.tp, 1.3))
        if u > 0:
            for pts, rgb in ((((560, 980), (1300, 860), (1300, 400), (560, 400)), (214, 62, 36)), (((-2700, 700), (-1300, 700), (-1300, 400), (-560, 400)), (52, 122, 190))):
                p = skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]
                c.drawPath(partial_path(p, u), paint((70, 40, 26), 1, stroke=120)); c.drawPath(partial_path(p, u), paint(rgb, 1, stroke=64))
            draw_label(c, res, "গরম", 2230, 100, u, size=240, rgb=(190, 50, 30)); draw_label(c, res, "ঠান্ডা", -2230, 100, u, size=240, rgb=(40, 100, 160))
        v = ease_in_out(ramp(t, self.tr, 1.2))
        if v > 0:
            p = skia.Path(); p.moveTo(-1300, 620); p.lineTo(-1760, 620); p.lineTo(-1760, -960); p.lineTo(-1200, -960)
            c.drawPath(partial_path(p, v), paint((70, 40, 26), 1, stroke=110)); c.drawPath(partial_path(p, v), paint((52, 122, 190), 1, stroke=58))
            for i in range(9):
                q = ease_out_cubic(ramp(t, self.tr + 0.6 + 0.1 * i, 0.5)); x = -1250 + i * 340; h = (330 + 90 * (i % 3)) * q
                if q > 0:
                    c.drawRect(R(x - 14, -860 - h * 0.5, 28, h * 0.5), paint((92, 62, 40)))
                    c.drawCircle(x, -860 - h * 0.72, 130 * q, paint(GREEN)); c.drawCircle(x + 50, -860 - h * 0.9, 90 * q, paint((140, 162, 96)))
                    c.drawCircle(x - 60, -860 - h * 0.7, 26 * q, paint((220, 80, 90)))


class Gate(Sheet):
    """Front of the south gate as three rows of openings, then its inside as two. gilt=True hangs it in a painting frame."""

    def __init__(self, x, y, t_in, t3=None, t2=None, gilt=False, w=3300, h=3500, rot=0.0):
        super().__init__(x, y, w, h, t_in, rot=rot)
        self.t3, self.t2, self.gilt = t3, t2, gilt

    def storeys(self, c, res, t, n, a, t0):
        c.save(); hh = 2100 / n
        for i in range(n):
            y = 1300 - i * hh; k = ease_out_cubic(ramp(t, t0 + 0.28 * i, 0.4)) if t0 is not None else 0
            c.drawRect(R(-900, y - hh, 1800, hh - 16), paint(mix(BRICK, (222, 120, 62), k), a))
            for j, x in enumerate((-590, 0, 590)):
                mid = j == 1 and i == 0
                c.drawPath(arch(x, y - 30, 620 if mid else 330, hh * (0.86 if mid else 0.66)), paint((66, 34, 24), a))
            if k > 0:
                draw_text(c, res, "১২৩"[i], 1290, y - hh * 0.3, 420, "cond", RED, k * a, 0, "center")
        c.restore()

    def art(self, c, res, t):
        if self.gilt:
            c.drawRect(R(-self.w / 2, -self.h / 2, self.w, self.h), paint((206, 196, 168))); c.drawRect(R(-self.w / 2, 700, self.w, 1200), paint((134, 124, 86)))
        inside = ease_in_out(ramp(t, self.t2, 0.5)) if self.t2 else 0
        c.drawRect(R(-self.w / 2, 1300, self.w, 26), paint(INK, 0.6))
        if inside < 1:
            for sx in (-1, 1):
                x = sx * 985; c.drawRect(R(x - 85, -1000, 170, 2300), paint((150, 68, 40), 1 - inside))
                c.drawPath(arch(x, -1000, 200, 260), paint((66, 34, 24), 1 - inside)); c.drawPath(dome(x, -1230, 230, 210), paint(BRICK2, 1 - inside))
            self.storeys(c, res, t, 3, 1 - inside, self.t3)
        if inside > 0:
            self.storeys(c, res, t, 2, inside, self.t2 + 0.3)
        if self.t3 is not None:
            draw_label(c, res, "ভেতর থেকে" if inside > 0.5 else "সামনে থেকে", -900, -1620, 1, size=190)
        if self.gilt:
            for q, rgb in ((70, (120, 84, 30)), (110, (206, 164, 72)), (40, (244, 214, 130))):
                c.drawRect(R(-self.w / 2, -self.h / 2, self.w, self.h).makeInset(q, q), paint(rgb, 1, stroke=70 if q != 40 else 20))


class TombPlan(Sheet):
    def __init__(self, x, y, t_in, t_one, t_eight, t_se):
        super().__init__(x, y, 3300, 3400, t_in, rot=-0.6)
        self.t1, self.t8, self.ts = t_one, t_eight, t_se

    def art(self, c, res, t):
        b = 760; o = 1140
        c.drawRect(R(-o, -o + 60, 2 * o, 2 * o), paint((112, 50, 32), 1, stroke=70))
        for sx in (-1, 1):
            for sy in (-1, 1):
                c.drawCircle(sx * o, sy * o + 60, 150, paint(BRICK))
        se = ease_in_out(ramp(t, self.ts, 0.5)); k = 0
        for j, i in ((0, 0), (0, 1), (0, 2), (1, 2), (2, 2), (2, 1), (2, 0), (1, 0), (1, 1)):
            r = R(-o + i * b + 50, -o + 60 + j * b + 50, b - 100, b - 100); mid = i == j == 1
            u = ease_out_cubic(ramp(t, self.t1 if mid else self.t8 + 0.12 * k, 0.35)); k += 1
            dim = 1 - 0.75 * se * (0 if (i, j) == (2, 2) else 1)
            rgb = (250, 246, 238) if mid else (214, 150, 104)
            c.drawRect(r, paint(rgb, (0.12 + 0.88 * u) * dim)); c.drawRect(r, paint(INK, 0.7 * dim, stroke=14))
        c.drawRect(R(-70, -110, 140, 260), paint((150, 142, 130))); c.drawRect(R(-70, -110, 140, 260), paint(INK, 0.8, stroke=12))
        if se > 0:
            c.drawRect(R(-o + 2 * b + 50, -o + 60 + 2 * b + 50, b - 100, b - 100), paint((246, 206, 46), 0.75 * se))
            c.drawRect(R(-o + 2.5 * b - 32, -o + 60 + 2.5 * b - 60, 64, 120), paint((92, 84, 74), se))


class Tiles(Sheet):
    def __init__(self, x, y, t_in, t_two, t_fill):
        super().__init__(x, y, 4300, 2900, t_in, rot=0.8)
        self.tt, self.tf = t_two, t_fill

    def art(self, c, res, t):
        s = 620; k = 0
        for j in range(3):
            for i in range(6):
                x, y = (i - 2.5) * s, (j - 1) * s + 160; keep = (i, j) in ((1, 1), (4, 0))
                a = 1 - 0.9 * ramp(t, self.tt - 0.5, 0.6)
                if not keep:
                    a = max(a, ease_out_cubic(ramp(t, self.tf + 0.09 * k, 0.35))); k += 1
                else:
                    a = 1
                c.save(); c.translate(x, y); q = s / 2 - 16; r = R(-q, -q, 2 * q, 2 * q)
                c.drawRect(r, paint((200, 186, 158))); c.drawRect(r, paint((40, 92, 140), a))
                c.drawRect(r.makeInset(26, 26), paint((236, 200, 90), a, stroke=12))
                for h in range(4):
                    c.save(); c.rotate(45 + 90 * h); c.drawOval(R(-34, -q * 1.02, 68, q * 0.62), paint((70, 146, 96), a)); c.restore()
                for h in range(8):
                    c.save(); c.rotate(45 * h); c.drawOval(R(-44, -q * 0.62, 88, q * 0.5), paint((246, 236, 214), a)); c.restore()
                c.drawCircle(0, 0, 62, paint((214, 82, 52), a)); c.drawRect(r, paint(INK, 0.5, stroke=8))
                if keep:
                    g = ramp(t, self.tt, 0.3); c.drawRect(r.makeOutset(10, 10), paint(HILITE, g, stroke=34))
                c.restore()


class Corbel(Sheet):
    """Corbelled roof in section: courses of black stone stepping inwards, with the metal dome over it."""

    def __init__(self, x, y, t_in, t_build, t_dome):
        super().__init__(x, y, 3900, 3300, t_in, rot=-0.7)
        self.tb, self.td = t_build, t_dome

    def art(self, c, res, t):
        g = 1250
        c.drawPath(dome(0, -180, 1900, 1050), paint((206, 164, 72), 0.9 * ramp(t, self.td, 0.5), stroke=60))
        for sx in (-1, 1):
            c.drawRect(R(min(sx * 1500, sx * 1080), 330, 420, g - 330), paint((240, 234, 222))); c.drawRect(R(min(sx * 1500, sx * 1080), 330, 420, g - 330), paint(INK, 0.6, stroke=12))
        for i in range(8):
            u = ease_out_cubic(ramp(t, self.tb + 0.2 * i, 0.3)); y = 330 - (i + 1) * 72
            if u <= 0:
                continue
            for sx in (-1, 1):
                x0 = 1500 - i * 60; x1 = 1080 - (i + 1) * 128
                c.drawRect(R(min(sx * x0, sx * x1), y - (1 - u) * 260, abs(x0 - x1), 66), paint((34, 34, 38) if i % 2 else (52, 52, 58), u))
        c.drawRect(R(-1900, g, 3800, 60), paint(INK, 0.6)); c.drawRect(R(-170, g - 260, 340, 260), paint((226, 222, 212))); c.drawRect(R(-90, g - 380, 180, 120), paint((240, 236, 228)))
        draw_label(c, res, "কালো পাথর", 0, 500, ramp(t, self.tb + 1.2, 0.3), size=190, rgb=(34, 34, 38))


class SnapString(Item):
    """A string that has parted: the two halves swing down."""
    z = 40

    def __init__(self, a, b, t_in, t_out=None):
        super().__init__(t_in, t_out)
        self.a, self.b = a, b

    def cues(self):
        return [("snip", self.t_in, 0.9, {})]

    def draw(self, c, res, t):
        if t < self.t_in:
            return
        u = ease_out_cubic(ramp(t, self.t_in, 0.9)); sw = math.sin((t - self.t_in) * 5) * math.exp(-(t - self.t_in) * 1.4) * 160
        mx, my = (self.a[0] + self.b[0]) / 2, (self.a[1] + self.b[1]) / 2
        for (x, y), s in ((self.a, 1), (self.b, -1)):
            L = math.hypot(mx - x, my - y); ex, ey = mx + (x + 60 * s - mx) * u + sw * s, my + (y + L * 0.75 - my) * u
            p = skia.Path(); p.moveTo(x, y); p.quadTo((x + ex) / 2 + 70 * s, (y + ey) / 2, ex, ey)
            c.drawPath(p, paint((150, 24, 20), self.fade(t), stroke=16)); draw_pin(c, x, y, r=30, a=self.fade(t))


class Battle(Sheet):
    def __init__(self, x, y, t_in, t_rows, t_guns, t_charge):
        super().__init__(x, y, 6000, 3700, t_in)
        self.tr, self.tg, self.tc = t_rows, t_guns, t_charge

    def gun(self, c, x, y, a):
        c.save(); c.translate(x, y); c.drawRRect(skia.RRect.MakeRectXY(R(-60, -60, 120, 460), 50, 50), paint((44, 44, 48), a))
        for sx in (-1, 1):
            c.drawRect(R(sx * 150 - 30, -20, 60, 240), paint((92, 58, 34), a))
        c.drawRect(R(-160, 70, 320, 40), paint((92, 58, 34), a)); c.restore()

    def art(self, c, res, t):
        c.drawRect(R(-800, -1650, 1600, 640), paint(BRICK)); c.drawRect(R(-800, -1650, 1600, 640), paint(INK, 0.8, stroke=16)); c.drawPath(arch(0, -1010, 300, 420), paint((66, 34, 24)))
        draw_label(c, res, "বারুদঘর", -1550, -1450, 1, size=210)
        k = 0
        for j in range(4):
            for i in range(26):
                if 9 <= i <= 16 and j > 1:
                    continue
                u = ease_out_cubic(ramp(t, self.tr + 0.012 * k, 0.25)); k += 1
                c.drawCircle((i - 12.5) * 200, -760 + j * 190, 58 * u, paint((176, 40, 30)))
        g = ease_out_cubic(ramp(t, self.tg, 0.35))
        for x in (-340, 340):
            c.drawCircle(x, 80, 300, paint((246, 190, 70), 0.4 * g, blur=60)); self.gun(c, x, -130, g)
        u = ease_in_out(ramp(t, self.tc, 2.2))
        for j in range(3):
            for i in range(18):
                c.drawCircle((i - 8.5) * 200, 1500 + j * 170 - 620 * u, 52, paint((40, 74, 120)))
        ly = 1330 - 760 * u; v = ramp(t, self.tc, 0.3)
        c.drawCircle(60, ly, 100, paint((246, 206, 46), 0.6 * v, blur=40)); c.drawCircle(60, ly, 66, paint(mix((40, 74, 120), (246, 206, 46), v))); c.drawCircle(60, ly, 66, paint(INK, v, stroke=14))


class Medal(Sheet):
    def __init__(self, x, y, t_in):
        super().__init__(x, y, 2500, 2900, t_in, rot=1.0)

    def art(self, c, res, t):
        c.drawRect(R(-300, -1250, 600, 900), paint((128, 22, 34)))
        for i in range(5):
            c.drawRect(R(-300 + i * 130, -1250, 20, 900), paint((158, 44, 54)))
        c.drawRect(R(-400, -380, 800, 110), paint((122, 86, 46))); c.drawCircle(0, -200, 70, paint((122, 86, 46), 1, stroke=26))
        c.save(); c.translate(0, 500)
        for off, rgb in ((26, (70, 46, 24)), (0, (156, 112, 62))):
            for h in range(4):
                c.save(); c.translate(off * 0.4, off); c.rotate(90 * h); p = skia.Path()
                p.moveTo(-110, -60); p.quadTo(-150, -380, -370, -660); p.lineTo(370, -660); p.quadTo(150, -380, 110, -60); p.close()
                c.drawPath(p, paint(rgb)); c.restore()
            c.drawCircle(off * 0.4, off, 190, paint(rgb))
        c.drawCircle(0, 0, 170, paint((186, 140, 82), 1, stroke=22)); c.drawCircle(0, 0, 90, paint((196, 152, 94)))
        c.restore()


class BlankCards(Item):
    """A row of name cards with no names."""
    z = 14

    def __init__(self, x, y, n, t_in, step=0.14, w=900):
        super().__init__(t_in)
        self.x, self.y, self.n, self.step, self.w = x, y, n, step, w

    def bounds(self, res):
        return R(self.x - 500, self.y - 1200, self.n * self.w * 1.18 + 1000, 2600)

    def cues(self):
        return [("tick", self.t_in + i * self.step, 0.5, {}) for i in range(self.n)]

    def draw(self, c, res, t):
        for i in range(self.n):
            s, a, lift = drop_anim(t, self.t_in + i * self.step)
            if a <= 0:
                continue
            w = self.w; h = w * 1.3
            c.save(); c.translate(self.x + i * w * 1.18, self.y + (i * 71 % 90) - 45); c.rotate((i * 37 % 7) - 3 + 3 * lift); c.scale(s, s)
            c.drawRect(R(-w / 2 + 8, -h / 2 + 20, w, h), paint((0, 0, 0), 0.5 * a, blur=22)); paper_fill(c, res, R(-w / 2, -h / 2, w, h), a, 1.0)
            c.drawPath(arch(0, h * 0.14, w * 0.6, h * 0.5), paint((150, 138, 118), 0.5 * a, stroke=10))
            c.drawLine(-w * 0.32, h * 0.32, w * 0.32, h * 0.32, paint(INK, 0.55 * a, stroke=8)); draw_pin(c, 0, -h / 2 + 40, r=30, a=a); c.restore()


class Tunnel(Sheet):
    """Section from the fort, under the river, to Zinzira. The far part is dashed: it is only a story."""

    def __init__(self, x, y, t_in, t_hole, t_run, dur):
        super().__init__(x, y, 13000, 5200, t_in, rgb=(30, 34, 44), note=None)
        self.th, self.tr, self.dur = t_hole, t_run, dur

    def art(self, c, res, t):
        w, g = 13000, -700
        c.drawRect(R(-w / 2, g, w, 3400), paint((78, 58, 42)))
        for i in range(150):
            c.drawCircle(-6400 + (i * 1237) % 12800, g + 120 + (i * 463) % 3000, 20 + i % 6 * 9, paint((62, 45, 32), 0.9))
        p = skia.Path(); p.moveTo(-1900, g); p.cubicTo(-1300, g + 1000, 1700, g + 1000, 2300, g); p.close()
        c.drawPath(p, paint((58, 116, 136))); draw_text(c, res, "বুড়িগঙ্গা", 200, g + 440, 330, "cond", (226, 240, 240), 0.95, 0, "center")
        c.drawRect(R(-6200, g - 750, 3300, 750), paint(BRICK)); c.drawRect(R(-3500, g - 1050, 1000, 1050), paint((196, 100, 60)))
        for i in range(11):
            c.drawPath(arch(-6060 + i * 260, g - 745, 180, 140), paint(BRICK))
        for i in range(4):
            c.drawPath(arch(-3380 + i * 250, g - 1045, 180, 140), paint((196, 100, 60)))
        draw_label(c, res, "লালবাগ", -5000, g - 520, 1, size=280)
        c.drawRect(R(3700, g - 800, 1900, 800), paint((112, 96, 88))); c.drawPath(dome(4650, g - 800, 760, 560), paint((112, 96, 88)))
        for i in range(4):
            c.drawPath(arch(3990 + i * 440, g, 260, 480), paint((50, 42, 40)))
        z = ramp(t, self.tr + self.dur * 0.75, 0.4)
        if z > 0:
            draw_label(c, res, "জিঞ্জিরা প্রাসাদ", 4650, g - 480, z, size=250)
        h = ease_out_cubic(ramp(t, self.th, 0.6))
        if h > 0:
            q = skia.Path(); q.moveTo(-3000, g); q.lineTo(-3000, g + 900); q.quadTo(-2990, g + 1350, -2500, g + 1400)
            c.drawPath(partial_path(q, h), paint((14, 10, 8), 1, stroke=300)); c.drawPath(partial_path(q, h), paint((240, 190, 90), 0.8, stroke=20))
        u = ease_in_out(ramp(t, self.tr, self.dur))
        if u > 0:
            q = skia.Path(); q.moveTo(-2500, g + 1400); q.cubicTo(-900, g + 1650, 1500, g + 1650, 3300, g + 1350); q.quadTo(4600, g + 1200, 4650, g + 60)
            e = paint((20, 14, 10), 0.75, stroke=260); c.drawPath(partial_path(q, u), e)
            d = paint((246, 206, 46), 0.95, stroke=34); d.setPathEffect(skia.DashPathEffect.Make([150, 130], 0)); c.drawPath(partial_path(q, u), d)
        draw_text(c, res, "মাপে আঁকা নয় (প্রতীকী)", w / 2 - 160, 2480, 190, "labelm", CREAM, 0.75, 0, "right")


class TunnelMouth(Sheet):
    def __init__(self, x, y, t_in, t_walk, dur, t_dark):
        super().__init__(x, y, 5200, 3500, t_in, rgb=(8, 7, 8))
        self.tw, self.dur, self.td = t_walk, dur, t_dark

    def elephant(self, c, rgb):
        p = paint(rgb)
        c.drawOval(R(-330, -560, 700, 430), p); c.drawCircle(400, -500, 175, p); c.drawOval(R(250, -610, 190, 300), paint(mix(rgb, (0, 0, 0), 0.3)))
        for x in (-260, -110, 130, 260):
            c.drawRRect(skia.RRect.MakeRectXY(R(x, -260, 110, 262), 30, 30), p)
        q = skia.Path(); q.moveTo(530, -470); q.cubicTo(650, -380, 600, -160, 640, -60); c.drawPath(q, paint(rgb, 1, stroke=80))
        q = skia.Path(); q.moveTo(-320, -420); q.quadTo(-410, -330, -390, -200); c.drawPath(q, paint(rgb, 1, stroke=24))

    def dog(self, c, rgb):
        p = paint(rgb); c.drawRRect(skia.RRect.MakeRectXY(R(-120, -190, 260, 105), 50, 50), p); c.drawCircle(170, -215, 58, p); c.drawRect(R(180, -230, 90, 40), p)
        for x in (-110, -60, 80, 120):
            c.drawRect(R(x, -110, 24, 112), p)
        c.drawLine(-115, -170, -200, -260, paint(rgb, 1, stroke=22)); c.drawLine(140, -260, 130, -310, paint(rgb, 1, stroke=30))

    def art(self, c, res, t):
        dark = ramp(t, self.td - 0.1, 0.35)
        for i in range(9):
            k = 0.86 ** i * (0.93 ** i); v = 1 - i / 9
            c.drawPath(arch(0, 1500 - i * 95, 4300 * k, 3000 * k), paint(mix((8, 6, 6), (150, 92, 56), v * v * 0.95 + 0.02)))
        u = ramp(t, self.tw, self.dur)
        for d, kind, x0 in ((0.0, 0, -1000), (0.1, 1, 650), (0.2, 1, 1500)):
            q = max(0.0, min(1.0, (u - d) / (1 - d)))
            if u <= 0:
                continue
            k = 1.75 * (1 - q) ** 1.1 + 0.12; x = x0 * (1 - q); y = 1430 - 740 * q
            c.save(); c.translate(x, y); c.scale(k, k); rgb = mix((24, 20, 20), (10, 8, 8), q)
            (self.dog if kind else self.elephant)(c, rgb); c.restore()
        if dark > 0:
            c.drawRect(R(-2600, -1750, 5200, 3500), paint((0, 0, 0), 0.94 * dark))


class Strata(Sheet):
    """Layers under the fort, uncovered from the top down."""

    def __init__(self, x, y, t_in, times):
        super().__init__(x, y, 5400, 7000, t_in, rgb=(44, 50, 60), note=None)
        self.times = times                                        # when the Mughal, Sultanate and older layers show

    def art(self, c, res, t):
        c.drawRect(R(-2300, -2650, 4600, 350), paint(BRICK)); c.drawPath(dome(0, -2650, 800, 520), paint((70, 70, 70))); c.drawRect(R(-650, -2850, 1300, 400), paint(BRICK2))
        for i in range(16):
            c.drawPath(arch(-2170 + i * 290, -2645, 200, 130), paint(BRICK))
        L = ((-2300, 1700, (150, 92, 58), "মুঘল"), (-600, 1750, (118, 84, 58), "সুলতানি"), (1150, 2350, (84, 64, 50), "মুসলিম-পূর্ব যুগ"))
        for k, ((y, h, rgb, name), tt) in enumerate(zip(L, self.times)):
            u = ease_in_out(ramp(t, tt, 0.8)); r = R(-2700, y, 5400, h)
            c.drawRect(r, paint((40, 32, 28)))
            if u <= 0:
                continue
            c.save(); c.clipRect(R(-2700, y, 5400, h * u)); c.drawRect(r, paint(rgb))
            for i in range(70):
                c.drawCircle(-2650 + (i * 733 + k * 97) % 5300, y + 60 + (i * 419) % (h - 120), 12 + i % 5 * 7, paint(mix(rgb, (0, 0, 0), 0.28), 0.8))
            if k == 0:
                for j in range(4):
                    for i in range(9):
                        c.drawRect(R(-300 + i * 270 - (j % 2) * 130, y + 950 + j * 120, 250, 105), paint((196, 104, 66)))
            elif k == 1:
                for i in range(4):
                    x = 100 + i * 620; yy = y + 1250 - 90 * (i % 2)
                    c.drawOval(R(x - 190, yy - 200, 380, 360), paint((176, 96, 60))); c.drawRect(R(x - 90, yy - 290, 180, 120), paint((176, 96, 60))); c.drawRect(R(x - 130, yy - 310, 260, 44), paint((196, 116, 76)))
            else:
                for i in range(4):
                    x = 100 + i * 620; yy = y + 1000 + 110 * (i % 2)
                    if i % 2:
                        c.drawRect(R(x - 210, yy - 210, 420, 420), paint((186, 98, 58)))
                        for h_ in range(8):
                            c.save(); c.translate(x, yy); c.rotate(45 * h_); c.drawOval(R(-34, -170, 68, 130), paint((222, 142, 96))); c.restore()
                    else:                                          # a head: oval, brow, nose, closed eyes
                        c.drawOval(R(x - 170, yy - 240, 340, 470), paint((190, 102, 62))); c.drawPath(dome(x, yy - 120, 400, 260), paint((150, 74, 44)))
                        for sx in (-1, 1):
                            c.drawLine(x + sx * 105, yy - 20, x + sx * 35, yy - 10, paint((110, 50, 30), 1, stroke=16))
                        c.drawLine(x, yy - 20, x, yy + 70, paint((140, 68, 42), 1, stroke=18)); c.drawLine(x - 45, yy + 135, x + 45, yy + 135, paint((110, 50, 30), 1, stroke=16))
            c.restore()
            draw_label(c, res, name, -1500, y + 330, u, size=290)
        draw_text(c, res, "স্তরের ছবি প্রতীকী", 2560, 3380, 170, "labelm", CREAM, 0.8, 0, "right")


# ---- drawings that stand in while a photograph is not available; scene.py picks the photo when it is there
class Loom(Sheet):
    """Muslin on a pit loom: warp threads, a shuttle, and cloth that grows a row with each pass."""

    def __init__(self, x, y, t_in):
        super().__init__(x, y, 4400, 2900, t_in, rot=-1.0, rgb=(84, 52, 38))

    def art(self, c, res, t):
        u = t - self.t_in; top, bot = -1000, 1150; edge = bot - 420 - 240 * u
        for i in range(97):
            x = -1440 + i * 30
            c.drawLine(x, top, x, edge, paint((240, 230, 208), 0.5 + 0.25 * (i % 2), stroke=6))
        c.drawRect(R(-1450, edge, 2900, bot - edge), paint((246, 238, 220), 0.93))
        for k in range(int((bot - edge) / 150)):
            for i in range(13):
                cx, cy = -1320 + i * 220 + 110 * (k % 2), bot - 100 - k * 150
                for h in range(4):
                    c.save(); c.translate(cx, cy); c.rotate(90 * h); c.drawOval(R(-13, -46, 26, 40), paint((196, 150, 84), 0.75)); c.restore()
        for y in (top - 80, bot):
            c.drawRect(R(-1700, y, 3400, 110), paint((150, 98, 58))); c.drawRect(R(-1700, y, 3400, 110), paint(INK, 0.6, stroke=10))
        for x in (-1700, 1590):
            c.drawRect(R(x, top - 80, 110, bot - top + 190), paint((128, 80, 46)))
        c.drawRect(R(-1560, edge - 260, 3120, 70), paint((172, 118, 72)))
        s = math.sin(u * 4.2) * 1250; p = skia.Path()
        p.moveTo(s - 230, edge - 60); p.quadTo(s, edge - 150, s + 230, edge - 60); p.quadTo(s, edge + 30, s - 230, edge - 60); p.close()
        c.drawLine(s, edge - 60, 1450 if math.cos(u * 4.2) > 0 else -1450, edge - 10, paint((250, 244, 226), 0.9, stroke=8))
        c.drawPath(p, paint((226, 172, 96))); c.drawPath(p, paint(INK, 0.8, stroke=10)); c.drawOval(R(s - 90, edge - 90, 180, 60), paint((250, 244, 226)))


class OldFort(Sheet):
    """An old fort whose gate is barred when the place becomes a jail."""

    def __init__(self, x, y, t_in, t_bars):
        super().__init__(x, y, 4800, 2900, t_in, rot=0.8, rgb=(206, 186, 150))
        self.tb = t_bars

    def art(self, c, res, t):
        b = ease_in_out(ramp(t, self.tb, 0.8)); wall, dark = mix((176, 96, 62), (120, 108, 104), b), mix((124, 60, 40), (76, 70, 70), b)
        c.drawRect(R(-2400, -1450, 4800, 2900), paint(mix((222, 200, 156), (150, 148, 146), b)))
        c.drawCircle(1500, -820, 250, paint((250, 236, 190), 0.9 * (1 - 0.6 * b)))
        c.drawRect(R(-2400, 900, 4800, 600), paint(mix((134, 124, 84), (98, 96, 88), b)))
        c.drawRect(R(-2100, -300, 4200, 1200), paint(wall))
        for i in range(17):
            c.drawPath(arch(-1975 + i * 247, -295, 190, 170), paint(wall))
        for x in (-1950, 1950):
            c.drawRRect(skia.RRect.MakeRectXY(R(x - 330, -620, 660, 1520), 60, 60), paint(dark))
            for i in range(3):
                c.drawPath(arch(x - 220 + 220 * i, -610, 180, 170), paint(dark))
        c.drawRect(R(-640, -760, 1280, 1660), paint(mix(BRICK2, (138, 126, 122), b)))
        for i in range(5):
            c.drawPath(arch(-520 + 260 * i, -755, 210, 180), paint(mix(BRICK2, (138, 126, 122), b)))
        c.drawPath(arch(0, 900, 820, 1240), paint((34, 26, 24)))
        if b > 0:
            c.save(); c.clipPath(arch(0, 900, 820, 1240), True)
            for i in range(9):
                c.drawLine(-380 + 95 * i, -420, -380 + 95 * i, -420 + 1340 * b, paint((156, 158, 164), 1, stroke=34))
            for y in (150, 560):
                if -420 + 1340 * b > y:
                    c.drawLine(-420, y, 420, y, paint((156, 158, 164), 1, stroke=34))
            c.restore()


class RiverCity(Sheet):
    """Country boats going up to a city on the bank."""

    def __init__(self, x, y, t_in):
        super().__init__(x, y, 5200, 3000, t_in, rot=0.8, rgb=(206, 186, 150))

    def boat(self, c, x, y, k, sail):
        c.save(); c.translate(x, y); c.scale(k, k); p = skia.Path()
        p.moveTo(-520, -110); p.quadTo(-330, 90, 0, 90); p.quadTo(330, 90, 560, -170); p.quadTo(250, -10, 0, -10); p.quadTo(-300, -10, -520, -110); p.close()
        c.drawPath(arch(-120, 0, 420, 210), paint((186, 142, 84))); c.drawPath(p, paint((58, 38, 28)))
        if sail:
            c.drawLine(150, 0, 150, -760, paint((58, 38, 28), 1, stroke=20)); q = skia.Path()
            q.moveTo(150, -740); q.quadTo(560, -420, 160, -100); q.close(); c.drawPath(q, paint((184, 72, 44)))
        c.drawCircle(-420, -290, 44, paint((40, 28, 24))); c.drawRRect(skia.RRect.MakeRectXY(R(-462, -250, 84, 180), 34, 34), paint((40, 28, 24)))
        c.drawLine(-440, -200, -640, 120, paint((58, 38, 28), 1, stroke=16)); c.restore()

    def art(self, c, res, t):
        u = t - self.t_in; far = (150, 112, 88)
        c.drawRect(R(-2600, -1500, 5200, 1500), paint((232, 206, 158))); c.drawCircle(-1500, -760, 260, paint((250, 236, 196)))
        for i, (w, h) in enumerate(((620, 420), (420, 620), (760, 360), (380, 700), (640, 460), (520, 560), (700, 380), (460, 600))):
            x = -2600 + i * 660; c.drawRect(R(x, -h, w, h + 20), paint(mix(far, BRICK, 0.12 * (i % 3))))
            c.drawPath(dome(x + w / 2, -h, w * 0.45, 240) if i % 2 else arch(x + w / 2, 0, 200, 260), paint(mix(far, (90, 60, 48), 0.35)))
        c.drawRect(R(-2600, 0, 5200, 1500), paint((92, 146, 152)))
        for i in range(46):
            x = -2600 + ((i * 827 + u * 60) % 5200); y = 60 + (i * 211) % 1400
            c.drawLine(x, y, x + 130 + i % 4 * 40, y, paint((214, 232, 228), 0.45, stroke=10))
        for x0, y, k, sail, v in ((-1700, 330, 0.62, 1, 90), (900, 260, 0.5, 0, 70), (-500, 700, 1.0, 1, 130), (-2500, 1000, 1.15, 0, 170)):
            self.boat(c, x0 + v * u, y + 14 * math.sin(u * 2 + x0), k, sail)


class Mosque(Sheet):
    """The three-domed mosque, west in the plan."""

    def __init__(self, x, y, t_in):
        super().__init__(x, y, 4600, 2900, t_in, rot=1.0, rgb=(206, 186, 150))

    def art(self, c, res, t):
        c.drawRect(R(-2300, -1450, 4600, 2900), paint((176, 206, 214))); c.drawRect(R(-2300, 850, 4600, 700), paint(GREEN))
        wall = (206, 128, 96)
        for i, (x, w) in enumerate(((-920, 700), (0, 920), (920, 700))):
            u = ease_out_cubic(ramp(t, self.t_in + 0.9 + 0.35 * i, 0.5))
            c.save(); c.clipRect(R(x - 700, -330 - 900 * u, 1400, 900 * u + 4)); c.drawRect(R(x - w * 0.42, -470, w * 0.84, 150), paint(BRICK))
            c.drawPath(dome(x, -460, w * 0.86, w * 0.68), paint((236, 224, 200))); c.drawLine(x, -460 - w * 0.68, x, -560 - w * 0.68, paint(GOLD, 1, stroke=22)); c.restore()
        c.drawRect(R(-1550, -330, 3100, 1180), paint(wall)); c.drawRect(R(-1600, -380, 3200, 90), paint(BRICK))
        for x, w, h in ((-920, 480, 820), (0, 620, 980), (920, 480, 820)):
            c.drawRect(R(x - w * 0.72, 850 - h * 1.1, w * 1.44, h * 1.1), paint((222, 150, 116))); c.drawPath(arch(x, 850, w, h), paint((78, 42, 30)))
        for x in (-1600, 1600):
            c.drawRect(R(x - 90, -640, 180, 1490), paint(BRICK)); c.drawPath(dome(x, -640, 230, 230), paint((236, 224, 200)))


class Fountains(Sheet):
    """The garden channel with its fountains playing."""

    def __init__(self, x, y, t_in):
        super().__init__(x, y, 4600, 2900, t_in, rot=1.0, rgb=(206, 186, 150))

    def art(self, c, res, t):
        u = t - self.t_in
        c.drawRect(R(-2300, -1450, 4600, 1000), paint((188, 212, 216))); c.drawRect(R(-2300, -450, 4600, 2000), paint(GREEN))
        c.drawRect(R(-560, -800, 1120, 370), paint(BRICK2)); c.drawPath(dome(0, -800, 520, 380), paint((60, 60, 58)))
        for x in (-560, 560):
            c.drawRect(R(x - 60, -1000, 120, 570), paint(BRICK)); c.drawPath(dome(x, -1000, 170, 150), paint((236, 224, 200)))
        p = skia.Path(); p.moveTo(-170, -430); p.lineTo(170, -430); p.lineTo(1150, 1500); p.lineTo(-1150, 1500); p.close()
        c.drawPath(p, paint((224, 206, 170), 1, stroke=110)); c.drawPath(p, paint((84, 150, 164)))
        for i, (y, k) in enumerate(((-250, 0.3), (60, 0.5), (500, 0.78), (1080, 1.15))):
            g = ease_out_cubic(ramp(u, 0.5 + 0.18 * i, 0.6)); h = 620 * k * g * (1 + 0.05 * math.sin(u * 7 + i))
            c.drawOval(R(-260 * k, y - 60 * k, 520 * k, 120 * k), paint((226, 242, 242), 0.55 * g, stroke=14 * k))
            for j in range(-3, 4):
                q = skia.Path(); q.moveTo(0, y); q.cubicTo(j * 26 * k, y - h * 1.25, j * 74 * k, y - h * 1.1, j * 86 * k, y)
                c.drawPath(q, paint((240, 250, 250), 0.85 * g, stroke=15 * k))
            c.drawRect(R(-26 * k, y - 60 * k, 52 * k, 70 * k), paint((150, 98, 62)))
        for x in (-1750, -1250, 1250, 1750):
            c.drawRect(R(x - 22, 160, 44, 260), paint((92, 62, 40))); c.drawCircle(x, 60, 200, paint((84, 112, 62))); c.drawCircle(x + 60, -60, 130, paint((110, 140, 78)))


class Pipes(Sheet):
    """Two clay pipes cut open, one with cold water and one with hot."""

    def __init__(self, x, y, t_in):
        super().__init__(x, y, 4200, 2700, t_in, rot=1.0, rgb=(118, 92, 66))

    def art(self, c, res, t):
        u = t - self.t_in
        for i in range(50):
            c.drawCircle(-2050 + (i * 613) % 4100, -1300 + (i * 379) % 2600, 16 + i % 5 * 7, paint((96, 72, 50), 0.8))
        for y, rgb, name, tag in ((-560, (52, 122, 190), "ঠান্ডা", (40, 100, 160)), (620, (214, 62, 36), "গরম", (190, 50, 30))):
            c.drawRect(R(-2200, y - 330, 4400, 660), paint((150, 74, 44))); c.drawRect(R(-2200, y - 230, 4400, 460), paint(mix(rgb, (0, 0, 0), 0.45)))
            c.drawRect(R(-2200, y - 120, 4400, 350), paint(rgb))
            for i in range(16):
                x = -2200 + (i * 300 + u * 900) % 4500
                c.drawLine(x, y - 40 + 70 * (i % 4), x + 190, y - 40 + 70 * (i % 4), paint((250, 250, 250), 0.4, stroke=16))
            for x in (-1500, 0, 1500):
                c.drawRect(R(x - 70, y - 400, 140, 170), paint((186, 104, 66))); c.drawRect(R(x - 70, y + 230, 140, 170), paint((186, 104, 66)))
            draw_label(c, res, name, -900, y - 20, 1, size=330, rgb=tag)


class Marble(Sheet):
    """A white marble wall with niches."""

    def __init__(self, x, y, t_in):
        super().__init__(x, y, 4200, 2700, t_in, rot=1.0, rgb=(222, 220, 214))

    def art(self, c, res, t):
        for j in range(3):
            for i in range(5):
                r = R(-2100 + i * 840, -1350 + j * 900, 832, 892); c.drawRect(r, paint(((238, 236, 231), (230, 228, 223))[(i + j) % 2]))
                c.save(); c.clipRect(r); p = skia.Path(); x, y = r.left(), r.top() + 200 + 137 * ((i * 3 + j) % 4); p.moveTo(x, y)
                p.cubicTo(x + 260, y + 210, x + 420, y - 160, x + 840, y + 240); c.drawPath(p, paint((150, 152, 158), 0.45, stroke=14))
                p.offset(60, 170); c.drawPath(p, paint((170, 172, 178), 0.35, stroke=7)); c.restore()
        for x in (-1250, 0, 1250):
            c.drawPath(arch(x, 1000, 860, 1750), paint((206, 204, 198))); c.drawPath(arch(x, 1000, 860, 1750), paint((250, 249, 246), 1, stroke=44))
            c.drawPath(arch(x, 1000, 600, 1330), paint((188, 187, 182))); c.drawPath(arch(x, 1000, 600, 1330), paint((244, 243, 239), 1, stroke=22))
        g = ((t - self.t_in) * 1500) % 6000 - 3000
        q = skia.Path(); q.moveTo(g, -1400); q.lineTo(g + 420, -1400); q.lineTo(g - 380, 1400); q.lineTo(g - 800, 1400); q.close(); c.drawPath(q, paint((255, 255, 255), 0.35, blur=60))
