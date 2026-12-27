"""লালবাগ কেল্লা: an 8 minute Bangla documentary. Every time comes from the voice (doc.L, doc.E, doc.W).
One function per part of the story; drawn.py holds the drawings, all marked as schematic on screen."""
import json
import math
import pathlib

import skia

from drawn import (GREEN, Battle, BlankCards, Coin, Corbel, FortPlan, Fountains, Gate, HammamCut, HandMark, Houses, Loom, Marble, Medal,
                   Mosque, NameCard, NightCamp, OldFort, Pipes, PlanTag, RiverCity,
                   Sheet, SnapString, Strata, Tiles, TombPlan, Tunnel, TunnelMouth, WallScale)
from engine import (HILITE, MAP_LOOKS, BigText, Card, Counter, Film, GeoMap, Item, PaperDoc, PenMark, Print, Route, Stamp, StringLine,
                    XMarker, draw_label, draw_text, ease_in_out, paint, partial_path, ramp)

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


class Part:
    """The film and the voice clock, with shortcuts shared by every part. S holds items that later parts return to."""

    def __init__(self, doc, film):
        self.doc, self.film, self.L, self.E, self.W, self.S = doc, film, doc.L, doc.E, doc.W, {}

    def add(self, item):
        return self.film.add(item)

    def hold(self, i, x, y, z, to=None, lead=0.55, tail=0.05, rot=0.4, j=None, **k):
        """Arrive on (x, y) `lead` after line i starts, then drift to `to` by the end of line j (default i)."""
        x1, y1, z1 = to or (x, y, z * 1.06)
        self.film.shot(self.L(i) + lead, x, y, z, rot, **k)
        self.film.shot(self.E(j or i) + tail, x1, y1, z1, -rot * 0.6, **k)

    def pic(self, key, x, y, w, t_in, rot, tag=None, instead=None):
        """The photo `key` with its Tag (text, x, y, time, size); while there is no such photo, the drawing `instead`."""
        if key in self.doc.meta:
            self.add(Print(key, x, y, w, rot=rot, t_in=t_in))
            if tag:
                text, tx, ty, tt, size = tag; self.add(Tag(text, tx, ty, tt, size=size, rot=rot))
        elif instead:
            item = instead(x, y, t_in)
            if isinstance(item, Sheet):
                item.k = 1.04 * w / item.w
            self.add(item)

    def year(self, text, x, y, size, t, **k):
        k.setdefault("hit", 0.4)
        return self.add(BigText(text, x, y, size, t, bar=HILITE, bar_h=1.0, rgb=INK, shadow=False, **k))


def opening(p):
    film, doc, L, E, W = p.film, p.doc, p.L, p.E, p.W
    # 1-3 ------------------------------------------------------------------ a death in Dhaka
    tomb = film.add(Print("P03", 0, 0, 3200, rot=-1.0, t_in=0.0, sfx=False))
    film.add(Tag("ছবি: ১৮৫০-এর দশক", -900, -930, 0.7, size=130, rot=-1.0))
    film.add(BigText("১৬৮৪", 0, 620, 760, W(1, "ষোলোশো") - 0.05, t_out=L(2) + 0.25, bar=HILITE, bar_h=1.0, rgb=INK, shadow=False, hit=0.5))
    film.shot(0.0, 60, -220, 1.12, -1.2, strength=0.75)
    film.shot(E(1), 0, 60, 0.92, -0.6, strength=0.6)
    grave = film.add(Print("P05", GX, 60, 1700, rot=1.4, t_in=L(2) + 0.05))
    film.add(Tag("পরী বিবির কবর, ১৯৬৭", GX, -400, W(3, "পরী") - 0.1, size=170, rot=1.4))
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
    p.S["rivers"] = film.add(Rivers(bn, L(9) + 0.3))
    film.add(XMarker(*raj, "রাজমহল", t_in=W(9, "সুবাদার") + 0.1, t_out=L(17), side="right", size=2.2, label_size=150))
    film.add(XMarker(*dhaka, "ঢাকা", t_in=W(9, "রাজধানী"), t_out=W(10, "জাহাঙ্গীরনগর") - 0.2, side="right", size=2.4, label_size=170))
    film.add(XMarker(*dhaka, "জাহাঙ্গীরনগর", t_in=W(10, "জাহাঙ্গীরনগর") - 0.1, t_out=L(17), side="right", size=2.4, label_size=170))
    film.add(Route(raj, dhaka, t_in=W(9, "রাজধানী") - 0.2, dur=1.1, bend=0.16, width=26, t_out=L(17)))
    film.shot(W(9, "সুবাদার") + 0.7, raj[0] + 900, raj[1] + 500, 0.6, 0.3, strength=0.35)
    film.shot(E(9), (raj[0] + dhaka[0]) / 2 + 300, (raj[1] + dhaka[1]) / 2, 0.7, 0.0, strength=0.35)
    film.shot(W(10, "জাহাঙ্গীরনগর") + 0.3, dhaka[0] + 700, dhaka[1] + 60, 0.98, -0.3)
    film.shot(E(10) + 0.3, dhaka[0] + 720, dhaka[1] + 60, 1.02, -0.4)
    p.S.update(bengal=bn, dhaka=dhaka, raj=raj, tomb=tomb, fort=fort)


# ---------------------------------------------------------------------------------------- 2: the river capital
CY = -11700                                              # the row above the Bengal map


def capital(p):
    L, E, W, S = p.L, p.E, p.W, p.S
    p.pic("P13", -4700, CY, 2350, L(11) - 0.1, -1.4, ("তাঁতি, ১৮২০-এর দশকের এচিং", -4980, CY - 880, W(11, "তাঁতিদের"), 150), lambda x, y, t: Loom(x, y, t))
    p.hold(11, -4700, CY, 0.92)
    p.pic("P18", -700, CY - 100, 3300, L(12) - 0.1, 1.0, ("পুরোনো ঢাকা, ১৮১৪", -1300, CY - 1100, L(12) + 0.5, 165),
          lambda x, y, t: OldFort(x, y, t, W(13, "কেন্দ্রীয়") - 0.2))
    p.add(Tag("পরে: কেন্দ্রীয় কারাগার", -500, CY + 560, W(13, "কেন্দ্রীয়"), size=190, rot=1.0))
    p.hold(12, -700, CY - 100, 0.86, to=(-600, CY - 60, 0.96), j=13)
    p.add(Print("P11", 3700, CY, 3900, rot=-0.8, t_in=L(14) - 0.1))
    p.add(Tag("বড় কাটরা, ১৮২৩ সালের এচিং", 2950, CY + 1000, W(14, "বড়"), size=165, rot=-0.8))
    p.year("১৬৪৪", 2750, CY - 620, 520, W(14, "ষোলোশো") + 0.1, t_out=W(14, "নদীর") + 0.1)
    p.hold(14, 3700, CY + 40, 0.78, to=(3750, CY + 60, 0.92))
    p.pic("P14", 8300, CY + 60, 3900, L(15) - 0.1, 1.0, ("ঢাকা, ১৮২৬ সালের এচিং", 9000, CY - 960, L(15) + 0.7, 165), RiverCity)
    p.hold(15, 8150, CY + 40, 0.8, to=(8450, CY + 160, 0.94))
    bn = S["bengal"]; c = bn.w((0.004, 0.012))
    p.add(Glow(S["rivers"], W(16, "নদী") - 0.2, L(17)))
    p.hold(16, c[0], c[1], 0.5, to=(c[0], c[1] + 100, 0.56), lead=0.75, strength=0.3)


