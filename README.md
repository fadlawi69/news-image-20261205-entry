# news-image-20261205-entry

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/fadlawi69/news-image-20261205-entry/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/fadlawi69/news-image-20261205-entry/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

"THE WORLD IN ONE PICTURE" — Friday 5 December 2026's world news summed up in a single 1024x1024 image: a thumbnail-first editorial front page (giant date masthead, one dominant drawn globe, headline-only story cards — no body text, so the page reads at ~300px), drawn programmatically (generate.py via main.ts), with every story date-verified against at least two outlets. The render is byte-identical on every run.

> **FILL STATUS — EARLY EDITION, 3 OF 13 SLOTS.** At 05:30 UTC on 5 December only three stories had passed the strict house verification rule (first published on/after 2026-12-05T00:00:00Z, dual-source verified; see `SOURCES.md`). The image honestly shows those three — a US F-16 down near the Strait of Hormuz leads, with Trump at the Reagan Forum and Chip Kelly's return to Oregon as cards — and labels itself an early edition ("3 VERIFIED STORIES · 2 REGIONS COVERED · EARLY EDITION · 05:30 UTC"). Ten slots (C3–C6, B1–B6) are unfilled. **Do not submit this commit as a final entry until a later fill adds verified 5 December stories** — the competition closes 7 December 07:00 WIB, and the data model in `main.ts` is ready for them. No 4 December story has been relabelled to fill the gap.

# News Image — 5 December 2026

Entry for make.fun competition **news-image-20261205** ("Sum up 5 December's world news in one image", $100 over 50 places, free entry).

The entry is a thumbnail-first editorial front page — **"THE WORLD IN ONE PICTURE"** — summing up the world news of **Friday 5 December 2026** in a single 1024×1024 PNG. The date is the giant masthead (96pt); the lead story gets a 58pt headline beside one dominant drawn globe; story cards carry headlines only (27pt, no body text — body text dissolves at 300px); a navy DATE CHECK chip and a UTC footer strip ("UTC 00 · 06 · 12 · 18 · 24 — THE DAY MOVES WEST") frame the page. The generator measures every text block before drawing it, so overflow and collision defects cannot slip through.

**On the page**

- **Lead** — US F-16 down near the Strait of Hormuz; pilot rescued by a drone boat, 58pt. Pentagon treats it as a likely Iranian missile shootdown; Trump says the pilot is in "great shape"; cause unconfirmed.
- **Card C1** — Trump teases a Waltz shakeup at the Reagan National Defense Forum (United States · Politics).
- **Card C2** — Chip Kelly returns to Oregon as offensive coordinator (United States · Sport).
- **Chips** — 3 verified stories, 2 regions covered, early edition through 05:30 UTC.

**Verification rule** — a story counts only if first published on/after 2026-12-05T00:00:00Z, verified against at least two independent outlets (or one wire + a named primary source). Aggregator "5 Dec" listings were checked against each story's own first-publication timestamp; dozens of 4 December stories were dropped (full list in `SOURCES.md`).

## Run it

```sh
node main.ts            # writes stories.json, renders entry.png, copies to out/entry.png and /output/entry.png
python3 generate.py     # redraw entry.png from stories.json alone
```

`node main.ts` requires Node 22+ (erasable TypeScript only) and `python3` with Pillow. The render is deterministic — repeated runs produce byte-identical PNG output (sha256 recorded in the jury note).

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>
