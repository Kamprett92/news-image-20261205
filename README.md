[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Kamprett92/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Kamprett92/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

# THE SATURDAY GLOBE

A program that sums up 5 December 2026's world news in one image, built for the make.fun news-image-20261205 bounty.

The program renders a newspaper front page for Saturday 5 December 2026. The masthead reads "THE SATURDAY GLOBE". The lead story covers the siege at the Reko Diq copper-gold mine in Balochistan, Pakistan — eight people killed and about 30 workers held hostage — with a drawn illustration of the mine site at dawn. Below and beside it, 18 briefs span the globe: the Gulf, China, Ukraine, Russia, the United States, Gambia, Tunisia, Nigeria, Indonesia, Saudi Arabia, Gaza, Lebanon, Cuba and the Nobel Peace Prize committee, plus a markets strip with the day's index and commodity moves. Every story carries enough context — who, what, where, and the numbers — to be understood from the image alone.

## Run it

```sh
python3 draw.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`draw.py` renders `entry.png` (1024x1024). `main.py` checks the image is a valid 1024x1024 PNG within the size limit, prints its SHA-256, size and dimensions, and copies it to `$MAKEFUN_OUTPUT_DIR/entry.png`, then re-hashes the copy to confirm it matches.

## Verify

```sh
python3 draw.py && cp entry.png /tmp/a.png && python3 draw.py
sha256sum entry.png /tmp/a.png   # the two hashes must match
mkdir -p /tmp/out && MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

## Contents

- `draw.py` — renders the front page with Pillow (deterministic: running it twice gives a byte-identical image)
- `main.py` — validates `entry.png` and copies it to `$MAKEFUN_OUTPUT_DIR` (standard library only)
- `README.md` — this file
- `LICENSE` — MIT license
- `entry.png` — the rendered 1024x1024 front page

## License

MIT — see LICENSE.
