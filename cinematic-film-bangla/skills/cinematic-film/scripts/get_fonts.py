#!/usr/bin/env python3
"""Fetch open-licensed fonts for any text role this machine cannot match (Linux and Windows lack the
Mac faces the looks were designed with), into <project>/fonts/<role>.ttf where the engine finds them.

  python3 get_fonts.py --project my-film            # only roles that would fall back to the system default
  python3 get_fonts.py --project my-film --force    # replace them all

  python3 get_fonts.py --project my-film --lang bn  # also Bangla faces, as fonts/<role>_bn.ttf

  cond -> Bebas Neue (SIL Open Font License): condensed caps for labels, numbers, stamps, captions
  hand -> Homemade Apple (Apache 2.0): handwriting for ledger entries

Both come from the Google Fonts repository on GitHub. Keep the licence notes with the project if
you share it.
"""
import argparse
import pathlib
import sys
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
UA = "cinematic-film/1.0 (+https://github.com/Moh4696/cinematic-skill)"
FONTS = {
    "cond": ("https://raw.githubusercontent.com/google/fonts/main/ofl/bebasneue/BebasNeue-Regular.ttf", "Bebas Neue", "SIL Open Font License 1.1"),
    "hand": ("https://raw.githubusercontent.com/google/fonts/main/apache/homemadeapple/HomemadeApple-Regular.ttf", "Homemade Apple", "Apache License 2.0"),
}


G = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
OFL = "SIL Open Font License 1.1"
LANG_FONTS = {
    "bn": {
        # role: (url, name, licence, variable-font axes to freeze)
        "cond": (G + "anekbangla/AnekBangla%5Bwdth,wght%5D.ttf", "Anek Bangla Condensed ExtraBold", OFL, {"wdth": 75, "wght": 800}),
        "label": (G + "hindsiliguri/HindSiliguri-Bold.ttf", "Hind Siliguri Bold", OFL, None),
        "labelm": (G + "hindsiliguri/HindSiliguri-SemiBold.ttf", "Hind Siliguri SemiBold", OFL, None),
        "serif": (G + "tirobangla/TiroBangla-Regular.ttf", "Tiro Bangla", OFL, None),
        "mono": (G + "tirobangla/TiroBangla-Regular.ttf", "Tiro Bangla", OFL, None),
        "hand": (G + "galada/Galada-Regular.ttf", "Galada", OFL, None),
    },
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--lang", choices=sorted(LANG_FONTS), help="also fetch faces for this script")
    a = ap.parse_args()
    from engine import resolve_typeface
    fdir = pathlib.Path(a.project) / "fonts"; fdir.mkdir(parents=True, exist_ok=True)
    notes = []
    for role, (url, name, lic) in FONTS.items():
        _, desc = resolve_typeface(role, fdir)
        if not a.force and not desc.startswith("system default"):
            print(f"{role:<5} already {desc}"); continue
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            (fdir / f"{role}.ttf").write_bytes(r.read())
        print(f"{role:<5} -> fonts/{role}.ttf  ({name}, {lic})")
        notes.append(f"{role}.ttf: {name}, {lic}, from {url}")
    for role, (url, name, lic, axes) in LANG_FONTS.get(a.lang, {}).items():
        dst = fdir / f"{role}_{a.lang}.ttf"
        if dst.exists() and not a.force:
            print(f"{role:<6} already {dst.name}"); continue
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            dst.write_bytes(r.read())
        if axes:
            from fontTools.ttLib import TTFont            # pip install fonttools
            from fontTools.varLib import instancer
            instancer.instantiateVariableFont(TTFont(dst), axes).save(dst)
        print(f"{role:<6} -> fonts/{dst.name}  ({name}, {lic})")
        notes.append(f"{dst.name}: {name}, {lic}, from {url}")
    if notes:
        with open(fdir / "LICENSES.txt", "a") as f:
            f.write("\n".join(notes) + "\n")


if __name__ == "__main__":
    main()
