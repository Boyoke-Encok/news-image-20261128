# news-image-20261128

[![news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/c/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Boyoke-Encok/news-image-20261128/rank.svg)](https://make.fun/c/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Boyoke-Encok/news-image-20261128/reward.svg)](https://make.fun/c/news-image-20261128)

A newspaper front page that sums up the world news of
**Saturday 28 November 2026** in one image.

## What the picture shows

- **Afghanistan** — an explosives depot blast beside a school in Kunar
  kills 7 students and hurts nearly 100.
- **Ukraine war** — a record drone night: Moscow says 1,246 Ukrainian
  drones were downed; Kyiv offers a Black Sea ceasefire.
- **Taiwan** — voters go to local polls (and a nuclear-power vote) as
  33 Chinese warplanes circle the island.
- **Australia** — Victoria changes hands after 12 years of Labor; the
  Liberals win a landslide and Jess Wilson is set to lead.
- **Also today** — Germany passes a record 556 billion euro budget;
  Kenya's doomsday-cult leader is found guilty of 123 deaths; Uganda
  begins Africa's first mRNA Ebola vaccine trial.

## How it is built

`draw.py` (Python 3, standard library only) draws the page with a
hand-made 5x7 bitmap font and code-drawn pictograms, and writes
`entry.png` (1024x1024). `main.ts` (Node 22, standard library only)
copies `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output`).

Rebuild the image with:

```sh
python3 draw.py
```

Run the entry with:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```
