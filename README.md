# The World in One Day — Thursday 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b223-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b223-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

A one-page newspaper front page summing up world news on Thursday
26 November 2026: **39 stories** (3 heroes + 10 cards + 26 ALSO),
a 6-number strip, a UTC timeline, a dotted world map with 13 numbered
pins, a DATE CHECK box of stories deliberately left out, and a HOW SURE
legend. All text in English; every story sourced from a real outlet
(Reuters, AP, AFP, ONS, KCNA, UKMTO, Fiji MFA, NPR, FT, Al Jazeera).

## The three heroes

1. **Macy's 100th Parade Postponed by Storm** — first weather delay in
   parade history; a huge East Coast storm brings 60 mph gusts.
   Rescheduled for Saturday 28 Nov.
2. **IRGC Claims Two Tankers Hit Sea Mines** — claim unverified; a
   2M-barrel supertanker among them. Brent closed at $93.8.
3. **Markets Rebound as Tariff Salvo Looks Softer** — STOXX 600 +1.6%;
   new US tariffs will not stack on July duties. Gold falls to
   $3,572/oz, down 0.2% on Thursday.

## Files

- `gen.py` — deterministic Pillow renderer (build time only) with
  in-code asserts: story count, banned phrases, pin-on-land, pin
  spacing, label collisions, art-label integrity, final height.
- `main.py` — stdlib-only copier: copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` with mode 0644 (no tempfile, no
  os.replace, no directory chmod).
- `entry.png` — the rendered front page, 1024x1024.
- `owner.json` — account handle, user id and wallet.

## Verification

- `entry.png` sha256:
  `a7d4e026db90ba687a1ecabaef925cdecb8676305077e142de28b3ccfb59e9ec`
- Size: 205,405 bytes (< 1 MiB), 1024x1024 px.
- Deterministic render: two consecutive runs produce the same sha256.
- 39 stories (3 heroes + 10 cards + 26 ALSO); 6-number strip
  ($93.8 Brent / 87 drones downed / 103.71 dollar / 13 Bogor dead /
  $330M Schaeffler / 2M barrels); 8 UTC timestamps, all single verified
  times (06:00 Kyiv, 07:45 Bangkok, 07:50 Norse, 09:30 ONS, 13:30 NBC
  rerun, 14:00 Gukesh Game 3, 15:00 NYC wind, 16:00 Spain vote explainer
  — UTC strip asserted to end at or before x=1000).
- DATE CHECK (7): Cartagena hostages freed — 25 Nov; Australia-Solomon
  pact — 25 Nov; UK energy bills rise 26% — 25 Nov; Huawei found
  guilty — 24 Nov; Nvidia shares -3.91% — Wed close, 25 Nov; Belgium
  general strike — 23 Nov; UNRWA funding row — not 26 Nov.
- Map: 13 numbered pins, all on land, minimum pin spacing verified,
  no dot inside any label box, legend lists every pin exactly once
  (1–7 on line 1, 8–13 on line 2).
- Stdlib-venv simulation (venv without Pillow, different cwd, empty
  output dir, read-only repo copy): exit 0, sha matches, output mode
  0644, readable by another user (`runuser -u nobody -- cat` OK).

## Run

```sh
python3 gen.py        # renders entry.png (needs Pillow, build time only)
python3 main.py       # copies entry.png to $MAKEFUN_OUTPUT_DIR (stdlib only)
```

## License

MIT — see `LICENSE` (SPDX-License-Identifier: MIT).
