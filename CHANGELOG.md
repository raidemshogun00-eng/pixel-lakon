# Changelog

## Unreleased — Sekar

- Second character with two views, 144 cels, six clips and a joint overlay.
- Added a full-body and facial acting guide, offline viewer, motion contract,
  regeneration tests and a test for broken limbs, sliding and lost blinks.
- The original Raras artwork and atlas format are unchanged.

## V4 — Warung Melati (current, in development)

- Two true directions: 56 left-facing poses redrawn instead of mirrored
  (112 poses total, 6 clips per direction).
- Transition retakes for stop/start: peak ankle jump 7 px -> 2 px,
  near-hand travel 9.22 px -> 3.16 px per 80 ms.
- NPC Bu Sari, cat, flag, layered scene, and four lighting moods
  (morning, dusk, night, rain) over the same sprites.
- QA suite: landmark audit (336 checks/direction), foot-contact check,
  transition measurement, locked-camera comparison, 25 regression results.
- Export: transparent PNG poses, spritesheet, GIF, atlas JSON, palette,
  Godot 4 and Unity readers; atlas data validation for both directions.
- Rebuild from the skill package alone verified file-for-file (538 files).

Known limits: in-editor playback and Android performance not yet verified.

## V1–V3

- V1: original character skill, Raras as the test character, no thick outlines.
- V2: compared manual, imagegen-assisted, and mixed pipelines; chose
  imagegen as reference only, production pixels fully hand-placed.
- V3: locked-camera visual comparison workflow; found abrupt motion at
  stop/start transitions despite passing foot-contact tests.