# ---------------------------------------------------------------------------------------- 3: Shaista Khan
IX, IY = -14300, -5600                                   # the India map
NX, NY = -14600, -11300                                  # the night raid


def shaista(p):
    L, E, W, S, add = p.L, p.E, p.W, p.S, p.add
    ind = add(GeoMap(p.doc.map("india"), 12000, origin=(IX, IY), look=LAND))
    pune, dk = ind.place("Pune"), ind.place("Dhaka")
    add(XMarker(*pune, "পুনে", t_in=W(17, "পুনে") - 0.1, size=2.6, label_size=170))
    p.year("১৬৬৩", pune[0] + 1700, pune[1] - 900, 760, W(17, "ষোলোশো") + 0.35, t_out=L(21))
    p.hold(17, IX, IY, 0.52, to=(pune[0] + 1000, pune[1] - 350, 0.68), lead=0.7, strength=0.4)
    add(NightCamp(NX, NY, L(18) - 0.1, L(18) + 0.5, L(20)))
    p.hold(18, NX - 100, NY, 0.72, to=(NX + 250, NY + 100, 0.86))
    add(HandMark(NX + 4100, NY, L(19) - 0.1, W(19, "আঙুল") - 0.4))
    p.hold(19, NX + 4100, NY, 0.7, to=(NX + 4100, NY - 60, 0.78))
    p.hold(20, NX + 450, NY + 60, 0.9, lead=0.45, tail=0.3, strength=0.75)
    add(NameCard(NX - 100, NY + 11600, 2500, "শায়েস্তা খান", "আওরঙ্গজেবের মামা", L(21) - 0.1, rot=-1.0))
    p.hold(21, NX - 100, NY + 11600, 0.7, to=(NX - 100, NY + 11700, 0.84), lead=0.75)
    add(XMarker(*dk, "ঢাকা", t_in=W(22, "বাংলায়") - 0.3, side="left", size=2.4, label_size=170))
    add(Route(pune, dk, t_in=W(22, "পাঠিয়ে") - 0.6, dur=1.0, bend=0.16, width=26, rgb=(226, 60, 44)))
    p.hold(22, IX, IY - 100, 0.62, to=(IX + 500, IY - 200, 0.68), lead=0.6, strength=0.35)

    bn, dh = S["bengal"], S["dhaka"]; ctg = bn.place("Chattogram")
    p.year("১৬৬৪", dh[0] - 1500, dh[1] - 420, 620, W(23, "ষোলোশো") + 0.2, t_out=L(25) - 0.2)
    add(XMarker(*dh, "ঢাকা", t_in=W(23, "ঢাকায়") - 0.2, t_out=L(29), size=2.4, label_size=170))
    p.hold(23, dh[0] - 500, dh[1] - 80, 0.72, lead=0.7, strength=0.4)
    p.pic("P12", -4700, 500, 3300, L(24) - 0.1, 1.2, ("ছোট কাটরা, ১৮১৭ সালের এচিং", -4700, 1380, W(24, "ছোট") - 0.2, 165),
          lambda x, y, t: Card(x, y, 3200, 1700, t, title="ছোট কাটরা", lines=("ধরা হয়, শায়েস্তা খানের আমলে তৈরি",), accent=RED, title_size=480, body_size=210))
    p.hold(24, -4700, 420, 0.8, lead=0.6)
    sea = bn.w((0.016, 0.030))
    p.hold(25, sea[0], sea[1], 0.62, lead=0.65, strength=0.35)
    mouth = bn.w((0.0135, 0.036)); path = [ctg, bn.w((0.018, 0.026)), bn.w((0.0105, 0.0135)), dh]
    for k, (a, b) in enumerate(((ctg, mouth), (mouth, bn.w((0.0095, 0.018))), (bn.w((0.002, 0.036)), bn.w((0.0065, 0.0165))))):
        add(Route(a, b, t_in=W(26, "নদী") - 0.5 + 0.35 * k, dur=0.9, bend=-0.14, width=30, rgb=(226, 44, 34), t_out=W(28, "জয়")))
    add(PlanTag("মগ ও পর্তুগিজ জলদস্যু", mouth[0] + 100, mouth[1] - 40, W(26, "পর্তুগিজ") - 0.1, t_out=L(28), size=200))
    p.hold(26, sea[0], sea[1] + 60, 0.74, lead=0.5, strength=0.35)
    pts = [bn.w(q) for q in ((0.0265, 0.0235), (0.0235, 0.0225), (0.0205, 0.0205), (0.0175, 0.0185), (0.0150, 0.0160), (0.0130, 0.0130), (0.0112, 0.0095), (0.0098, 0.0065),
                             (0.0225, 0.0265), (0.0190, 0.0250), (0.0160, 0.0228), (0.0128, 0.0200), (0.0055, 0.0160), (0.0045, 0.0120), (0.0035, 0.0090), (0.0025, 0.0060))]
    add(Houses(pts, L(27) - 0.2, W(27, "দুই"), E(27) - 0.1, t_out=L(28) + 0.2))
    p.hold(27, bn.w((0.015, 0.0155))[0], bn.w((0.015, 0.0155))[1], 0.92, lead=0.6, strength=0.35)
    add(Route(dh, ctg, t_in=W(28, "জয়") - 0.8, dur=1.0, bend=-0.14, width=30, t_out=L(30)))
    add(XMarker(*ctg, "চট্টগ্রাম", t_in=W(28, "জয়") - 0.1, t_out=L(30), side="left", size=2.4, label_size=170))
    p.year("১৬৬৬", ctg[0] - 2450, ctg[1] - 950, 560, W(28, "ষোলোশো") + 0.3, t_out=L(29) + 0.4)
    p.hold(28, ctg[0] - 900, ctg[1] - 800, 0.7, to=(ctg[0] - 800, ctg[1] - 620, 0.82), lead=0.6, strength=0.35)
    rx, ry = -9600, 900
    p.year("৮ মণ", rx - 650, ry + 170, 900, W(29, "আট") - 0.05)
    add(BigText("চাল", rx - 650, ry + 800, 480, W(29, "চাল") - 0.05))
    add(Coin(rx + 1500, ry - 60, 640, W(29, "এক") - 0.05))
    add(Stamp("লোককথা", rx + 300, ry - 980, size=300, rot=-4, rgb=(255, 84, 56), t_in=W(29, "লোককথা") - 0.05))
    p.hold(29, rx + 300, ry - 60, 0.72, to=(rx + 340, ry + 40, 0.76), tail=0.45, lead=0.6)


