"""Text helpers for every script, not only Latin: letter counts for timing, and HarfBuzz shaping.

Skia's drawString places one glyph per character. That is fine for Latin but breaks Bangla, Hindi,
Arabic and friends, where letters join, reorder and form conjuncts. draw_text() in engine.py sends
such text here; Latin text keeps its original path.
"""
import functools
import re
import unicodedata

SILENT = {"\u09cd", "\u09bc", "\u094d", "\u093c"}      # virama and nukta carry no speaking time
SENTENCE_END = ".!?\u0964\u0965\u061f"                  # includes the danda and the Arabic question mark
BREAKS = SENTENCE_END + ",;:\u060c"
BN_DIGITS = str.maketrans("0123456789", "\u09e6\u09e7\u09e8\u09e9\u09ea\u09eb\u09ec\u09ed\u09ee\u09ef")


def nfc(s):
    return unicodedata.normalize("NFC", s)


def letters(s):
    """How many spoken letters a string has, in any script (a-z only counted 0 for Bangla)."""
    return sum(1 for ch in nfc(s) if unicodedata.category(ch)[0] in "LM" and ch not in SILENT)


def is_complex(s):
    """True for scripts that need shaping: Arabic family, all Indic scripts, SE Asian, Tibetan."""
    return any(0x0590 <= ord(ch) <= 0x109F or 0x1780 <= ord(ch) <= 0x17FF or 0xFB50 <= ord(ch) <= 0xFEFC for ch in s)


def bn_number(v):
    """12345678 -> ১,২৩,৪৫,৬৭৮ (lakh/crore grouping, Bangla digits)."""
    s = str(abs(int(v))); head, tail = s[:-3], s[-3:]
    if head:
        head = re.sub(r"(?<=\d)(?=(\d\d)+$)", ",", head); s = head + "," + tail
    return ("-" if v < 0 else "") + s.translate(BN_DIGITS)


@functools.lru_cache(maxsize=16)
def _hb_font(path):
    try:
        import uharfbuzz as hb
    except ImportError:
        raise SystemExit("Bangla/Hindi/Arabic text needs HarfBuzz: pip install uharfbuzz")
    face = hb.Face(hb.Blob.from_file_path(path))
    return hb.Font(face), face.upem


@functools.lru_cache(maxsize=4096)
def shape(path, text):
    """[(glyph id, cluster, x advance, x offset, y offset)] in em units, clusters as string indexes."""
    import uharfbuzz as hb
    font, upem = _hb_font(path)
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(font, buf)
    out = tuple((i.codepoint, i.cluster, p.x_advance / upem, p.x_offset / upem, p.y_offset / upem)
                for i, p in zip(buf.glyph_infos, buf.glyph_positions))
    missing = sorted({text[c] for g, c, *_ in out if g == 0})
    if missing:
        print(f"warning: font {path.rsplit('/', 1)[-1]} has no glyph for {missing} in {text!r}")
    return out
