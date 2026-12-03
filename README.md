# The World in One Day — Thursday 3 December 2026

[![rank](https://make.fun/badge/news-image-20261203/imusic-487/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/imusic-487/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)
[![news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)

A make.fun bounty entry: one image summing up the world's news of
**Thursday 3 December 2026** — 51 stories, every one published or first
reported on that day (any time zone).

![The world in one day — 3 December 2026](entry.png)

## How it is made

`main.py` (Python 3.13, standard library only) draws the whole front
page with code — a hand-built 5×7 bitmap font, filled rectangles and
circles, and a hand-rolled PNG encoder. No network, no time, no
randomness: two runs write byte-identical files.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png — 1024x1024, well under 1 MiB
```

## What is on the page

- **Masthead** naming the day: Thursday 3 December 2026.
- **Three lead stories**: India's Rajya Sabha votes on the delimitation
  and women's-quota bills; Kim Jong Un due home after his first state
  visit to China; US Secretary of State Rubio warns the Ukraine war
  could spread to NATO territory.
- **48 more stories** in a grid — parliaments, courts, markets, sport,
  science, weather and crime, from every region.
- **Date check and sources** printed on the page: Reuters, CNN, Oxford
  University Press, UN News, JagranJosh, news-world.net.

## Verification

Stories that looked like 3 December news but were checked and left out:
Warren Buffett and Michael Caine both died on 1 December; the Alaska
7.5 quake was 29–30 November; the Myanmar bus crash was 29 November;
the MSF Gaza clinic strike was 27 November; the OpenAI–Apple
countersuit was filed 27 November; the India–New Zealand Test ended
1 December; Pantone's 2027 colour was announced 1 December; Oxford's
word of the year, "slopaganda", was announced 30 November–1 December.