# ---------------------------------------------------------------------------------------- 4: the prince's plan
FX, FY = 20400, -3500                                    # the fort plan


def prince(p):
    L, E, W, S, add = p.L, p.E, p.W, p.S, p.add
    add(Print("P06", 15600, -9700, 3300, rot=-1.0, t_in=L(30) - 0.1))
    add(Tag("লালবাগ কেল্লা, ১৯৬৭", 14900, -10500, L(30) + 0.7, size=160, rot=-1.0))
    p.hold(30, 15600, -9700, 0.84, lead=0.75)
    lit = lambda a, b=None: [(L(35), 0.35), (L(40) + 2.6, 0.12), (L(41) + 1.0, 0.35), (a, 1.0), (L(70) + 0.4 + (b or 0), 0.16), (L(110), 0.16)]
    glow = lambda k: [(L(52) + 0.1 + 0.08 * k, 1.0)]
    level = {
        "river": [(L(33) - 0.2, 1)], "wall": [(L(33), 1), (L(40) + 2.6, 0.25), (L(41) + 0.8, 1), (L(70) + 1.6, 0.5), (L(110), 0.8), (L(122), 1)],
        "bastions": [(W(38, "পাঁচটা") - 0.2, 1), (L(40) + 2.6, 0.2), (L(41) + 0.8, 1), (L(70) + 1.8, 0.3), (L(122), 1)],
        "diwan": [(W(35, "দরবার"), 0.35)] + lit(L(42) - 0.5, 0.0)[1:] + [(L(110) + 0.4, 1)],
        "hammam": [(W(35, "দরবার") + 0.2, 0.35)] + lit(L(43) - 0.5, 0.2)[1:],
        "tank": [(W(35, "বাগান") + 0.2, 0.35)] + lit(L(48) + 0.2, 0.5)[1:],
        "mosque": [(W(35, "মসজিদ"), 0.35)] + lit(L(49) - 0.5, 0.8)[1:] + [(L(110) + 0.8, 1)],
        "south": [(W(35, "দেয়ালের"), 0.35)] + lit(L(50) - 0.4, 1.1)[1:] + [(L(122) + 0.4, 1)],
        "north": [(W(35, "দেয়ালের") + 0.15, 0.35)] + lit(L(52) + 0.2, 1.3)[1:],
        "tomb": [(L(52) + 0.4, 0.35), (L(110) + 1.2, 1)],
        "garden": [(W(35, "বাগান"), 0.9), (L(40) + 2.6, 0.15), (L(52) + 0.2, 1), (L(70) + 1.0, 0.2), (L(122), 0.9)],
        "channels": [(L(52) + 0.1, 1), (L(70) + 1.4, 0.0), (L(112) - 1.0, 1)],
    }
    plan = S["plan"] = add(FortPlan(FX, FY, L(33) - 0.25, level, L(33) + 0.3, 2.2, W(34, "কিল্লা") - 0.1, double=W(36, "দুই") - 0.2,
                                    extras=(W(111, "অনেক"), E(111) - 0.6)))
    p.year("১৬৭৮", 19900, -10500, 700, W(31, "ষোলোশো") + 0.35)
    add(BigText("জুলাই", 19900, -9900, 330, W(31, "জুলাই") - 0.05))
    add(NameCard(23100, -10100, 2500, "মুহাম্মদ আজম", "বাংলার নতুন সুবাদার", W(31, "শাহজাদা") - 0.5, rot=1.0, size=300))
    p.film.shot(L(31) + 0.7, 19900, -10300, 0.8, 0.3); p.film.shot(W(31, "ঢাকায়"), 20100, -10280, 0.82, 0.1)
    p.film.shot(W(31, "শাহজাদা") + 0.2, 23000, -10100, 0.72, -0.2); p.film.shot(E(31), 23100, -10000, 0.8, -0.3)
    add(NameCard(27200, -10300, 2300, "আওরঙ্গজেব", "মুঘল সম্রাট", L(32) - 0.1, rot=-1.0))
    add(StringLine((26300, -11250), (23600, -11150), t_in=W(32, "তৃতীয়") - 0.4, dur=0.6, width=18, sag=0.12))
    p.hold(32, 25900, -10300, 0.66, to=(25300, -10250, 0.68), strength=0.4)
    p.hold(33, FX, FY + 400, 0.42, to=(FX, FY + 200, 0.4), lead=0.75, strength=0.25)
    p.hold(34, FX, FY - 1500, 0.72, lead=0.45, tail=0.3, strength=0.35)
    for part, word, dx, dy in (("diwan", "দরবার", 0, 560), ("mosque", "মসজিদ", 0, 560), ("garden", "বাগান", -200, 0)):
        x, y = plan.at(part, dx, dy); add(PlanTag(word, x, y, W(35, word), t_out=L(36) + 0.2, size=230))
    p.hold(35, FX, FY - 100, 0.42, to=(FX, FY - 100, 0.45), lead=0.7, strength=0.2)
    p.hold(36, FX - 1500, FY + 1500, 0.8, to=(FX + 300, FY + 1550, 0.86), lead=0.5, strength=0.35)
    add(WallScale(FX - 500, 1500, L(37) - 0.1, L(37) + 0.1, W(37, "চোদ্দ") - 0.1, W(37, "চারতলা") - 0.1))
    p.hold(37, FX - 700, 1480, 0.68, to=(FX - 300, 1500, 0.72))
    p.hold(38, FX - 800, FY + 1300, 0.52, to=(FX + 900, FY + 1400, 0.62), strength=0.3)
    tx = 27600
    add(Counter(tx, FY - 1200, 1100, 15, W(39, "পনেরো") - 0.3, dur=0.9, caption="মাস", digits="bn", t_out=L(48)))
    p.hold(39, tx, FY - 1250, 0.72)
    p.year("অক্টোবর ১৬৭৯", tx, FY + 1100, 460, W(40, "অক্টোবরে") - 0.3, t_out=L(48))
    p.film.shot(L(40) + 0.6, tx - 200, FY + 950, 0.72, 0.2); p.film.shot(W(40, "ঢাকা"), tx - 300, FY + 950, 0.74, 0.0)
    p.film.shot(W(40, "কেল্লা") + 0.3, FX + 300, FY, 0.42, -0.2, strength=0.3); p.film.shot(E(40) + 0.2, FX, FY, 0.4, 0.0, strength=0.4)


# ---------------------------------------------------------------------------------------- 5: what Shaista Khan built
RY = 6600                                                # the row under the plan


