# Changes from Moh4696/cinematic-skill 1.0.0 (commit bf43556, MIT)

Added
- `textkit.py`: HarfBuzz shaping (Bangla conjuncts), letter counts for any script, Bangla numerals
- `tts_edge.py`: free voices with exact word times; `doc.W()` and captions use them
- `get_fonts.py --lang bn`; `Counter(digits="bn", group=...)`; `references/bangla.md`; `assets/paharpur/` example

Fixed
- Line splitting, word hits, captions and the beat table counted only a-z, so Bangla timing was wrong
- `clean` captions showed a hard line where the shading was pasted in
- `fetch_commons.py`: honours Retry-After, resumes where it stopped, falls back to the original file, saves licences as it goes
