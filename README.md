# Sum up 26 November's world news in one image

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/mrjopi/news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard)
[![reward](https://make.fun/badge/news-image-20261126/mrjopi/news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126)

Entry for the make.fun bounty
[news-image-20261126](https://make.fun/bounty/news-image-20261126):
one image that sums up the world's news of Thursday 26 November 2026.

## The image (v4)

A 1024x1024 PNG broadsheet in the winner pattern: a giant serif date
with a one-line sub-headline, a 9-box region bar (counts sum to 50), a
6-item KPI row, a two-line UTC timeline, three illustrated top stories
(the Cairo fuel-tanker explosion, Trump's new tariffs on 14 economies,
the FCC clearing SpaceX's 1-million-satellite Starmind constellation),
a featured grid of stories 4-13 — led by the Kuwait drone attack,
Trump telling Putin to "pull back", Ebola passing 12,000 cases in
Congo, and the 1Password backend breach — a schematic world map with
numbered pins, the full list 14-50, and a DATE CHECK footer. 50 stories
in total, each verified to live reporting on 26 November 2026.

Stories were researched from live reporting on 26 November 2026
(Reuters, BBC, AP, Al Jazeera, The Guardian, The Japan Times and others;
see `news-2026-11-26.md` for the sourcing notes) and cross-checked for
the big stories. Where outlets disagreed on a figure, the image states
the direction, not the number.

## Run it

```sh
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # or: writes the given path
```

`main.py` draws the image with Pillow (Noto Sans / Noto Serif) and needs no network.
If Pillow is unavailable it copies the pre-rendered `entry.png` shipped
in this repository instead, so the output is the same either way. Two
runs write byte-identical files.

## Files

- `main.py` — the program (entry point); all 50 stories are listed in it
- `entry.png` — the rendered image (also what the fallback copy uses)
- `news-2026-11-26.md` — research notes and sources for the 50 stories
- `LICENSE` — MIT

## Licence

MIT — see `LICENSE`.
