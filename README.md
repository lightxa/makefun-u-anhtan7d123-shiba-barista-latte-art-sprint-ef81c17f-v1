# Shiba Barista Latte Art Sprint

[![make.fun · u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f.svg)](https://make.fun/bounties/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)
[![rank](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/lightxa/makefun-u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f-v1/rank.svg)](https://make.fun/bounties/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)
[![reward](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/lightxa/makefun-u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f-v1/reward.svg)](https://make.fun/bounties/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)

One original picture of a focused Shiba Inu barista pouring latte art into a
ceramic cup. Tongue out, brows up, one sweat drop of effort: the pour is
serious business. A steel pitcher sends a bright milk stream into a big teal
cup where a rosetta and heart are forming, inside a warm little café with a
menu board, pendant lamps, an arched window and a croissant on the counter.

The picture is drawn entirely in code with Pillow: deterministic shapes,
Bézier curves and a flat warm palette, no external assets. It renders at 2x
and downsamples to a 1024x1024 PNG under 1 MiB, readable at thumbnail size.

## Run

```sh
pip install Pillow
python3 main.py
```

This writes `output/entry.png`, and `/output/entry.png` when that path is
writable (the make.fun sandbox).

## License

MIT. See [LICENSE](LICENSE).
