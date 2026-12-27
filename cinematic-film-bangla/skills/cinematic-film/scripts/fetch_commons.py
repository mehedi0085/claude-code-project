#!/usr/bin/env python3
"""Find and download archival images from Wikimedia Commons with their licence, and keep the credits.

  python3 fetch_commons.py search "wright brothers first flight 1903" --limit 12
  python3 fetch_commons.py category "Category:Wright Flyer" --limit 40
  python3 fetch_commons.py get --project my-film          # download every photos.json entry that has no file yet
  python3 fetch_commons.py credits --project my-film      # write credits.md from photos.json

photos.json entries name their source one of two ways:
  {"id": "P01", "kind": "photo", "commons": "File:Wright First Flight 1903Dec17.jpg"}
  {"id": "P07", "kind": "doc", "url": "https://.../full.jpg", "credit": "...", "license": "Public domain", "source": "..."}

For "commons" entries, `get` fills file, source, credit, license and license_ok from the file page's
metadata. It refuses a licence that is not public domain, CC0, CC BY or CC BY-SA unless you pass
--allow-nonfree (and then you own the rights question). "url" entries download as given: fill in
credit and licence yourself from the archive's record page (Library of Congress, National Archives).

Search tips: Commons search matches file names and descriptions, so search the archive's words
("first flight", "Kitty Hawk 1903"), then open the category of a good hit to see its siblings.
Large originals are fetched as 3200 px renders, which is more than a print on screen ever needs.
"""
import argparse
import html
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = "cinematic-film/1.0 (+https://github.com/Moh4696/open-3d-skills)"
tries = 7
FREE = re.compile(r"public domain|^pd\b|^pd-|cc0|cc[- ]by(?!.*\bnc\b)(?!.*\bnd\b)", re.I)


def wait_as_asked(e, extra):
    """Honour Retry-After. A long wait ends the run instead: what is done is saved, so run it again later."""
    ask = e.headers.get("Retry-After") or "0"
    ask = int(ask) if ask.isdigit() else 60
    if ask > 90:
        sys.exit(f"Wikimedia asks this address to wait {ask} s. Finished images are kept; run the same command again after that.")
    time.sleep(ask + extra)


def api(**params):
    params.update(format="json", formatversion="2")
    req = urllib.request.Request(API + "?" + urllib.parse.urlencode(params), headers={"User-Agent": UA})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < tries - 1:      # wait as long as the server asks
                wait_as_asked(e, 3 * (attempt + 1)); continue
            if e.code in (429, 503):
                sys.exit("Wikimedia is busy. Finished images are kept; run the same command again in about 10 minutes.")
            raise


def text(v):
    return html.unescape(re.sub(r"<[^>]+>", "", v or "")).strip()


def info(page):
    ii = (page.get("imageinfo") or [{}])[0]
    md = ii.get("extmetadata", {})
    g = lambda k: text(md.get(k, {}).get("value", ""))
    return {"title": page.get("title"), "w": ii.get("width"), "h": ii.get("height"), "mime": ii.get("mime"),
            "url": ii.get("url"), "thumb": ii.get("thumburl"), "source": ii.get("descriptionurl"),
            "license": g("LicenseShortName") or g("UsageTerms"), "license_url": g("LicenseUrl"),
            "credit": g("Artist") or g("Credit"), "date": g("DateTimeOriginal") or g("DateTime"),
            "desc": g("ImageDescription")[:160]}


IIPROP = dict(prop="imageinfo", iiprop="url|size|mime|extmetadata", iiurlwidth=1920)


SIZES = (3840, 1920, 1280, 960, 500, 330, 250)      # the widths Wikimedia renders for everyone; others get 429 for scripts