def build(p):
    L, E, W, S, add, plan = p.L, p.E, p.W, p.S, p.add, p.S["plan"]
    p.hold(41, FX, FY, 0.44, to=(FX + 700, FY + 50, 0.52), lead=0.8, strength=0.25)
    dw = add(Print("P07D", 14700, RY, 3700, rot=-1.0, t_in=L(42) - 0.1))
    add(Tag("দিওয়ান-ই-আম", 13900, RY - 1040, W(42, "দিওয়ান") - 0.1, size=190, rot=-1.0))
    p.hold(42, 14700, RY - 60, 0.78, to=(14700, RY - 80, 0.86))
    hx, hy = p.doc.on(dw, 0.5, 0.80)
    add(PenMark("ellipse", hx, hy, 3300, 980, t_in=W(43, "হাম্মামখানা") - 0.2, dur=0.6, width=24, seed=4, rgb=(246, 206, 46), t_out=L(47) - 0.3))
    add(Tag("হাম্মামখানা", hx + 900, hy - 860, W(43, "হাম্মামখানা"), size=190, rot=-1.0))
    p.hold(43, 14750, RY + 150, 0.88, lead=0.4)
    cut = (19900, RY + 100)
    add(HammamCut(*cut, L(44) - 0.1, W(44, "চুল্লি") - 0.5, W(45, "পোড়ামাটির"), W(46, "ছাদেও") - 0.2))
    p.hold(44, cut[0], cut[1] + 700, 0.86, to=(cut[0], cut[1] + 720, 0.96), strength=0.5)
    p.film.shot(W(45, "পাইপে"), cut[0], cut[1] + 150, 0.62, 0.0, strength=0.35)
    p.pic("P10", 25200, RY, 3300, W(45, "আলাদা") - 0.3, 1.1, ("কেল্লার পানির পথ, আসল ছবি", 25200, RY + 900, W(45, "আলাদা") + 0.2, 165), Pipes)
    p.film.shot(W(45, "আলাদা") + 0.5, 25200, RY, 0.8, 0.4); p.film.shot(E(45) + 0.05, 25200, RY, 0.86, 0.2)
    p.hold(46, cut[0], cut[1] - 500, 0.72, to=(cut[0], cut[1] - 420, 0.64), strength=0.4)
    wx, wy = p.doc.on(dw, 0.60, 0.42)
    p.hold(47, 14700, RY - 150, 0.8, to=(wx, wy, 1.12))
    q = plan.at("tank")
    add(Counter(q[0] - 60, q[1] + 60, 560, 72, W(48, "বাহাত্তর") - 0.3, dur=0.9, caption="মিটার", digits="bn", t_out=L(52)))
    p.hold(48, q[0] - 200, q[1] + 200, 0.86, to=(q[0] - 100, q[1] + 180, 1.0), lead=0.75, strength=0.4)
    p.pic("P08", 28800, -400, 3400, L(49) - 0.1, 1.2, ("কেল্লার মসজিদ", 28000, -1300, L(49) + 0.6, 175), Mosque)
    p.hold(49, 28800, -400, 0.82, to=(28850, -420, 0.92), lead=0.7)
    add(Gate(33000, -400, L(50) - 0.1, t3=W(51, "তিনতলা") - 0.8, t2=W(51, "ভেতরে") - 0.4))
    add(PlanTag("দক্ষিণ ফটক", 35600, -700, W(50, "ফটক") - 0.1, size=330))
    p.hold(50, 33900, -400, 0.6, to=(33900, -350, 0.64))
    p.film.shot(L(51) + 0.4, 33700, -330, 0.65, 0.2); p.film.shot(E(51), 33300, -300, 0.68, 0.0)
    p.hold(52, FX, FY, 0.4, to=(FX, FY, 0.44), lead=0.75, tail=0.25, strength=0.15)


# ---------------------------------------------------------------------------------------- 6: who was Pari Bibi
PY, PZ = 12000, 16200                                    # two rows


def pari(p):
    L, E, W, S, add = p.L, p.E, p.W, p.S, p.add
    p.year("১৬৮৪", 12400, PY + 250, 1150, W(53, "ষোলোশো") - 0.05, hit=0.6)
    p.film.cue("riser", L(53) - 0.8, 0.35, dur=1.0)
    p.hold(53, 12400, PY - 120, 0.72, lead=0.7, tail=0.3, strength=0.7)
    add(Print("P05", 15900, PY, 1750, rot=1.2, t_in=L(54) - 0.15))
    p.hold(54, 15900, PY - 40, 0.76, to=(15900, PY + 150, 0.9), lead=0.6, tail=0.3)
    add(NameCard(19500, PY, 2500, "পরী বিবি", ("আসল নাম", "ইরান দুখত রাহমত বানু"), L(55) - 0.1, rot=-1.0, size=400))
    p.hold(55, 19500, PY + 60, 0.7, to=(19500, PY + 160, 0.84))
    add(PaperDoc(23300, PY, 2300, 3000, rot=1.4, t_in=L(56) - 0.1, header=(("অসিয়তনামা", 260, "cond"), ("প্রতীকী", 120, "labelm")), rows=15))
    p.hold(56, 23300, PY - 60, 0.7, to=(23300, PY - 160, 0.8))
    add(NameCard(19500, PZ, 2300, "মুহাম্মদ আজম", "শাহজাদা", L(57) - 0.1, rot=1.0, size=270))
    a, b = (19480, PY + 1330), (19520, PZ - 1290); snap = W(58, "একমত") - 0.4
    add(StringLine(a, b, t_in=W(57, "বিয়ে") - 0.6, dur=0.7, sag=0.0, width=18, t_out=snap - 0.25))
    p.hold(57, 19500, (PY + PZ) / 2 + 100, 0.42, to=(19500, (PY + PZ) / 2 + 100, 0.45), lead=0.65, strength=0.3)
    add(SnapString(a, b, snap)); add(BigText("?", 20500, (PY + PZ) / 2 + 330, 900, snap + 0.2, rgb=(246, 206, 46)))
    p.hold(58, 19800, (PY + PZ) / 2 + 80, 0.6, lead=0.5, strength=0.45)
    add(BigText("১৬৭৮", 23000, PZ, 620, W(59, "বছর"), rgb=(190, 184, 172)))
    p.year("১৬৮৪", 25100, PZ, 620, W(59, "ষোলোশো") - 0.05)
    p.hold(59, 24000, PZ - 100, 0.78, to=(24050, PZ - 100, 0.82))
    pic = S["tombpic"] = add(Print("P07T", 14500, PZ, 3900, rot=-0.8, t_in=L(60) - 0.1))
    p.hold(60, 14500, PZ, 0.78, lead=0.75, tail=0.2)
    tp = (10300, PZ)
    add(TombPlan(*tp, L(61) - 0.1, W(61, "একটা") - 0.05, W(61, "আটটা") - 0.9, L(67) + 0.7))
    p.hold(61, *tp, 0.62, to=(tp[0], tp[1] + 60, 0.68))
    p.pic("P15", 6300, PZ, 3000, L(62) - 0.1, 1.2, ("সমাধির ভেতর", 6300, PZ - 780, W(62, "সাদা") - 0.1, 165), Marble)
    p.hold(62, 6300, PZ, 0.84)
    add(Tiles(6300, PY, L(63) - 0.1, W(63, "মোটে") - 0.4, W(64, "বাকিগুলো") - 0.2))
    p.hold(63, 6300, PY, 0.7, to=(6300, PY + 80, 0.76)); p.hold(64, 6300, PY + 60, 0.76, to=(6300, PY + 60, 0.7), lead=0.3)
    add(Corbel(1700, PY, L(65) - 0.1, W(65, "ধাপে") - 0.6, L(66) - 0.3))
    p.hold(65, 1700, PY - 50, 0.64, to=(1700, PY - 150, 0.74))
    add(Print("P07G", 1700, PZ, 2900, rot=-1.0, t_in=L(66) - 0.1))
    p.hold(66, 1700, PZ - 50, 0.72, to=(1700, PZ - 150, 0.88))
    p.film.shot(L(67) + 0.75, *tp, 0.62, 0.3); p.film.shot(E(67), tp[0] + 500, tp[1] + 500, 0.98, 0.0)
    add(Card(tp[0], PZ + 3900, 3300, 1750, W(68, "শামসাদ") - 0.3, title="শামসাদ বেগম?", lines=("পরিচয় নিশ্চিত নয়",), accent=(190, 30, 24), title_size=400, body_size=230))
    p.hold(68, tp[0], PZ + 3900, 0.7, to=(tp[0], PZ + 3920, 0.78))
    p.film.shot(L(69) + 0.8, 14700, PZ - 60, 0.98, 0.3); p.film.shot(E(69) + 0.3, 14500, PZ, 0.64, -0.2, strength=0.4)


