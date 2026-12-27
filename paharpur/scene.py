"""পাহাড়পুর: a 40 second Bangla documentary. Every time comes from the voice (doc.L, doc.E, doc.W)."""
import skia

from engine import (HILITE, MUSTARD, RUST, BigText, Counter, Film, GeoMap, Item, PenMark, Print, RegionFill, Route, Stamp,
                    StringLine, XMarker, draw_text, ease_out_cubic, paint, ramp)

INK = (30, 26, 22)
MX, PX, TX = 6200, 12600, 19400          # map, plan and terracotta clusters; the hero photo sits at 0, 0
Y2 = 5200                                # second row: the fire, the dig, the listing


class ViharaPlan(Item):
    """Schematic plan drawn in code: 177 cells (45 on the north side, 44 on the others) popping up round
    a courtyard, with the cross-shaped temple in the middle."""
    z = 14

    def __init__(self, x, y, side, t_in, t_cells, dur, t_temple):
        super().__init__(t_in)
        self.x, self.y, self.s, self.tc, self.dur, self.tt = x, y, side, t_cells, dur, t_temple
        h, d = side / 2, side * 0.055
        self.cells = []
        for n, k in ((45, 0), (44, 1), (44, 2), (44, 3)):
            step = (side - 2 * d) / n
            for i in range(n):
                a = -h + d + i * step
                r = {0: (a, -h, step, d), 1: (h - d, a, d, step), 2: (-a - step, h - d, step, d), 3: (-h, -a - step, d, step)}[k]
                self.cells.append(skia.Rect.MakeXYWH(*r).makeInset(4, 4))

    def bounds(self, res):
        return skia.Rect.MakeXYWH(self.x - self.s * 0.7, self.y - self.s * 0.7, self.s * 1.4, self.s * 1.5)

    def cues(self):
        return [("ticks", self.tc, 0.5, {})]

    def draw(self, c, res, t):
        a = ramp(t, self.t_in, 0.4)
        if a <= 0:
            return
        h = self.s / 2
        c.save(); c.translate(self.x, self.y)
        c.drawRect(skia.Rect.MakeXYWH(-h, -h, self.s, self.s), paint((236, 224, 196), 0.85 * a, stroke=12))
        n = len(self.cells) * ramp(t, self.tc, self.dur)
        for i, r in enumerate(self.cells):
            if i < n:
                c.drawRect(r, paint(RUST if i % 2 else (206, 110, 66), a))
        u = ease_out_cubic(ramp(t, self.tt, 0.9))
        if u > 0:
            c.save(); c.scale(u, u); b = self.s
            for k, (arm, rgb) in enumerate(((0.36, (150, 92, 56)), (0.27, (186, 118, 72)), (0.17, (218, 158, 102)))):
                w = arm * 0.42
                for r in (skia.Rect.MakeXYWH(-b * arm / 2, -b * w / 2, b * arm, b * w), skia.Rect.MakeXYWH(-b * w / 2, -b * arm / 2, b * w, b * arm)):
                    c.drawRect(r, paint(rgb))
            c.restore()
        draw_text(c, res, "নকশা (প্রতীকী)", 0, h + 190, 130, "labelm", (236, 224, 196), 0.75 * a, 0, "center")
        c.restore()


