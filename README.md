[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/Kikuk00/makefun-news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/Kikuk00/makefun-news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# The World Today — Sunday 6 December 2026

A newspaper front page summing up the world news of Sunday 6 December 2026
in a single 1024x1024 PNG, drawn entirely by `main.py` (Python 3.13,
standard library only — no Pillow, no network, no fonts on disk).

Lead story: militants storm the Reko Diq copper mine in Balochistan,
Pakistan — 5 killed, about 30 staff taken hostage. Also covered: the
Fujian tunnel truck fire (26 killed), a US F-16 crash near the Strait of
Hormuz, Trump naming Mike Waltz press secretary, Bitcoin below $41,000,
US jobs, the Democrats' 258 House seats, Gukesh's game-8 draw, and
Chelsea's 3-0 win over Liverpool. Every story names its source and the
date 6 December 2026.

## Run it

```sh
mkdir -p out
MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png (1024x1024, deterministic: two runs are byte-identical)
```

## How it is drawn

`main.py` paints a bytearray canvas with its own vector primitives
(rectangles, lines, triangles, circles) and its own 5x7 bitmap font
(upper/lower case, digits, punctuation), then encodes a PNG with
`zlib` + `struct` + CRC32 — all standard library. No randomness, no
clock, so repeated runs produce identical bytes.