# ---------------------------------------------------------------------------------------- 7: he leaves
def leaves(p):
    L, E, W, S, add = p.L, p.E, p.W, p.S, p.add
    bn, dh = S["bengal"], S["dhaka"]
    p.hold(70, FX, FY, 0.46, to=(FX, FY, 0.4), lead=0.75, strength=0.45)
    hg, su, mu = bn.place("Hughli"), bn.place("Sutanuti"), bn.place("Murshidabad"); out = L(74) + 0.2
    add(XMarker(*hg, "হুগলি", t_in=W(71, "ইংরেজ"), t_out=out, side="left", size=1.5, label_size=140))
    add(PlanTag("ইস্ট ইন্ডিয়া কোম্পানি", hg[0] - 250, hg[1] - 640, W(71, "ইস্ট"), t_out=L(74), size=150, rgb=(40, 74, 120)))
    p.hold(71, hg[0] - 200, hg[1] - 150, 0.8, to=(hg[0] - 200, hg[1] - 80, 1.05), lead=0.85, strength=0.4)
    p.year("১৬৮৬", hg[0] + 900, hg[1] - 60, 460, W(72, "ষোলোশো") + 0.1, t_out=L(73) + 0.3)
    add(Route(hg, su, t_in=W(72, "পিছু") - 0.4, dur=0.8, bend=-0.35, width=18, t_out=out, rgb=(226, 60, 44)))
    p.hold(72, hg[0] + 150, hg[1] + 60, 1.05, to=(hg[0] + 150, hg[1] + 120, 1.12), lead=0.4, strength=0.4)
    add(XMarker(*su, "সুতানুটি", t_in=W(73, "সুতানুটি") - 0.1, t_out=out, side="left", size=1.5, label_size=140))
    p.film.shot(W(73, "সুতানুটি"), su[0] - 150, su[1] - 60, 1.25, 0.2, strength=0.45); p.film.shot(E(73) + 0.1, su[0] - 100, su[1] - 60, 1.32, 0.0, strength=0.45)
    p.year("১৬৮৮", dh[0] - 350, dh[1] - 1000, 560, W(74, "ষোলোশো") + 0.2, t_out=L(76) + 0.2)
    add(XMarker(*dh, "ঢাকা", t_in=L(74) + 0.2, t_out=L(79), size=2.4, label_size=170))
    add(Route(dh, bn.w((-0.062, -0.036)), t_in=W(74, "ছেড়ে") - 0.5, dur=1.3, bend=-0.12, width=26, t_out=L(76)))
    p.hold(74, dh[0] - 700, dh[1] - 350, 0.66, to=(dh[0] - 1000, dh[1] - 420, 0.62), lead=0.8, strength=0.35)
    add(Counter(dh[0] - 1300, dh[1] + 900, 900, 24, W(75, "চব্বিশ") - 0.4, dur=0.8, caption="বছর", digits="bn", t_out=L(76) + 0.2))
    p.hold(75, dh[0] - 900, dh[1] + 250, 0.66, lead=0.5, strength=0.35)
    add(XMarker(*mu, "মুর্শিদাবাদ", t_in=W(76, "মুর্শিদাবাদে") - 0.2, t_out=L(79), side="left", size=2.4, label_size=170))
    add(Route(dh, mu, t_in=W(76, "সরে") - 0.4, dur=0.9, bend=0.16, width=26, t_out=L(79)))
    p.hold(76, (dh[0] + mu[0]) / 2 - 330, (dh[1] + mu[1]) / 2 + 50, 0.64, lead=0.5, strength=0.35)
    e = add(Print("P07D", 38300, -400, 3600, rot=0.8, t_in=L(77) - 0.2)); e.dim = lambda t: 0.62 * ramp(t, L(77) + 0.4, 1.6)
    p.hold(77, 38300, -430, 0.74, to=(38300, -400, 0.68), lead=0.9, strength=0.6)
    add(Print("P02W", 38300, 4200, 3000, rot=-1.0, t_in=L(78) - 0.1))
    p.hold(78, 38300, 4000, 0.76, to=(38200, 4100, 0.92), tail=0.4)


# ---------------------------------------------------------------------------------------- 8: ruin
UX, UY = -14500, 6600


