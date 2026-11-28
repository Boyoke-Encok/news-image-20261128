# Saturday, 28 November 2026 — The World in One Image

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Boyoke-Encok/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Boyoke-Encok/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

This is an entry for the [make.fun bounty "Sum up 28 November's world news in one image"](https://make.fun/bounty/news-image-20261128) (`news-image-20261128`, $100, top 50). The image is a newspaper-style poster drawn from scratch with a pure-Python-stdlib script (`news-image-20261128-draw.py`): it names the day — **Saturday, 28 November 2026** — and sums up the day's six most consequential stories across regions and fields, each with its own pictogram, headline and one-line detail. `main.ts` (Node 22, standard library only) copies `entry.png` to the output directory, validating that it is a whole PNG of at most 1024×1024 pixels and 1 MiB.

## The six stories

1. **School blast kills 7 in Kunar, Afghanistan** — An explosion at a depot storing mining explosives beside a middle school in Asadabad, Kunar province, killed seven students and injured up to 99 people on Saturday morning. *Source: Reuters, 28 Nov 2026 ("Afghanistan school blast kills 7 students, injures up to 99").*
2. **Taiwan votes as China sends jets** — Taiwan held local elections in 22 cities and counties, with a referendum on reversing the nuclear-free energy policy, as China sent 33 warplanes and eight warships around the island. *Source: Reuters / One Turn world news roundup, 28 Nov 2026.*
3. **Israeli strike kills two MSF staff in Gaza** — Two Médecins Sans Frontières staff were killed by an Israeli strike outside a clinic in Gaza City late on Friday, the charity said. *Source: The Guardian, 28 Nov 2026 ("Two Médecins Sans Frontières staff killed by Israeli strike in Gaza, charity says"); MSF, 28 Nov 2026.*
4. **Victoria ends 12 years of Labor rule** — Australia's conservatives won a landslide in Victoria's state election, ending 12 years of Labor government; Premier Ben Carroll conceded and Liberal leader Jess Wilson is set to become the state's first popularly elected female premier. *Source: AP / One Turn, 28 Nov 2026.*
5. **Cult leader guilty of 123 deaths in Kenya** — A court in Mombasa found doomsday cult leader Paul Mackenzie guilty of the manslaughter of 123 of his followers, who he told to fast to death in the Shakahola forest. *Source: AP, 28 Nov 2026.*
6. **All Blacks beat England 26-8** — New Zealand beat England 26-8 at Twickenham to take third place in the Nations Championship, a week after England's record win over them. *Source: Reuters, 28 Nov 2026 ("New Zealand dig deep to beat England 26-8 in third-place playoff"); Sky Sports, 28 Nov 2026.*

Nothing in the image is speculative, and nothing dates from before 13 November 2026. All six stories happened, or were first reported, on Saturday 28 November 2026.

## How to run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

This writes `out/entry.png` (1024×1024 PNG, 18,121 bytes) and logs its dimensions, size and sha256. Running it twice produces byte-identical output.

To regenerate the image from scratch:

```sh
python3 news-image-20261128-draw.py
```

The draw script uses only the Python standard library (no Pillow, no numpy): it rasterises the poster with an embedded 5×7 bitmap font and encodes the PNG by hand with `zlib`.

## License

MIT — see [LICENSE](LICENSE).
