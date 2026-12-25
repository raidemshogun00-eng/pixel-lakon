# Pixel Lakon

![Status: in development](https://img.shields.io/badge/status-in%20development-orange)
![Version](https://img.shields.io/badge/version-V4-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)
![Godot](https://img.shields.io/badge/engine-Godot%204-478cbf)
![Unity](https://img.shields.io/badge/engine-Unity-black)

**An AI-agent skill for producing original 2D pixel-art game characters with natural, anatomically-planned animation — hand-placed pixels, measured motion QA, and engine-ready sprite atlases for Godot and Unity.**

![Sekar — full-body animation and a close-up of the same frames](preview/sekar-acting.gif)

**New: [Sekar](#character-study-sekar-a-flower-courier)** · 144 poses · 6 animations · 2 directions

[Download the interactive viewer](https://github.com/raidemshogun00-eng/pixel-lakon/raw/refs/heads/main/preview/sekar.html) and open the HTML file offline to inspect the face and body together.

> 🚧 **In development.** The Sekar preview builds on V4's Raras and Warung Melati showcase. APIs, folder layout, and asset contracts may still change.

## Why Pixel Lakon?

AI image generation is fast at single pictures and bad at animation sets: faces drift, outfits change, feet slide, and left/right views collapse into cheap mirrors. Pixel Lakon takes the opposite route. Every production pixel is placed deliberately — clusters, coordinates, per-material color maps, and per-pose joint tables in Python — so a character stays the same character in every frame, and motion quality is **measured**, not eyeballed.

| | Typical AI sprite output | Pixel Lakon |
|---|---|---|
| Character identity | Drifts between frames | Locked model contract, audited landmarks |
| Left view | Mirrored right view | Redrawn: hair, strap, bag side rebuilt |
| Foot contact | Sliding, floating | Contact-checked, 0 px drift on planted spans |
| Transitions | Sudden pops | Retake poses, peak ankle jump cut 7 px → 2 px |
| Output | Loose images | PNG poses, sheet, GIF, atlas JSON, palette, engine readers |
| Reproducibility | Prompt-dependent | Rebuild verified file-for-file without reference images |

## Character study: Sekar, a flower courier

![Sekar: idle, conversation, surprise, walk, run and jump](preview/sekar-poses.png)

Sekar has 72 cels per side on a 160 × 160 grid. Hand gestures, sleeve folds,
the ponytail, hip pouch and shoe angles follow the body keys. The talking and
surprised poses use a three-quarter face; walk and run use a profile. The two
atlases preserve the side of the flower and pouch. [Watch the acting study](preview/sekar-acting.gif).

```sh
python pixel-lakon/scripts/sekar_study.py dist/Sekar
python -m unittest discover -s tests -v
```

Open `dist/Sekar/index.html` offline to step through poses, inspect the face
at the same instant, switch sides and overlay joints. See the [acting guide](pixel-lakon/references/ekspresi.md)
for timing, limitations and editable sources. The separate Nano Banana 3
concept sheet is a visual reference only. No concept pixels enter the build.
The QA checks measure painted facial states, segment lengths, flight and
flat-foot contact. Editor playback and device performance remain unverified.

## Showcase: Raras at Warung Melati

![Raras at Warung Melati](preview/hero.gif)

The bundled example is an original character and scene created for this project — Raras (short bob, red jacket, teal skirt, yellow bag), Bu Sari the shopkeeper, and Warung Melati, a small Indonesian neighborhood shop shown in four moods: morning, dusk, night, and rain.

![Four moods of Warung Melati](preview/four-moods.png)

| Idle | Walk | Run | Wave |
|---|---|---|---|
| ![Idle](preview/raras-idle.gif) | ![Walk](preview/raras-walk.gif) | ![Run](preview/raras-run.gif) | ![Wave](preview/raras-wave.gif) |

- **112 poses** — 56 per direction, 6 clips: `idle` (12), `walk` (12), `run` (12), `brake` (3), `wave` (14), `depart` (3)
- **80×80 px cells**, pivot (40, 74), 1120×480 atlas per direction, 27-color opaque palette
- **Two true directions** — the 56 left-facing poses are redrawn, not mirrored
- **Scene system** — layered background, NPC, cat, flag, weather and four lighting moods over the same sprites
- **Video preview:** [`preview/a-day-at-warung-melati.mp4`](preview/a-day-at-warung-melati.mp4) (13.4 s, morning → dusk → night → rain)

## What the skill does

1. **Character production** — lock a model contract (silhouette, proportions, palette per material, accessories, dominant hand), then build poses joint by joint: hips, shoulders, elbows, wrists, knees, heels, with hair/cloth/bag lagging behind weight shifts.
2. **Animation & transitions** — idle breathing and blinking, walk with alternating support, run with a flight phase, brake/depart weight-transfer poses, and retake poses where motion pops.
3. **World & mood** — layered backgrounds, NPCs, tiles, water, rain, and per-mood lighting that keeps the character readable in the dark.
4. **Visual QA** — landmark audits (336 checks per direction in V4), foot-contact checks, transition measurements, locked-camera before/after comparison, regression tests.
5. **Engine export** — transparent PNG per pose, spritesheet, GIF, atlas JSON, palette, plus reader code for **Godot 4** (`pixel_lakon.gd`) and **Unity** (`PixelLakonPlayer.cs`).

Image generation, if used at all, is reference-only: never traced, cropped, palette-extracted, or downscaled into production pixels. The build must work without any reference image.

## Use it with your AI agent

Pixel Lakon is an agent skill: a `SKILL.md` plus references, scripts, and example assets that an AI coding agent loads when you ask for pixel-art production.

```bash
git clone https://github.com/raidemshogun00-eng/pixel-lakon.git
# Point your agent at the skill folder, e.g. copy or symlink it into
# your agent's skills directory:
cp -r pixel-lakon/pixel-lakon ~/.claude/skills/   # example path, adjust for your agent
```

Then ask your agent for a character, an animation revision, a background, or an export — the skill routes it to the right reference (art direction, motion, transitions, world, comparison, export) and the QA scripts below.

Requirements for the bundled scripts: Python 3.10+, Pillow 9.1+, NumPy (comparison), FFmpeg with libx264 (MP4 only).

```bash
# Reproduce the showcase character (right-facing, then left-facing)
python pixel-lakon/assets/raras.py gambar
python pixel-lakon/assets/raras.py gambar_kiri --left

# Audit a character against its model contract
python pixel-lakon/scripts/audit.py gambar pixel-lakon/assets/raras.json cek_model

# Export sprites + atlas, then validate the atlas data
python pixel-lakon/scripts/export_sprites.py gambar/design.json hasil --zoom 4
python pixel-lakon/scripts/engine_check.py hasil/raras.json cek_atlas
```

## Repository layout

```
pixel-lakon/            The skill itself (this is what your agent loads)
  SKILL.md              Entry point: workflow, rules, commands
  references/           Art direction, motion, transitions, world, comparison, export
  scripts/              Audit, contact check, retake, export, engine check, showcase
  assets/               Example construction code (Raras, Warung Melati, moods),
                        model contract, Godot/Unity readers, HTML viewers
preview/                GIFs, four-moods sheet, and MP4 preview
docs/                   Design notes and QA summary (English)
```

## Quality evidence (V4)

- Transition retakes: peak vertical ankle movement during stop/start cut from **7 px to 2 px** per 80 ms; near-hand travel from **9.22 px to 3.16 px**
- **0 px** maximum ankle drift across 23 checked planted-support spans
- **336 landmark checks per direction**, no findings
- **25 regression results**; atlas crops and GIFs match source PNGs and per-pose timing
- Rebuild from the skill package alone reproduced **538 files** matching the source, including 243 game files
- Atlas data validation passes for both directions; Unity reader compiles

Honest limits: in-editor playback in Unity/Godot and on-device Android performance are **not yet verified** — that is the next milestone, together with walk↔run transitions.

## Roadmap

- [ ] Verify playback inside Godot 4 and Unity editors; check foot contact in-engine
- [ ] Walk ↔ run transitions with left and right support
- [x] Second character study with a talk cycle (Sekar)
- [ ] Sit and carry clips
- [ ] English translation of the skill references
- [ ] Example game vertical slice built with the skill (in development)

## License

Code and skill text: [MIT](LICENSE) — you may change this choice before publishing if you prefer another license.

The bundled example assets (Raras, Bu Sari, Warung Melati) are original works created for this project and are included as a showcase and reference implementation. If you reuse the character design itself in a commercial game, please credit Pixel Lakon and consider designing your own character with the skill — that is what it is for.

## Credits

Created by [raidemshogun00-eng](https://github.com/raidemshogun00-eng), developed iteratively (V1–V4) with AI assistance. Raras, Bu Sari, and Warung Melati are original designs; any resemblance to existing games is limited to general mood inspiration for Indonesian everyday-life storytelling.
