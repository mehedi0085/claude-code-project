#!/usr/bin/env python3
"""Free natural voice for every take, with exact word times (Microsoft Edge's online read-aloud voices).

  pip install edge-tts
  python3 tts_edge.py --project my-film                              # bn-BD male voice when the script is Bangla
  python3 tts_edge.py --project my-film --voice bn-BD-NabanitaNeural --rate=-5%
  python3 tts_edge.py --list bn

No key, no account, no cost. Needs internet access to speech.platform.bing.com. It is an unofficial client
for a consumer feature: fine for drafts and personal films; for paid client work check Microsoft's terms or
use Piper (offline, open models) through tts_say.py --cmd, or a recorded human voice.

Reads each take in one call so the delivery stays even. The service reports when every word starts, so this
also writes:
  audio/words.json                 word times per line: doc.W() and the captions land exactly on the word
  audio/overrides.json cut_before  where each line starts in its take: split_takes.py cuts there, no guessing
Then run split_takes.py and build_narration.py as usual.
"""
import argparse
import asyncio
import json
import os
import pathlib
import re
import subprocess
import sys

import textkit

DEFAULTS = {"bn": "bn-BD-PradeepNeural", "hi": "hi-IN-MadhurNeural", "ur": "ur-PK-AsadNeural", "ar": "ar-EG-ShakirNeural", "en": "en-GB-RyanNeural"}


def guess_lang(text):
    for lo, hi, lang in ((0x0980, 0x09FF, "bn"), (0x0900, 0x097F, "hi"), (0x0600, 0x06FF, "ar")):
        if sum(lo <= ord(c) <= hi for c in text) > 0.3 * len(re.sub(r"\s", "", text)):
            return lang
    return "en"


async def speak(edge_tts, text, voice, rate, pitch):
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    audio, words = b"", []
    async for ch in edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary", proxy=proxy).stream():
        if ch["type"] == "audio":
            audio += ch["data"]
        elif ch["type"] == "WordBoundary":
            words.append((ch["text"], ch["offset"] / 1e7, ch["duration"] / 1e7))
    return audio, words


def locate(words, vo):
    """Give each reported word its character offset in the whole take's text."""
    out, at = [], 0
    for w, t, d in words:
        w = textkit.nfc(w)
        i = vo.find(w, at)
        if i < 0:
            continue
        out.append((i, t, d)); at = i + len(w)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project")
    ap.add_argument("--voice", default=None)
    ap.add_argument("--rate", default="-4%", help="speed change, e.g. -10%% (a documentary read is a little slow)")
    ap.add_argument("--pitch", default="+0Hz")
    ap.add_argument("--only", default="", help="comma-separated take names to (re)record")
    ap.add_argument("--list", metavar="LANG", help="list voices for a language code and exit")
    a = ap.parse_args()
    try:
        import edge_tts
    except ImportError:
        sys.exit("pip install edge-tts")
    if a.list:
        for v in asyncio.run(edge_tts.list_voices(proxy=os.environ.get("HTTPS_PROXY"))):
            if v["ShortName"].startswith(a.list):
                print(v["ShortName"], v["Gender"])
        return
    if not a.project:
        ap.error("--project is required")
    proj = pathlib.Path(a.project)
    script = json.loads((proj / "script.json").read_text())
    tdir = proj / "audio" / "takes"; tdir.mkdir(parents=True, exist_ok=True)
    wp, op = proj / "audio" / "words.json", proj / "audio" / "overrides.json"
    allwords = json.loads(wp.read_text()) if wp.exists() else {}
    over = json.loads(op.read_text()) if op.exists() else {}
    cuts = over.setdefault("cut_before", {})
    only = {x.strip() for x in a.only.split(",") if x.strip()}
    voice = a.voice or DEFAULTS[guess_lang(" ".join(l["spoken"] for t in script["takes"] for l in t["lines"]))]
    for take in script["takes"]:
        name = take["take"]
        if only and name not in only:
            continue
        lines = [textkit.nfc(l["spoken"].strip()) for l in take["lines"]]
        text = "\n\n".join(l if l[-1] in textkit.SENTENCE_END else l + "." for l in lines)
        for attempt in range(3):
            try:
                audio, words = asyncio.run(speak(edge_tts, text, voice, a.rate, a.pitch)); break
            except Exception as e:                       # the service drops a connection now and then
                if attempt == 2:
                    sys.exit(f"{name}: {type(e).__name__}: {e}")
        raw = tdir / f"{name}.mp3"; raw.write_bytes(audio)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-ar", "48000", "-ac", "1", str(tdir / f"{name}.wav")], check=True)
        raw.unlink()
        spots, at, prev_end = locate(words, text), 0, 0.0
        for l, vo in zip(take["lines"], lines):
            start = text.index(vo, at); at = start + len(vo)
            mine = [(o - start, t, d) for o, t, d in spots if start <= o < at]
            key = str(l["id"]); cuts.pop(key, None); allwords.pop(key, None)
            if not mine:
                print(f"  line {key}: no word times reported; it will be timed by letter share"); continue
            t0, t1 = mine[0][1], mine[-1][1] + mine[-1][2]
            if prev_end:
                cuts[key] = round((prev_end + t0) / 2, 3)
            prev_end = t1
            allwords[key] = {"vo": vo, "duration": round(t1 - t0, 3), "words": [[o, round(t - t0, 3)] for o, t, _ in mine]}
        print(f"{name:<20} {len(lines)} lines  {prev_end:5.1f}s  {voice}")
    wp.write_text(json.dumps(allwords, ensure_ascii=False))
    op.write_text(json.dumps(over, indent=1))


if __name__ == "__main__":
    main()
