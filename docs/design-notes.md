# Pixel Lakon — design notes (summary)

English summary of the V4 production document. The skill references in
`pixel-lakon/references/` are the authoritative, detailed guides.

## Principles

- All production pixels are hand-placed: clusters, coordinates, per-material
  color maps, and per-pose joint tables in Python. Code positions pixels,
  builds geometry from coordinates, applies palettes, times motion, and
  exports. This is AI-assisted manual pixel art, not a claim of unaided
  human illustration.
- Image generation is optional reference only. Never trace, crop,
  palette-extract, downscale, filter, or inpaint generated images into
  production pixels. The build must work without any reference image.
- Original designs only: face, outfit, buildings, and ornaments are created
  for the project.

## Character contract (showcase)

- Raras: 80x80 px cells, pivot (40, 74), ~65 px tall, 1120x480 atlas per
  direction, 27 opaque colors.
- Identity locks: short bob, hair clip on the correct side, red jacket,
  teal skirt, yellow bag. Left-facing poses redraw hair back, strap, and
  occluded bag placement.
- Clips per direction: idle 12 poses / 2880 ms, walk 12 / 960 ms
  (37.5 px/s), run 12 / 720 ms (100 px/s), brake 3 / 240 ms,
  wave 14 / 2560 ms, depart 3 / 240 ms.
- Body motion is computed separately from world translation. Hips,
  shoulders, elbows, wrists, knees, and heels follow gait phase; arms swing
  opposite the legs; hair, cloth, and bag lag behind weight changes.

## Scene

- Stage 336x224, 168 time steps of 80 ms, floor at y=191.
- Layered background, NPC Bu Sari (10 poses), cat (9), flag (8), air and
  weather; four lighting moods share the same sprite geometry.
- Integer zoom only, no smoothing; check silhouette and contrast on light
  and dark backgrounds at 1x.

## QA evidence

- Stop/start transition peaks: ankle 7 px -> 2 px, near-hand travel
  9.22 px -> 3.16 px per 80 ms.
- 0 px maximum ankle drift over 23 planted-support spans; lowest opaque
  row at y=73 in-cell.
- 336 landmark checks per direction, no findings; deliberate corruption
  tests (stray pixel, off-by-one color, thick black outline, broken
  transition candidate) are detected or rejected.
- 25 regression results; rebuild from the skill package reproduced 538
  files including 243 game files.
- Atlas data validation passes both directions; Unity reader compiles.

Not yet verified: in-editor playback (Unity license check stopped the
editor; Godot binary unavailable), Android performance.

## Next

Walk <-> run transitions with left and right support, kept as a separate
development step after V4. The current brake/depart clips are tuned for
the Warung Melati scene phases.
