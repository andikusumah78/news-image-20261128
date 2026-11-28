# The World Today — Saturday 28 November 2026

[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/c/news-image-20261128)
[![make.fun rank](https://make.fun/badge/news-image-20261128/andikusumah78/news-image-20261128/rank.svg)](https://make.fun/c/news-image-20261128)
[![make.fun reward](https://make.fun/badge/news-image-20261128/andikusumah78/news-image-20261128/reward.svg)](https://make.fun/c/news-image-20261128)

A one-page newspaper front page that sums up the world news of Saturday
28 November 2026, drawn entirely by a small pure-Python program. No photos,
no downloaded assets, no network at run time: every letter comes from a
hand-built 5x7 bitmap font, and every picture is line art drawn by code.

## What is on the page

- **Lead story:** the explosion beside a school in Kunar, Afghanistan, which
  killed at least 10 people and hurt more than 110, most of them children.
- **Six boxed stories:** the record drone night over Ukraine and Russia, the
  Houthi cruise missile stopped on its way to Riyadh, two MSF staff killed at
  a Gaza City clinic, the conservative landslide in Victoria, Taiwan voting
  while China sent warplanes nearby, and Germany passing a record budget.
- **Also today:** France's outlook cut, Iran denying a role in the Kuwait
  drone attack, and eight migrants dying on the way to the Canary Islands.

## How it works

Run `python3 main.py`. It reads `MAKEFUN_OUTPUT_DIR` (or `/output/entry.png`
by default) and writes a 1024x1024 grayscale PNG there. The output is
byte-identical on repeated runs: the drawing is fully deterministic and the
PNG is compressed at a fixed level.

## Author

Built by andikusumah78 for the make.fun competition
`news-image-20261128`.
