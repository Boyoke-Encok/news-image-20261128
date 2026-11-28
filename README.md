[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Boyoke-Encok/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Boyoke-Encok/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

# The World in One Day — Saturday, 28 November 2026

A newspaper-style poster that sums up Saturday 28 November 2026 in a
single image: six stories from six places, each with a small pictogram,
a headline, a one-line summary and its source. Built for the make.fun
bounty [Sum up 28 November's world news in one image](https://make.fun/bounty/news-image-20261128)
($100 shared by the top 50 entries; entries close 30 November 2026).

## The six stories

| # | Place | Story | Source |
|---|-------|-------|--------|
| 1 | Afghanistan | School blast kills 7 in Kunar — a mining-explosives depot beside a school in Asadabad blows up; 99 hurt | Reuters, 28 Nov |
| 2 | Taiwan | Taiwan votes as China sends jets — local polls and a nuclear vote; 33 warplanes, 8 ships near the island | Reuters, 28 Nov |
| 3 | Gaza | Israeli strike kills two MSF staff — two aid workers killed outside a Gaza City clinic | Guardian, MSF, 28 Nov |
| 4 | Australia | Victoria ends 12 years of Labor rule — Liberals win a landslide; Jess Wilson to be premier | AP, 28 Nov |
| 5 | Kenya | Cult leader guilty of 123 deaths — Paul Mackenzie; the Shakahola fast-to-death cult | AP, 28 Nov |
| 6 | Sport | All Blacks beat England 26-8 — New Zealand take third place at Twickenham | Reuters, 28 Nov |

## How the image is made

`news-image-20261128-draw.py` draws the poster from scratch with the
Python standard library only — no Pillow, no numpy, no network. It
carries its own 5x7 bitmap font, six hand-drawn pictograms (blast,
ballot box, red cross, parliament, scales of justice, rugby ball) and
its own PNG encoder (zlib + struct), and writes a deterministic
1024x1024 `entry.png`. `main.ts` (Node 22, stdlib only) validates that
file against the gate limits and copies it to the output directory.

## Run it

```sh
python3 news-image-20261128-draw.py        # regenerates entry.png
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

Running the generator twice produces byte-identical PNGs; running
`main.ts` twice copies the same bytes both times.

## License

MIT — see [LICENSE](LICENSE).
