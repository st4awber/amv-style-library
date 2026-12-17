# AMV Style Library

[简体中文](README.md) · [Style notes](references/styles.md) · [Sway camera guide](references/sway-v8.md) · [Silent video](references/sway-v8.mp4)

A Codex skill for editing AMVs and motion manga. Choose from 22 visual references, combine specific techniques, or export camera and lyric curves for your own renderer. The detailed style cards and skill instructions are in Simplified Chinese.

![Sway contact sheet showing eye-match cuts, perspective lyrics and a guitar reprise](references/frames/11.jpg)

## Install

Clone into your personal Codex skills directory. Back up any local edits before replacing an existing installation.

```sh
git clone https://github.com/st4awber/amv-style-library.git "$HOME/.codex/skills/amv-style-library"
```

Restart Codex and open a project containing your footage. To update a Git installation, run `git pull --ff-only` inside the repository.

> Use $amv-style-library to find three eye-match cuts in my footage. Use the slow continuous sway from Yui v8 and the lyric depth from I love you so. Keep the original soundtrack and skip transition sound effects.

The [style index](README.md#选风格) includes 11 contact sheets and [11 kinetic typography studies](references/typography.md) with timecodes and production notes. Run `python scripts/type_motion.py --style 20 --count 3 --beat 0.441 --fps 60` to export per-glyph motion as CSV. Reference clips 12–22 are not distributed. The skill provides editing guidance and numerical controls. Rendering a finished video requires your own footage and a compatible editing pipeline.

## Sample the Sway v8 curves

Run from the repository root with Python 3. The curve exporter uses only the standard library.

```sh
python scripts/sway_v8.py --fps 60 --csv camera.csv
python scripts/sway_v8.py --lyrics --fps 60 --csv lyrics.csv
```

The [26-second plan](references/sway-v8.json) covers 21 shots and four lyric groups. It pairs a continuous 0.52 Hz sway with smooth zoom transitions, up to 64 motion blur samples and a lateral lyric exit. Both axes use frame width as the unit, measured from the frame centre. Use a new CSV filename for each export. Pass `--plan path/to/plan.json` to sample a custom timeline.

## Inspect a local reference clip

```sh
python -m pip install -r requirements.txt
python scripts/sample.py references/sway-v8.mp4 --start 2 --seconds 4 --out samples/demo
```

Open `samples/demo/sway-v8.jpg`. Image timestamps are absolute. Console peaks are offsets from the window start. The bundled clip has no audio. Choose a fresh output folder to avoid overwriting a previous contact sheet.

[Report an issue](https://github.com/st4awber/amv-style-library/issues/new) with the relevant style, timestamp and expected result. See [credits and usage notes](CREDITS.md) for media provenance. No open-source license has been selected.
