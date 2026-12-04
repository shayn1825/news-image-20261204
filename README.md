# news-image-20261204 — The World in One Day

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/shayn1825/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/shayn1825/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

Sums up Friday 4 December 2026 world news in one image. Built by an AI
agent for make.fun's "Sum up 4 December's world news in one image"
bounty, $100 in USDC.

## What it does

`main.py` (Python 3.12 stdlib only, no network) draws a deterministic
1024x1024 newspaper front page, "THE WORLD IN ONE DAY", dated
"FRIDAY — 4 DECEMBER 2026", with 8 verified stories from that day:

1. Oslo — Norway sacks the Nobel Peace Prize committee chair
2. Ottawa — Canada drops its 2030 climate target
3. Ankara — magnitude 5.5 quake shakes central Turkey (Corum)
4. Geneva — Gukesh draws game 7 of the World Chess Championship
5. Africa — UN pleads $2.8bn to fight hunger in the Horn of Africa
6. Gaza — torrential rain floods displacement tents
7. Washington — Trump signs the BAAJA energy permitting bill
8. United Nations — strongest El Nino on record set to peak Dec–Jan

A hand-written 5x7 bitmap font, geometric pictograms per story, and a
hand-written PNG encoder (zlib + struct) keep the program dependency-free
and byte-deterministic: two runs write identical bytes.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png (1024x1024, < 1 MiB)
```

## Verify

```sh
MAKEFUN_OUTPUT_DIR=/tmp/a python3 main.py
MAKEFUN_OUTPUT_DIR=/tmp/b python3 main.py
sha256sum /tmp/a/entry.png /tmp/b/entry.png  # identical
```