def ruin(p):
    L, E, W, S, add = p.L, p.E, p.W, p.S, p.add
    add(Print("P02", UX, UY, 3900, rot=-1.0, t_in=L(79) - 0.2))
    p.hold(79, UX + 250, UY - 250, 1.05, to=(UX, UY, 0.74), lead=0.95, strength=0.6)
    gx = UX + 4500
    add(Gate(gx, UY, L(80) - 0.1, gilt=True, w=3100, h=3500, rot=1.0))
    p.year("১৭৮৭", gx, UY + 1350, 560, W(80, "সতেরোশো") + 0.2, t_out=W(80, "ইউরোপের"))
    add(Tag("জোফানি, ১৭৮৭", gx, UY + 1180, W(80, "ইয়োহান") - 0.1, size=230, rot=1.0))
    p.hold(80, gx, UY + 20, 0.55, to=(gx, UY + 20, 0.59))
    dx = UX + 9300; pic = add(Print("P02", dx, UY, 4300, rot=-0.8, t_in=L(81) - 0.1))
    add(Tag("চার্লস ডয়লি, ১৮১৬", dx - 1100, UY - 1100, W(81, "চার্লস") - 0.1, size=175, rot=-0.8))
    p.hold(81, dx, UY, 0.7, to=(dx, UY, 0.74))
    rx, ry = p.doc.on(pic, 0.36, 0.86)
    add(PenMark("underline", rx, ry - 30, 2500, 90, t_in=W(82, "নদী") - 0.35, dur=0.6, width=30, seed=3, rgb=(246, 206, 46)))
    p.hold(82, dx, UY + 100, 0.86, to=(rx + 350, ry - 380, 1.12), lead=0.4)
    mx = UX + 14100
    add(Print("P07W", mx, UY, 4200, rot=0.9, t_in=L(83) - 0.1)); add(Tag("আজকের কেল্লা", mx - 1200, UY - 760, W(83, "নেই") - 0.2, size=175, rot=0.9))
    p.hold(83, mx, UY, 0.7, to=(mx, UY + 60, 0.82))
    nx = UX + 18700
    p.year("১৮৪৪", nx, UY - 500, 850, W(84, "আঠারোশো") + 0.15)
    add(BigText("লালবাগ", nx, UY + 350, 640, W(84, "লালবাগ") - 0.05, rgb=(240, 96, 72)))
    p.hold(84, nx, UY - 280, 0.78, to=(nx, UY - 180, 0.84))
    add(BigText("কিল্লা আওরঙ্গাবাদ", nx, UY + 1250, 400, L(85) - 0.6, rgb=(206, 200, 188)))
    add(PenMark("strike", nx, UY + 1130, 3000, 120, t_in=W(85, "হারিয়ে") - 0.2, dur=0.4, width=34, rgb=RED))
    p.hold(85, nx, UY + 900, 0.86, lead=0.35)
    fx = UX + 23200; ph = add(Print("P03M", fx, UY, 3900, rot=0.8, t_in=L(86) - 0.1))
    add(Tag("১৮৫০-এর দশক", fx - 900, UY - 980, W(86, "পঞ্চাশের") - 0.2, size=175, rot=0.8))
    hand = p.doc.on(ph, 0.5, 0.93)
    p.film.shot(L(86) + 0.6, fx, UY, 0.68, 0.3); p.film.shot(W(86, "পরী"), fx, UY + 80, 0.76, 0.0); p.film.shot(E(86) + 0.35, hand[0], hand[1] - 480, 0.96, -0.2)


# ---------------------------------------------------------------------------------------- 9: 1857
VX, VY, VZ, VQ = -14800, 12200, 16700, 21400


def revolt(p):
    L, E, W, S, add, film = p.L, p.E, p.W, p.S, p.add, p.film
    bn, dh = S["bengal"], S["dhaka"]; ctg = bn.place("Chattogram")
    film.cue("riser", L(87) - 0.9, 0.4, dur=1.0)
    add(BigText("১৮৫৭", VX, VY + 350, 1300, W(87, "আঠারোশো") + 0.05, bar=RED, bar_h=1.0, rgb=(250, 244, 232), shadow=False, hit=0.7))
    p.hold(87, VX, VY - 50, 0.72, to=(VX, VY - 50, 0.8), lead=0.75)
    add(Print("P03", VX + 4600, VY, 3700, rot=1.0, t_in=L(88) - 0.1)); add(Tag("লালবাগ, ১৮৫০-এর দশক", VX + 3700, VY - 920, L(88) + 0.6, size=170, rot=1.0))
    p.hold(88, VX + 4600, VY, 0.78, to=(VX + 4300, VY + 60, 0.92))
    out = L(101)
    add(XMarker(*ctg, "চট্টগ্রাম", t_in=L(89) + 0.4, t_out=out, side="left", size=2.4, label_size=170))
    p.year("১৮ নভেম্বর", ctg[0] - 2150, ctg[1] - 900, 400, W(89, "নভেম্বর") + 0.15, t_out=L(90) + 0.7)
    p.hold(89, ctg[0] - 800, ctg[1] - 450, 0.78, lead=0.85, strength=0.4)
    add(XMarker(*dh, "ঢাকা", t_in=W(90, "ঢাকায়") - 0.2, t_out=out, size=2.4, label_size=170))
    add(Route(ctg, dh, t_in=L(90) + 0.1, dur=1.1, bend=0.14, width=30, t_out=out, rgb=(226, 44, 34)))
    p.hold(90, (ctg[0] + dh[0]) / 2, (ctg[1] + dh[1]) / 2, 0.72, to=(dh[0] + 250, dh[1] + 150, 0.94), strength=0.35)
    gx = VX + 9300
    add(Print("P06", gx, VY, 3500, rot=-0.9, t_in=L(91) - 0.1)); p.year("২২ নভেম্বর", gx, VY + 600, 520, W(91, "নভেম্বর") - 0.4)
    add(Tag("কেল্লা, ১৯৬৭ সালের ছবি", gx - 700, VY - 960, L(91) + 0.9, size=150, rot=-0.9))
    p.hold(91, gx, VY, 0.8, to=(gx, VY + 20, 0.9), lead=0.75)
    add(Counter(VX - 900, VZ + 250, 1000, 90, W(92, "নব্বই") - 0.35, dur=0.6, caption="ব্রিটিশ পক্ষ", digits="bn", rgb=(150, 186, 226)))
    add(Counter(VX + 1500, VZ + 250, 1000, 200, W(92, "দুইশো") - 0.5, dur=0.6, caption="সিপাহি", digits="bn", rgb=(240, 120, 96)))
    p.hold(92, VX + 200, VZ + 50, 0.78, lead=0.75, tail=0.35)
    bx = VX + 6700
    add(Battle(bx, VZ, L(93) - 0.1, W(93, "দাঁড়িয়ে") - 0.4, W(93, "দুটো") - 0.2, W(95, "কামানের")))
    p.film.shot(L(93) + 0.9, bx, VZ - 300, 0.58, 0.2, strength=0.3); p.film.shot(W(93, "দুটো"), bx, VZ - 200, 0.66, 0.0, strength=0.4); p.film.shot(E(93), bx, VZ - 160, 0.7, 0.0, strength=0.4)
    add(Stamp("প্রতিরোধ", bx, VZ + 620, size=560, rot=-7, rgb=RED, t_in=W(94, "ছাড়লেন") - 0.05, t_out=L(95) - 0.3)); film.shake(W(94, "শুরু"), 16, 0.6); film.cue("boom", W(94, "শুরু"), 0.6)
    p.hold(94, bx, VZ + 200, 0.62, lead=0.4, strength=0.4)
    p.film.shot(L(95) + 0.5, bx, VZ + 450, 0.8, 0.2, strength=0.4); p.film.shot(W(95, "কিশোর"), bx, VZ + 180, 0.95, 0.0, strength=0.4)
    kx = VX + 11900
    add(Counter(kx, VZ + 100, 1000, 17, W(95, "সতেরো") - 0.5, dur=0.6, caption="বছর · আর্থার মেয়ো", digits="bn"))
    p.film.shot(W(95, "সতেরো") - 0.7, bx, VZ + 100, 1.0, 0.0, strength=0.4); p.film.shot(W(95, "সতেরো") - 0.05, kx, VZ - 100, 0.8, 0.2); p.film.shot(E(95) + 0.05, kx, VZ - 90, 0.84, 0.1)
    add(Medal(kx, VZ + 4200, L(96) - 0.1)); add(Tag("ভিক্টোরিয়া ক্রস", kx + 2650, VZ + 4150, W(96, "বীরত্বের") - 0.2, size=300, rot=0.0))
    p.hold(96, kx + 1150, VZ + 4250, 0.66)
    add(BlankCards(VX - 900, VQ, 7, L(97) + 0.1))
    p.hold(97, VX + 1500, VQ, 0.72, to=(VX + 3000, VQ, 0.62), lead=0.75, tail=0.4, strength=0.5)
    add(PaperDoc(VX - 1000, VQ + 3350, 1800, 2750, rot=-1.2, t_in=L(98) - 0.1, header=(("চিঠি", 260, "cond"), ("প্রতীকী", 110, "labelm")), rows=11))
    add(Counter(VX + 1500, VQ + 3600, 1200, 30, W(98, "ত্রিশ") - 0.5, dur=0.7, caption="জন সিপাহি", digits="bn"))
    p.hold(98, VX + 100, VQ + 3400, 0.74, to=(VX + 400, VQ + 3420, 0.8))
    qx = VX + 6400
    add(Card(qx, VQ + 3400, 3700, 1900, L(99) - 0.1, title="আন্টাঘর ময়দান", lines=("১৮৫৭",), rgb=(16, 14, 14), text_rgb=(236, 228, 212), accent=RED, title_size=440, body_size=300))
    p.hold(99, qx, VQ + 3400, 0.72, to=(qx, VQ + 3420, 0.8), strength=0.7)
    p.year("বাহাদুর শাহ পার্ক", qx, VQ + 5450, 440, W(100, "বাহাদুর") - 0.05); add(BigText("আজ", qx, VQ + 4830, 300, W(100, "আজকের") - 0.05))
    p.hold(100, qx, VQ + 4850, 0.7, lead=0.5, tail=0.3)


