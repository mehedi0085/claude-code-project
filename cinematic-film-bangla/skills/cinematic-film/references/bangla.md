# Bangla films

```bash
python3 scripts/new_project.py my-film --title "পাহাড়পুর"
python3 scripts/get_fonts.py --project my-film --lang bn
# write script.json, then:
python3 scripts/make_beats.py --project my-film
python3 scripts/tts_edge.py --project my-film          # bn-BD-PradeepNeural (male) is the default
python3 scripts/split_takes.py --project my-film && python3 scripts/build_narration.py --project my-film --tail 4.5
```

A complete worked example is in `assets/paharpur/` (script, scene, map, photo list).

## Script

- `spoken`: numbers as Bangla words ("একশো সাতাত্তরটি"). `text`: the caption form, with Bangla numerals ("১৭৭টি").
- Keep the same number of words in `text` and `spoken` where you can ("১৯২৩ সালে" / "উনিশশো তেইশ সালে" differ): lines whose words match one to one get exact caption timing, the rest fall back to letter share.
- 4 to 14 words a line; end with দাঁড়ি (।). Speech runs at about 13 letters a second, so 60 s is about 110 to 130 words.
- `doc.W(9, "তেইশ")` searches the spoken text. য়, ড়, ঢ় match however they were typed.
- When historians disagree, say so or use the safer wording ("পাল রাজাদের আমলে"), and record the source in `fact_notes`.

## Voices (free)

| Voice | |
| --- | --- |
| `bn-BD-PradeepNeural`, `bn-BD-NabanitaNeural` | Bangladesh, male and female. `tts_edge.py`, needs speech.platform.bing.com |
| `bn-IN-BashkarNeural`, `bn-IN-TanishaaNeural` | West Bengal |
| Piper `bn_BD-google-medium` | Offline: `tts_say.py --cmd 'piper -m bn_BD-google-medium.onnx -f {out} < {txt}'`; model from huggingface.co/rhasspy/piper-voices |
| The user's own recording | One file per take in `audio/takes/<take>.wav`; delete `audio/words.json` and `audio/overrides.json` first |

`tts_edge.py` is an unofficial client of a consumer service. For paid client work, use the user's own voice or check the terms.

## Type

- Roles map to Anek Bangla Condensed (cond), Hind Siliguri (label), Tiro Bangla (serif) and Galada (hand), all under the Open Font License.
- Use `size=` about 15% larger than for Latin caps; conjuncts need the room. Tracking is ignored on purpose, since a gap would break the matra.
- `BigText(bar=..., bar_h=1.0)` fits the yellow block to the ink, vowel signs included.
- `Counter(..., digits="bn")` rolls in Bangla numerals with lakh grouping (১,২৩,৪৫৬). Add `group=False` for a year.
- Captions: `burn_captions.py --style clean` reads best in Bangla.

## Network (cloud sessions)

Needs commons.wikimedia.org and upload.wikimedia.org (photos), speech.platform.bing.com (voice). Wikimedia limits shared cloud addresses: `fetch_commons.py` waits as long as the server asks and resumes where it stopped, so run it in the background and lay out the scene meanwhile. World map without jsDelivr: `https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson`.