def render_url(d):
    """The largest standard-width render of a bitmap that is not wider than the file (or 1920 px, enough for a 4K board)."""
    w = next((s for s in SIZES if s <= min(d["w"] or 0, 1920)), None)
    m = re.match(r"(https://upload\.wikimedia\.org/wikipedia/commons)/(\w/\w\w/([^/?]+))(?:\?.*)?$", d["url"] or "")
    if not w or not m or not re.search(r"\.(jpe?g|png)$", m[3], re.I):
        return None
    return f"{m[1]}/thumb/{m[2]}/{w}px-{m[3]}"


def show(pages):
    for p in pages:
        d = info(p)
        ok = "free " if FREE.search(d["license"] or "") else "CHECK"
        print(f"[{ok}] {d['title']}\n        {d['w']}x{d['h']}  {d['license'] or 'no licence field'}  {d['credit'][:60]}  {d['date'][:20]}\n        {d['desc'][:120]}")


def cmd_search(a):
    r = api(action="query", generator="search", gsrsearch=a.query, gsrnamespace=6, gsrlimit=a.limit, **IIPROP)
    show(sorted((r.get("query") or {}).get("pages", []), key=lambda p: p.get("index", 0)))


def cmd_category(a):
    cat = a.category if a.category.startswith("Category:") else "Category:" + a.category
    r = api(action="query", generator="categorymembers", gcmtitle=cat, gcmtype="file", gcmlimit=a.limit, **IIPROP)
    show((r.get("query") or {}).get("pages", []))


def download(url, dst):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                dst.write_bytes(r.read()); return
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < tries - 1:
                wait_as_asked(e, 5 * (attempt + 1)); continue
            raise


def commons_title(p):
    return p["commons"] if p["commons"].startswith("File:") else "File:" + p["commons"]


def info_cache(proj, title):
    return proj / "assets" / "data" / f"commons_{re.sub(r'[^A-Za-z0-9]+', '_', title)[:80]}.json"


def prefetch_info(proj, photos):
    """File-page data for every photo still to fetch, up to 50 titles per request instead of one request each."""
    want = [t for t in (commons_title(p) for p in photos if p.get("commons") and not p.get("license")) if not info_cache(proj, t).exists()]
    for i in range(0, len(want), 50):
        q = api(action="query", titles="|".join(want[i:i + 50]), **IIPROP).get("query") or {}
        asked = {n["to"]: n["from"] for n in q.get("normalized", [])}
        for page in q.get("pages", []):
            if not page.get("missing"):
                c = info_cache(proj, asked.get(page["title"], page["title"]))
                c.parent.mkdir(parents=True, exist_ok=True); c.write_text(json.dumps(info(page), ensure_ascii=False))


