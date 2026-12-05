[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/1416953090-rgb/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/1416953090-rgb/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

# The World in One Day — 5 December 2026

Entry for the make.fun bounty **"Sum up 5 December's world news in one image"**
(`news-image-20261205`). Prize pool $100, shared by the top 50 entries;
deadline 7 December 2026, 00:00 UTC.

## What it is

An illustrated broadsheet front page in one 1024×1024 image: 17 drawn
stories and 13 briefs from Saturday 5 December 2026, a "Saturday in
numbers" stat strip, a dotted world map with numbered pins, a UTC
timeline of the day, and a date-check strip separating what happened on
5 December from developments of earlier events (the F-16 that fell on
4 December, Sydney's Friday heat peak, Friday's Nvidia filing) and
listing what was deliberately left out as not 5 December news (the Sarov
blast of 3 December, the Mauritania boat sinking of 1 December, the UN
Horn of Africa appeal of 2 December, Gaza's 2 December storm peak).
Every story names its sources and carries a verification badge
(OFFICIAL = agency data, CONFIRMED = two or more outlets, CLAIM = one
side's unverified claim).

Lead stories:

1. **Gambians vote as Barrow seeks a third term** — 1.1 million voters,
   seven candidates, marble ballots; results expected Sunday night
   (Al Jazeera, AFP, Reuters).
2. **Ukraine enforces all-day power cuts after grid strikes** —
   round-the-clock hourly outages; Zaporizhzhia NPP on emergency diesels
   after its 28th blackout (Ukrenergo, IAEA, Reuters).
3. **Fort Hood set for first military execution since 1961** — Nidal
   Hasan faces a firing squad at 1 p.m. CST after the Supreme Court
   denied a final stay (Reuters, AP).

The fourteen smaller cards cover Iran's F-16 claims over the Strait of
Hormuz, Saudi Arabia's third straight night of missile interceptions,
SpiceJet's six-day suspension, the 24th Doha Forum, Bitcoin's slide
under $44,000, Nvidia's admitted control failures, Bolivia's day-six
transport strike, Venezuela's Coromoto pilgrimage, Meloni's Atreju
rally in Rome, seven Women's World Cup places decided tonight, the AI
godfather's call to halt training as King Charles's code lands,
Beirut's fifth day of unrest, Sydney's cool change after 40°C, and
gale warnings over KwaZulu-Natal. Briefs add SpaceX's NROL-132 launch,
India's police chiefs' summit, Abu Dhabi F1 qualifying, Chelsea–
Liverpool, the chess championship rest day, North Korea's nuclear
submarine, the EU's €1.8bn Ukraine air-defence disbursement, US
payrolls, Kuno's cheetah cubs, the WMO's record El Niño, Nepal's flood
toll, US college finals and the NBA Cup, and the day's observances.

All scenes are drawn with plain shapes in code — no photographs, no
external assets — and the render is deterministic.

## How it works

`render.py` renders `entry.png` from the stories embedded in the script,
using only the Python standard library and Pillow, with system fonts. No
network, no clock, no randomness — running it twice writes identical bytes.
The entrypoint `main.py` (standard library only) copies that finished image
to the output folder.

```sh
python3 render.py   # redraw entry.png
python3 main.py     # deliver entry.png to /output
```

Output: 1024×1024 PNG, about 207 KiB (limit: 1 MiB).

## License

MIT. See `LICENSE`.
