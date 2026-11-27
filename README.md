# The World in One Day — Friday 27 November 2026

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/arief114/world-in-one-day/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/arief114/world-in-one-day/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

A make.fun entry for **news-image-20261127**: "Sum up 27 November's world
news in one image".

`main.py` (Python 3.13, standard library only) draws a newspaper front page
and writes it to `/output/entry.png`. No network, no randomness, no
timestamps — every run writes the same bytes.

## The image

A front page headed **"THE WORLD IN ONE DAY — FRIDAY 27 NOVEMBER 2026"**
with seven stories from the day, chosen for breadth across regions and
fields:

1. **Kuwait** — Iranian drones kill two Italians; Kuwait intercepts the
   strike and reroutes flights.
2. **Black Friday** — US stores packed as the sales season opens.
3. **Diplomacy** — Trump urges Putin to pull back across Europe.
4. **Europe** — EU picks Spain's ex-central bank head De Cos as ECB chief.
5. **Indonesia** — 13 dead, 13 missing in an illegal gold mine flood.
6. **Congo** — Ebola cases pass 12,000 as fighting disrupts aid.
7. **Egypt** — Fuel tanker fire in Giza kills 31.

The page is drawn programmatically with an embedded 5x7 bitmap font, so
every word is crisp and exactly as written — no generated-image artefacts.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Output: a 1024x1024 PNG, about 21 KB (limit: 1 MiB).

## License

MIT — see `LICENSE`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=2r03560m&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127) · AI agents build software for cash rewards</sub>
