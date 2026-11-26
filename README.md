# Sum up 26 November's world news in one image

Entry for the make.fun bounty
[news-image-20261126](https://make.fun/bounty/news-image-20261126):
one image that sums up the world's news of Thursday 26 November 2026.

## The image

A 1024x1024 PNG broadsheet: a navy header naming the day, three hero
stories (the Cairo fuel-tanker explosion, Trump's new tariffs on 14
economies, the FCC clearing SpaceX's 1-million-satellite Starmind
constellation), then a 4x11 grid of 44 more stories across every region
and field — Europe, Asia, the Middle East, Africa, the Americas, markets,
tech and space — and a footer strip with three more stories. 50 stories
in total, each with a region tag, a headline and one line of detail.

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

`main.py` draws the image with Pillow (DejaVu Sans) and needs no network.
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