# ---------------------------------------------------------------------------------------- 10 and 11: under the fort
TX2, TY2 = 5200, 25600


def under(p):
    L, E, W, S, add, film, plan = p.L, p.E, p.W, p.S, p.add, p.film, p.S["plan"]
    add(Tunnel(TX2, TY2, L(101) - 0.4, W(102, "সুড়ঙ্গ") - 0.5, L(103) + 0.3, 2.6))
    p.film.shot(L(101) + 1.1, TX2 - 3700, TY2 - 1150, 0.62, 0.3, strength=0.4); p.film.shot(E(101) + 0.1, TX2 - 3500, TY2 - 300, 0.62, 0.0, strength=0.5)
    add(PlanTag("সুড়ঙ্গ", TX2 - 1900, TY2 + 10, W(102, "সুড়ঙ্গ"), t_out=L(103) + 0.6, size=250)); p.hold(102, TX2 - 3100, TY2 - 500, 0.68, to=(TX2 - 2900, TY2 - 250, 0.8), strength=0.45)
    p.film.shot(L(103) + 0.5, TX2 - 1600, TY2 - 150, 0.5, 0.0, strength=0.35); p.film.shot(E(103) + 0.05, TX2 + 2100, TY2 - 200, 0.42, 0.0, strength=0.3)
    mx, my = 16200, 25600
    add(TunnelMouth(mx, my, L(104) - 0.15, L(104) + 0.4, E(104) - L(104) + 0.2, L(105)))
    p.hold(104, mx, my + 150, 0.72, to=(mx, my + 100, 0.86), strength=0.4)
    p.film.shot(E(105) + 0.7, mx, my + 80, 0.9, 0.0, strength=0.9)
    add(Stamp("লোককথা", TX2 + 300, TY2 - 1650, size=560, rot=-5, rgb=(255, 84, 56), t_in=W(106, "কোনো") - 0.05))
    p.hold(106, TX2 + 100, TY2 - 500, 0.36, to=(TX2 + 100, TY2 - 700, 0.42), lead=0.85, strength=0.3)
    sx, sy = 23800, 25000
    add(Strata(sx, sy, L(107) - 0.2, (W(107, "কোদাল") - 0.4, L(113) + 0.5, L(114) + 0.4)))
    p.hold(107, sx, sy - 2300, 0.62, lead=0.85, tail=0.3)
    dx = 30000; yr = 12600
    p.year("১৯১০", dx, yr + 250, 1000, W(108, "উনিশশো") + 0.1)
    p.hold(108, dx, yr - 100, 0.74, lead=0.75)
    add(Print("P04", dx + 4700, yr, 3800, rot=-0.9, t_in=L(109) - 0.1)); add(Tag("ছবি: ১৯৬৭", dx + 3700, yr - 1060, L(109) + 0.8, size=170, rot=-0.9))
    p.year("১৯৪৭–১৯৭০", dx + 4700, yr + 900, 560, W(109, "উনিশশো") + 0.1, t_out=W(109, "এবার") + 1.4)
    p.hold(109, dx + 4700, yr, 0.74, to=(dx + 4300, yr + 120, 0.94))
    p.year("২৬–২৭", 27600, FY - 700, 900, W(111, "ছাব্বিশ") - 0.05); add(BigText("স্থাপনার চিহ্ন", 27600, FY - 80, 340, W(111, "ছাব্বিশ") + 0.3))
    p.hold(110, FX - 700, FY, 0.46, to=(FX - 700, FY, 0.5), lead=0.8, strength=0.25)
    p.film.shot(W(111, "অনেক"), FX, FY, 0.42, 0.2, strength=0.2); p.film.shot(W(111, "সব") + 0.2, FX + 3300, FY, 0.34, 0.0, strength=0.2); p.film.shot(E(111), 26500, FY - 500, 0.5, -0.2, strength=0.3)
    p.pic("P09", dx + 9000, yr, 3300, L(112) - 0.15, 1.1, ("মুঘল পানির নালা", dx + 8300, yr - 900, L(112) + 0.7, 170), Fountains)
    p.hold(112, dx + 9000, yr, 0.86, lead=0.8)
    p.hold(113, sx, sy + 100, 0.66, to=(sx, sy + 350, 0.72), lead=0.8)
    p.hold(114, sx, sy + 1900, 0.72, to=(sx + 200, sy + 2150, 0.8))
    p.film.shot(L(115) + 0.6, sx, sy + 1200, 0.5, 0.2, strength=0.3); p.film.shot(E(115) + 0.2, sx, sy - 100, 0.3, 0.0, strength=0.2)