def cmd_get(a):
    proj = pathlib.Path(a.project)
    spec = json.loads((proj / "photos.json").read_text())
    dst_dir = proj / "assets" / "photos"; dst_dir.mkdir(parents=True, exist_ok=True)
    refused = 0
    prefetch_info(proj, spec["photos"])
    for p in spec["photos"]:
        have = bool(p.get("file")) and (dst_dir / p["file"]).exists()
        if have and not a.force and (p.get("license") or not p.get("commons")):
            continue                     # downloaded and credited (or a local/url file the user credits by hand)
        if p.get("commons"):
            title = commons_title(p)
            cache = info_cache(proj, title)
            if cache.exists():               # a busy server refused the file last time: no need to ask for its page again
                d = json.loads(cache.read_text())
            else:
                pages = (api(action="query", titles=title, **IIPROP).get("query") or {}).get("pages", [])
                if not pages or pages[0].get("missing"):
                    print(f"{p['id']}: {title} not found on Commons"); refused += 1; continue
                d = info(pages[0])
                cache.parent.mkdir(parents=True, exist_ok=True); cache.write_text(json.dumps(d, ensure_ascii=False))
            ok = bool(FREE.search(d["license"] or ""))
            if not ok and not a.allow_nonfree:
                print(f"{p['id']}: REFUSED, licence {d['license']!r} is not free ({d['source']})"); refused += 1; continue
            url = render_url(d) or d["url"]
            if "svg" in (d["mime"] or ""):
                url = d["thumb"]
            ext = pathlib.Path(urllib.parse.urlparse(url).path).suffix.lower() or ".jpg"
            fname = p["file"] if have and not a.force else f"{p['id']}_{re.sub(r'[^A-Za-z0-9]+', '_', title[5:].rsplit('.', 1)[0])[:48]}{ext}"
            if not have or a.force:
                try:                             # an existing file only gets its credit and licence filled in
                    download(url, dst_dir / fname)
                except urllib.error.URLError as e:       # no such render: take the original file
                    if getattr(e, "code", None) in (429, 503):       # busy: the original is heavier, so stop instead
                        sys.exit("Wikimedia is busy. Finished images are kept; run the same command again in about 10 minutes.")
                    if url == d["url"] or "svg" in (d["mime"] or ""):
                        raise
                    print(f"{p['id']}: standard render unavailable ({getattr(e, 'code', '') or 'blocked'}), using the original")
                    download(d["url"], dst_dir / fname)
            p.update(file=fname, source=d["source"], credit=p.get("credit") or d["credit"], license=d["license"],
                     license_url=d["license_url"], date=d["date"], license_ok=ok)
            print(f"{p['id']}: {fname}  [{d['license']}]  {p['credit'][:50]}", flush=True)
            (proj / "photos.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")   # keep progress if a later one fails
            time.sleep(15)
        elif p.get("url"):
            ext = pathlib.Path(urllib.parse.urlparse(p["url"]).path).suffix.lower() or ".jpg"
            fname = f"{p['id']}{ext}"
            download(p["url"], dst_dir / fname)
            p["file"] = fname
            p.setdefault("license_ok", bool(FREE.search(p.get("license", ""))))
            print(f"{p['id']}: {fname}  [{p.get('license') or 'LICENCE NOT RECORDED'}]")
        else:
            print(f"{p['id']}: no 'commons' or 'url' and no file in assets/photos/; add one")
    (proj / "photos.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")
    if refused:
        sys.exit(f"{refused} image(s) not downloaded; replace them or decide on the rights yourself")


def cmd_credits(a):
    proj = pathlib.Path(a.project)
    spec = json.loads((proj / "photos.json").read_text())
    rows, unclear = [], []
    for p in spec["photos"]:
        lic = p.get("license") or "NOT RECORDED"
        if not p.get("license_ok", bool(FREE.search(lic))):
            unclear.append(p["id"])
        rows.append(f"| {p['id']} | {p.get('what', '')} | {p.get('credit', '')} | {lic} | {p.get('source', '')} |")
    md = ("# Image credits\n\n| ID | What | Credit | Licence | Source |\n|---|---|---|---|---|\n" + "\n".join(rows) + "\n")
    recs = [l for l in spec.get("recreations", [])]
    if recs:
        md += "\n## Recreations drawn in code\n\n" + "\n".join(f"- {r}" for r in recs) + "\n"
    if unclear:
        md += f"\n**Rights unclear:** {', '.join(unclear)}. Verify or replace before publishing anything monetised.\n"
    (proj / "credits.md").write_text(md)
    print(f"credits.md: {len(rows)} images" + (f", rights unclear for {', '.join(unclear)}" if unclear else ", all free"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("--limit", type=int, default=12)
    c = sub.add_parser("category"); c.add_argument("category"); c.add_argument("--limit", type=int, default=40)
    g = sub.add_parser("get"); g.add_argument("--project", required=True); g.add_argument("--force", action="store_true")
    g.add_argument("--allow-nonfree", action="store_true")
    k = sub.add_parser("credits"); k.add_argument("--project", required=True)
    a = ap.parse_args()
    {"search": cmd_search, "category": cmd_category, "get": cmd_get, "credits": cmd_credits}[a.cmd](a)


if __name__ == "__main__":
    main()
