"""লালবাগ কেল্লা: an 8 minute Bangla documentary. Every time comes from the voice (doc.L, doc.E, doc.W).
Built so far: lines 1 to 10 (the opening and the first map)."""
import json
import math
import pathlib

import skia

from engine import (HILITE, BigText, Counter, Film, GeoMap, Item, Print, Route, Stamp, StringLine, XMarker, draw_label, draw_text,
                    ease_in_out, paint, partial_path, ramp, MAP_LOOKS)

HERE = pathlib.Path(__file__).parent
INK = (30, 26, 22)
RED = (206, 24, 20)
GX, EX, TX, TY = 3500, 8600, 8600, -5000        # grave, etching, title; the 1850s photo sits at 0, 0
MX, MY, YX = -2600, -5700, 3300                 # map origin; the year that rolls back

LAND = dict(MAP_LOOKS["explainer"], land=(118, 100, 72), relief=0.13)      # darker land, so white labels read


class Tag(Item):
    """A red name bar laid over the foot of a print, so it stays in frame when the camera is close."""
    z = 50

    def __init__(self, text, x, y, t_in, t_out=None, size=150, rot=0.0):
        super().__init__(t_in, t_out, sfx=False)
        self.text, self.x, self.y, self.size, self.rot = text, x, y, size, rot

    def bounds(self, res):
        r = len(self.text) * self.size
        return skia.Rect.MakeLTRB(self.x - r, self.y - r, self.x + r, self.y + r)

    def draw(self, c, res, t):
        a = ramp(t, self.t_in, 0.15) * self.fade(t)
        if a > 0:
            draw_label(c, res, self.text, self.x, self.y, a, size=self.size, rot=self.rot, reveal=ramp(t, self.t_in, 0.4), rgb=(176, 24, 20))