# ---------------------------------------------------------------------------------------- 12: today
def today(p):
    L, E, W, S, add, film = p.L, p.E, p.W, p.S, p.add, p.film
    x0, y0 = 30600, 17600
    add(Print("P07D", x0, y0, 3700, rot=-0.9, t_in=L(116) - 0.2)); p.year("মার্চ ২০২৩", x0, y0 + 980, 500, W(116, "মার্চে") - 0.4, t_out=E(116) + 0.3)
    p.hold(116, x0, y0, 0.76, to=(x0, y0 + 100, 0.86), lead=0.9)
    add(Card(x0 + 4600, y0, 3500, 2000, L(117) - 0.1, title="ইউনেস্কো", lines=("সম্ভাব্য তালিকা", "মে ২০২৩"), accent=(52, 104, 160), title_size=520, body_size=300))
    p.hold(117, x0 + 4600, y0, 0.72, to=(x0 + 4600, y0, 0.8))
    p.pic("P16", x0 + 9000, y0, 2900, L(118) - 0.1, 1.0, ("কেল্লার জাদুঘর", x0 + 8500, y0 - 760, W(118, "জাদুঘর") - 0.1, 165),
          lambda x, y, t: Card(x, y - 60, 3000, 1500, t, title="কেল্লার জাদুঘর", lines=("মুঘল ছবি, মুদ্রা, তলোয়ার",), accent=GREEN, title_size=390, body_size=230))
    p.hold(118, x0 + 9000, y0 + 40, 0.84, to=(x0 + 9000, y0 - 40, 0.98))
    y1 = y0 + 5200
    w = add(Print("P07W", x0 + 7600, y1, 5000, rot=-0.6, t_in=L(119) - 0.1))
    p.year("১৮ একর", x0 + 6200, y1 - 780, 440, W(119, "আঠারো") - 0.05, t_out=L(121))
    p.hold(119, x0 + 7500, y1, 0.6, to=(x0 + 7600, y1 + 120, 0.72), lead=0.8)
    p.pic("P19", x0 + 1900, y1, 3900, L(120) - 0.1, 0.9, None, lambda x, y, t: Print("P01", x, y, 3900, rot=0.9, t_in=t))
    p.hold(120, x0 + 1900, y1, 0.78, to=(x0 + 1950, y1 + 60, 0.88))
    tx, ty = p.doc.on(w, 0.64, 0.52)
    p.hold(121, x0 + 7600, y1 + 500, 0.7, to=(tx, ty, 1.0), lead=0.7, tail=0.2)
    p.hold(122, FX, FY + 100, 0.42, to=(FX, FY, 0.46), lead=0.95, strength=0.2)
    p.hold(123, EX + 60, 60, 0.74, to=(EX + 60, 40, 0.82), lead=0.75, tail=0.2)
    S["fort"].dim = fort_dim(p)
    p.film.shot(L(124) + 0.6, EX + 60, 20, 0.86, 0.0, strength=0.75); p.film.shot(E(124) + 0.1, EX + 60, 0, 0.9, 0.0, strength=0.92)
    p.film.shot(L(125) + 0.7, 0, 0, 0.84, -0.4, strength=0.5); p.film.shot(W(125, "মাঝখানে"), 300, 60, 0.88, 0.0)
    p.film.shot(E(125) + 0.1, GX, 120, 0.86, 0.3, strength=0.6); p.film.shot(E(125) + 1.2, GX, 60, 0.94, 0.2, strength=0.7)
    cx, cy = 3900, 3420
    add(Credits(cx, cy, E(125) + 1.5, p.doc))
    p.film.shot(E(125) + 2.6, cx, cy, 0.56, 0.0); p.film.shot(E(125) + 6.8, cx, cy, 0.58, 0.0)
    p.film.shot(film.duration - 1.5, 12500, 9200, 0.060, 0.0, radius=60000, strength=0.05)


class Credits(Sheet):
    """Closing sheet: who took the photographs, read from photos.json, and what else the film is made of."""

    def __init__(self, x, y, t_in, doc):
        super().__init__(x, y, 5600, 3150, t_in, note=None)
        by = {}
        for q in json.loads((doc.dir / "photos.json").read_text())["photos"]:
            if q.get("credit"):
                by.setdefault((" ".join(NAMES.get(q["credit"], q["credit"]).split()), LICENCE.get(q["license"], q["license"])), []).append(q["id"])
        self.names = [f"{n}  ({l})" for n, l in by]

    def art(self, c, res, t):
        draw_text(c, res, "ছবির কৃতজ্ঞতা", 0, -1130, 330, "cond", (122, 44, 32), 1, 0.02, "center")
        half = (len(self.names) + 1) // 2; step = min(260, 1700 / max(1, half))
        for i, n in enumerate(self.names):
            draw_text(c, res, n, -2550 + 2620 * (i // half), -760 + step * (i % half), 132, "labelm", (40, 34, 28), 0.95, 0, "left")
        for k, line in enumerate(("ছবি: Wikimedia Commons  ·  মানচিত্র: Natural Earth", "ধারাভাষ্য কৃত্রিম কণ্ঠে  ·  আঁকা নকশাগুলো প্রতীকী")):
            draw_text(c, res, line, 0, 1130 + 210 * k, 140, "labelm", (110, 60, 40), 1, 0, "center")


NAMES = {"Unknown authorUnknown author": "অজানা আলোকচিত্রী", "Sir Charles D'Oyly, 7th Baronet": "Charles D'Oyly"}
LICENCE = {"Public domain": "পাবলিক ডোমেইন"}


def fort_dim(p):
    L, E, W = p.L, p.E, p.W
    return lambda t: 0.45 * ramp(t, W(5, "শোকের"), E(5) - W(5, "শোকের")) + 0.35 * ramp(t, L(124), 1.6)


class Glow(Item):
    """The rivers of the map light up for one beat."""
    z = 7

    def __init__(self, rivers, t_in, t_out):
        super().__init__(t_in, t_out)
        self.rivers = rivers

    def bounds(self, res):
        return self.rivers.map.sheet()

    def cues(self):
        return [("shimmer", self.t_in, 0.5, {})]

    def draw(self, c, res, t):
        a = ramp(t, self.t_in, 0.5) * self.fade(t)
        if a <= 0:
            return
        c.save(); c.clipRect(self.rivers.map.sheet().makeInset(70, 70))
        for path, w in self.rivers.paths:
            c.drawPath(path, paint((110, 226, 240), 0.55 * a, stroke=w * 2.4, blur=40)); c.drawPath(path, paint((190, 244, 250), 0.95 * a, stroke=w * 0.7))
        c.restore()


def build_film(doc):
    film = Film(doc.duration, fps=30, look="wall")
    p = Part(doc, film)
    for part in (opening, capital, shaista, prince, build, pari, leaves, ruin, revolt, under, today):
        part(p)
    film.fade_in, film.fade_out = 1.0, 1.4
    film.room_tone = [[doc.E(125) - 0.4, doc.duration - 0.6]]
    return film