class PlaqueFrieze(Item):
    """Two courses of terracotta plaques drawn in code (lotus, star, petal and diamond motifs), laid one
    after another. Labelled as schematic: these are not copies of real plaques."""
    z = 14

    def __init__(self, x, y, t_in, dur, cols=5, size=560):
        super().__init__(t_in)
        self.x, self.y, self.dur, self.cols, self.s = x, y, dur, cols, size

    def bounds(self, res):
        w = self.cols * self.s
        return skia.Rect.MakeXYWH(self.x - w * 0.6, self.y - self.s * 1.3, w * 1.2, self.s * 3.0)

    def cues(self):
        return [("ticks", self.t_in, 0.4, {})]

    def motif(self, c, k, r):
        dark, light = (120, 56, 32), (226, 146, 100)
        if k == 0:                                             # lotus
            for ring, m, rgb in ((1.0, 12, dark), (0.8, 12, light), (0.45, 8, dark)):
                for i in range(m):
                    c.save(); c.rotate(360 * i / m)
                    c.drawOval(skia.Rect.MakeXYWH(-r * 0.15 * ring, -r * ring, r * 0.3 * ring, r * 0.62 * ring), paint(rgb)); c.restore()
            c.drawCircle(0, 0, r * 0.2, paint(light))
        elif k == 1:                                           # eight-pointed star
            for q, rgb in ((0.72, dark), (0.52, light), (0.3, dark)):
                for a in (0, 45):
                    c.save(); c.rotate(a); c.drawRect(skia.Rect.MakeXYWH(-r * q, -r * q, 2 * r * q, 2 * r * q), paint(rgb)); c.restore()
        elif k == 2:                                           # four petals round a square
            for q, rgb in ((0.46, dark), (0.34, light), (0.2, dark)):
                for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    c.drawCircle(dx * r * 0.4, dy * r * 0.4, r * q, paint(rgb))
            c.save(); c.rotate(45); c.drawRect(skia.Rect.MakeXYWH(-r * 0.24, -r * 0.24, r * 0.48, r * 0.48), paint(light)); c.restore()
        else:                                                  # nested diamonds
            for q, rgb in ((0.86, dark), (0.66, light), (0.46, dark), (0.24, light)):
                c.save(); c.rotate(45); c.drawRect(skia.Rect.MakeXYWH(-r * q * 0.75, -r * q * 0.75, r * q * 1.5, r * q * 1.5), paint(rgb)); c.restore()

    def draw(self, c, res, t):
        if t < self.t_in:
            return
        s, n = self.s, self.cols * 2
        c.save(); c.translate(self.x, self.y)
        for i in range(n):
            u = ease_out_cubic(ramp(t, self.t_in + self.dur * i / n, 0.35))
            if u <= 0:
                continue
            row, col = divmod(i, self.cols)
            c.save(); c.translate((col - (self.cols - 1) / 2) * s, (row - 0.5) * s - (1 - u) * 160)
            b = s / 2 - 14
            c.drawRect(skia.Rect.MakeXYWH(-b + 14, -b + 18, 2 * b, 2 * b), paint((0, 0, 0), 0.35 * u))
            c.drawRect(skia.Rect.MakeXYWH(-b, -b, 2 * b, 2 * b), paint((150, 74, 42), u))
            c.drawRect(skia.Rect.MakeXYWH(-b + 30, -b + 30, 2 * b - 60, 2 * b - 60), paint((190, 102, 62), u))
            if u > 0.5:
                self.motif(c, (col + row * 2) % 4, b - 60)
            c.restore()
        a = ramp(t, self.t_in + self.dur, 0.4)
        if a > 0:
            draw_text(c, res, "ফলকের সারি (প্রতীকী)", 0, s + 190, 130, "labelm", (236, 224, 196), 0.8 * a, 0, "center")
        c.restore()


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    film = Film(doc.duration, fps=30, look="wall")

    # 1-2 ---------------------------------------------------------------- the mound that is not a hill
    hero = film.add(Print("P01", 0, 0, 3000, rot=-1.2, t_in=0.05, label="নওগাঁ, বাংলাদেশ", label_t=W(1, "নওগাঁর") + 0.2))
    film.add(PenMark("ellipse", *doc.on(hero, 0.565, 0.485), 2350, 900, t_in=W(2, "পাহাড়") - 0.15, dur=0.6, width=22, seed=4, rot=-2, rgb=(246, 206, 46)))
    title = E(2) + 0.25
    film.add(BigText("পাহাড়পুর", 0, -1700, 1000, title, bar=HILITE, bar_h=1.02, rgb=INK, shadow=False, hit=0.5))
    film.cue("boom", title, 0.5)
    film.shot(0.0, -350, 260, 1.05, -1.0)
    film.shot(W(1, "পাহাড়"), 150, 20, 1.2, -0.4)
    film.shot(W(2, "নয়") + 0.2, 190, -10, 1.32, 0.0)
    film.shot(title + 0.35, 0, -900, 0.56, 0.0, strength=0.4)
    film.shot(L(3) - 0.25, 0, -900, 0.585, 0.2, strength=0.4)

    # 3 -------------------------------------------------------------------- where it is
    bd = film.add(GeoMap(doc.map("bd"), 40000, origin=(MX, 0)))
    ph, dhaka = bd.place("Paharpur"), bd.place("Dhaka")
    film.add(RegionFill(bd, ["Bangladesh"], RUST, L(3) + 0.35, to_rgb=MUSTARD, t_change=L(4) + 0.6))
    film.add(XMarker(*dhaka, "ঢাকা", t_in=W(3, "রাজাদের"), side="right", size=1.6, label_size=130))
    film.add(XMarker(*ph, "সোমপুর মহাবিহার", t_in=W(3, "সোমপুর") - 0.1, side="right", size=2.4, label_size=165))
    film.add(StringLine((1480, -300), ph, t_in=L(3) + 0.1, dur=0.9, sag=0.03, width=16))
    film.shot(L(3) + 0.9, MX + 300, 200, 0.44, 0.0, strength=0.25)
    film.shot(W(3, "এখানে"), MX, 0, 0.52, -0.2, strength=0.3)
    film.shot(W(3, "সোমপুর") + 0.2, ph[0] + 1400, ph[1] + 260, 0.86, 0.3)
    film.shot(E(3) + 0.05, ph[0] + 1430, ph[1] + 260, 0.89, 0.4)

    # 4-5 ------------------------------------------------------------------ the plan and its numbers
    film.add(ViharaPlan(PX, 0, 2700, L(4) - 0.1, W(4, "একশো") - 0.4, 1.5, W(5, "বাহু")))
    film.add(Counter(PX + 2750, -260, 1050, 177, W(4, "একশো") - 0.4, dur=1.5, caption="ভিক্ষুদের কক্ষ", digits="bn"))
    film.add(PenMark("arrow", PX, 1720, 2700, 0, t_in=W(5, "বাহু") - 0.1, dur=0.6, width=20, seed=9, rgb=(246, 206, 46)))
    film.add(Counter(PX + 2750, 1260, 1050, 274, W(5, "দুইশো") - 0.1, dur=1.0, caption="মিটার, প্রতি বাহু", digits="bn"))
    film.shot(L(4) + 0.55, PX + 300, 500, 0.55, 0.0, strength=0.4)
    film.shot(W(4, "কক্ষ"), PX + 1100, 520, 0.55, -0.3, strength=0.4)
    film.shot(W(5, "দুইশো"), PX + 1150, 540, 0.54, 0.0, strength=0.4)
    film.shot(E(5), PX + 1200, 550, 0.545, 0.3, strength=0.4)

    # 6 -------------------------------------------------------------------- terracotta
    film.add(Print("P02", TX, 0, 2900, rot=1.2, t_in=L(6) + 0.05, label="মন্দিরের দেয়াল", label_t=L(6) + 0.6))
    film.add(PlaqueFrieze(TX + 3350, -60, W(6, "সারি") - 0.1, 1.3))
    film.shot(L(6) + 0.6, TX, 0, 0.98, 0.5)
    film.shot(W(6, "পোড়ামাটির") + 0.1, TX + 3250, 120, 0.98, 0.1, strength=0.5)
    film.shot(E(6) + 0.25, TX + 3380, 130, 1.03, -0.2)

    # 7-8 ------------------------------------------------------------------ fire, then grass
    film.cue("riser", L(7) - 1.0, 0.45, dur=1.0)
    film.add(Print("P04", TX + 600, Y2, 3400, rot=-1.5, t_in=L(7) + 0.05))
    film.add(Stamp("ভস্মীভূত", TX + 650, Y2 + 120, size=560, rot=-9, rgb=(206, 24, 20), t_in=W(7, "আগুন") - 0.05))
    film.shot(L(7) + 0.8, TX + 600, Y2 + 60, 0.88, -0.6)
    film.shot(W(7, "আগুন") + 0.2, TX + 620, Y2 + 100, 1.0, -0.2)
    film.add(Print("P05", 16300, Y2, 3400, rot=1.2, t_in=L(8) + 0.05))
    film.shot(W(8, "ঘাসে"), 16300, Y2 + 60, 0.88, 0.3)
    film.shot(E(8) + 0.05, 16280, Y2, 1.02, 0.5)

    # 9-10 ----------------------------------------------------------------- the two dates
    film.add(BigText("১৯২৩", PX + 100, Y2 + 250, 1150, W(9, "উনিশশো") - 0.05, bar=HILITE, bar_h=1.0, rgb=INK, shadow=False, hit=0.4))
    film.add(BigText("নিয়মিত খনন শুরু", PX + 100, Y2 + 800, 330, W(9, "খনন") - 0.3))
    film.add(Route((PX - 1300, Y2 - 100), (MX + 1700, Y2 - 100), t_in=L(10) - 0.35, dur=0.7, bend=0.12, width=26))
    film.add(BigText("১৯৮৫", MX, Y2 + 250, 1150, W(10, "উনিশশো") - 0.05, bar=HILITE, bar_h=1.0, rgb=INK, shadow=False, hit=0.4))
    film.add(BigText("ইউনেস্কো বিশ্ব ঐতিহ্য", MX, Y2 + 800, 330, W(10, "বিশ্ব") - 0.1))
    film.shot(W(9, "তেইশ") + 0.1, PX + 100, Y2 + 420, 0.9, 0.4)
    film.shot(E(9), PX + 80, Y2 + 390, 0.92, 0.2)
    film.shot(W(10, "পঁচাশি") + 0.15, MX, Y2 + 420, 0.9, -0.3)
    film.shot(E(10) + 0.2, MX - 20, Y2 + 390, 0.92, -0.2)

    # 11 ------------------------------------------------------------------- pay off, then the whole board
    film.shot(L(11) + 0.8, 0, 0, 0.98, -0.4)
    film.shot(W(11, "ঘুমিয়ে"), 0, -60, 1.05, 0.0)
    film.shot(E(11) + 0.4, 900, 200, 0.42, 0.0, strength=0.25)
    film.shot(film.duration, 11000, 1900, 0.142, 0.0, radius=24000, strength=0.1)
    film.fade_in, film.fade_out = 0.6, 1.6
    return film