class Rivers(Item):
    """The big rivers over a GeoMap, drawing on. Courses are today's (Natural Earth), and the map says so."""
    z = 6

    def __init__(self, geomap, t_in, dur=1.4):
        super().__init__(t_in)
        self.map, self.dur = geomap, dur
        k = math.cos(math.radians(24))
        self.paths = []
        for name, lines in json.loads((HERE / "rivers.json").read_text()).items():
            for line in lines:
                p = skia.Path()
                for i, (lon, lat) in enumerate(line):
                    (p.lineTo if i else p.moveTo)(*geomap.w((math.radians(lon - 90) * k, -math.radians(lat - 24))))
                self.paths.append((p, 46 if name in ("Ganges", "Brahmaputra") else 28))

    def bounds(self, res):
        return self.map.sheet()

    def draw(self, c, res, t):
        u = ease_in_out(ramp(t, self.t_in, self.dur))
        if u <= 0:
            return
        r = self.map.sheet()
        c.save(); c.clipRect(r.makeInset(70, 70))
        for p, w in self.paths:
            seg = partial_path(p, u)
            c.drawPath(seg, paint((52, 104, 112), 0.95, stroke=w))
            c.drawPath(seg, paint((120, 172, 176), 0.5, stroke=w * 0.35))
        c.restore()
        draw_text(c, res, "নদীপথ: আজকের মানচিত্র থেকে", r.left() + 220, r.bottom() - 220, 130, "labelm", (250, 246, 236), 0.7 * u, 0, "left")


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    film = Film(doc.duration, fps=30, look="wall")

    # 1-3 ------------------------------------------------------------------ a death in Dhaka
    tomb = film.add(Print("P03", 0, 0, 3200, rot=-1.0, t_in=0.0, sfx=False))
    film.add(Tag("ছবি: ১৮৫০-এর দশক", -900, -930, 0.7, size=130, rot=-1.0))
    film.add(BigText("১৬৮৪", 0, 620, 760, W(1, "ষোলোশো") - 0.05, t_out=L(2) + 0.25, bar=HILITE, bar_h=1.0, rgb=INK, shadow=False, hit=0.5))
    film.shot(0.0, 60, -220, 1.12, -1.2, strength=0.75)
    film.shot(E(1), 0, 60, 0.92, -0.6, strength=0.6)
    grave = film.add(Print("P05", GX, 60, 1700, rot=1.4, t_in=L(2) + 0.05))
    film.add(Tag("পরী বিবির কবর, ১৯৬৭", GX, 970, W(3, "পরী") - 0.1, size=170, rot=1.4))
    film.shot(L(2) + 0.95, GX, 40, 0.74, 0.4)
    film.shot(E(2), GX, 80, 0.8, 0.8)
    film.shot(W(3, "পরী"), GX, 420, 0.98, 0.5)
    film.shot(E(3) + 0.3, GX, 440, 1.02, 0.3)

    # 4-6 ------------------------------------------------------------------ the fort on the river, and the stop
    fort = film.add(Print("P02", EX, 0, 4000, rot=-0.8, t_in=L(4) + 0.05))
    film.add(Tag("লালবাগের বুরুজ, ১৮১৬", EX - 1050, -960, L(4) + 0.8, size=170, rot=-0.8))
    fort.dim = lambda t: 0.45 * ramp(t, W(5, "শোকের"), E(5) - W(5, "শোকের"))
    film.shot(L(4) + 0.95, EX, 150, 0.7, -0.4)
    film.shot(E(4), EX + 100, 60, 0.8, -0.2)
    film.shot(E(5), EX + 150, -40, 0.96, 0.3, strength=0.7)
    film.add(Stamp("অসমাপ্ত", EX + 60, 60, size=640, rot=-8, rgb=RED, t_in=W(6, "থেমে") - 0.05))
    film.shot(W(6, "থেমে") + 0.35, EX + 60, 40, 0.8, 0.0)
    film.shot(E(6) + 0.1, EX + 60, 0, 0.86, -0.3)

    # 7 -------------------------------------------------------------------- title
    film.cue("riser", L(7) - 1.0, 0.45, dur=1.0)
    film.add(Print("P01", TX, TY, 5200, rot=0.6, t_in=E(6) + 0.1, pin=False))
    film.add(BigText("লালবাগ কেল্লা", TX, TY + 800, 860, W(7, "লালবাগ") - 0.05, bar=HILITE, bar_h=1.0, rgb=INK, shadow=False, hit=0.6))
    film.add(BigText("এক অসমাপ্ত দুর্গের গল্প", TX, TY + 1310, 330, W(7, "কেল্লা") + 0.3, t_out=L(8) - 0.45, bar=INK, bar_h=1.0, shadow=False))
    film.cue("boom", W(7, "লালবাগ"), 0.5)
    film.shot(L(7) + 0.15, TX, TY + 330, 0.68, 0.5, strength=0.45)
    film.shot(L(8) - 0.3, TX, TY + 340, 0.71, 0.2, strength=0.45)

    # 8 -------------------------------------------------------------------- back in time along the string
    bn = film.add(GeoMap(doc.map("bengal"), 60000, origin=(MX, MY), look=LAND))
    raj, dhaka = bn.place("Rajmahal"), bn.place("Dhaka")
    film.add(StringLine((TX - 2650, TY - 100), (YX + 1350, TY - 100), t_in=L(8) + 0.1, dur=1.1, sag=0.04, width=18))
    film.add(StringLine((YX - 1350, TY - 100), dhaka, t_in=L(9) - 0.2, dur=1.0, sag=0.04, width=18))
    film.add(Counter(YX, TY + 250, 1050, 1610, L(8) + 0.5, dur=W(9, "ষোলোশো") - L(8) - 0.4, start=1684, digits="bn", group=False))
    film.shot(L(8) + 1.4, YX + 250, TY - 60, 0.9, -0.4)
    film.shot(W(9, "ষোলোশো") + 0.1, YX, TY - 60, 1.0, 0.0)

    # 9-10 ----------------------------------------------------------------- the capital moves to Dhaka
    film.add(Rivers(bn, L(9) + 0.3))
    film.add(XMarker(*raj, "রাজমহল", t_in=W(9, "সুবাদার") + 0.1, side="right", size=2.2, label_size=150))
    film.add(XMarker(*dhaka, "ঢাকা", t_in=W(9, "রাজধানী"), t_out=W(10, "জাহাঙ্গীরনগর") - 0.2, side="right", size=2.4, label_size=170))
    film.add(XMarker(*dhaka, "জাহাঙ্গীরনগর", t_in=W(10, "জাহাঙ্গীরনগর") - 0.1, side="right", size=2.4, label_size=170))
    film.add(Route(raj, dhaka, t_in=W(9, "রাজধানী") - 0.2, dur=1.1, bend=0.16, width=26))
    film.shot(W(9, "সুবাদার") + 0.7, raj[0] + 900, raj[1] + 500, 0.6, 0.3, strength=0.35)
    film.shot(E(9), (raj[0] + dhaka[0]) / 2 + 300, (raj[1] + dhaka[1]) / 2, 0.7, 0.0, strength=0.35)
    film.shot(W(10, "জাহাঙ্গীরনগর") + 0.3, dhaka[0] + 700, dhaka[1] + 60, 0.98, -0.3)
    film.shot(E(10) + 0.3, dhaka[0] + 720, dhaka[1] + 60, 1.02, -0.4)
    film.fade_in = 1.0
    return film
