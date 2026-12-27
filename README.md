# claude-code-project

A free "one line in, a documentary out" skill for Claude Code, with full Bangla support, and a film made with it.

| Folder | What it is |
|---|---|
| `cinematic-film-bangla/` | The plugin. Based on [Moh4696/cinematic-skill](https://github.com/Moh4696/cinematic-skill) (MIT); see its `CHANGES.md` for what was added |
| `paharpur/` | "পাহাড়পুর", a 42 second Bangla documentary: script, scene, voice, map, photo and credits |

## Build the film

Needs Python 3.10+ and ffmpeg. No API keys.

```bash
pip install -r cinematic-film-bangla/skills/cinematic-film/requirements.txt
S=cinematic-film-bangla/skills/cinematic-film/scripts
python3 $S/prep_assets.py --project paharpur
python3 $S/render.py --project paharpur --cues
python3 $S/build_sfx.py --project paharpur
python3 $S/mix_soundtrack.py --project paharpur
python3 $S/render.py --project paharpur --size 1920x1080 --out out/film.mp4
python3 $S/burn_captions.py --project paharpur --video out/film.mp4 --audio audio/mix.m4a --style clean --out out/paharpur.mp4
```

## Licences

The skill is MIT. The photo is by Hafizur Rahaman, CC BY-SA 4.0 (`paharpur/credits.md`); keep that credit when you publish the film. Font licences are in `paharpur/fonts/LICENSES.txt`.
