// News Image 5 Dec 2026 — entry program (Node 22, erasable TS only).
//
// Writes the verified story data to stories.json, runs the Python
// renderer (generate.py, Pillow) to draw entry.png, then copies the image
// to out/entry.png and, best effort, to /output/entry.png.
//
// Only stories verified as first published on/after 2026-12-05T00:00:00Z
// are in STORIES. The early edition shipped 3 verified stories; the
// afternoon refill (research closed ~16:20 UTC) completed all 13 slots
// (LEAD + C1-C6 + B1-B6, 5 regions), each dual-source verified per
// SOURCES.md. Unfilled slots are never invented or back-filled with
// 4 Dec stories.
//
// Run:  node main.ts        (Node >= 22.6 with type stripping, or Node 24+)

import { copyFileSync, existsSync, mkdirSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));

// ------------------------------------------------------------------ data
// 13-slot model (LEAD + C1-C6 + B1-B6), fully populated by the refill.
// The renderer asserts the counts and fails loudly on any overflow.
export const STORIES = {
  date_line: "SATURDAY",
  date: "5 DECEMBER 2026",
  date_check: "DATE CHECK \u2713 5 DEC 2026",
  dek: "Drone boat reached the ejected pilot first; Russia pounds Kyiv and a Dnipro dam.",
  lead: {
    kicker: "MIDDLE EAST \u00b7 DEFENCE \u2014 LEAD",
    headline: "F-16 DOWN NEAR HORMUZ \u2014 PILOT RESCUED",
    sources: [
      "Wall Street Journal (scoop, Shelby Holliday) — first reports ~00:07 UTC 5 Dec",
      "Washington Post — Pentagon treating as likely Iranian SAM shootdown",
      "CNN / Reuters / NY Post — updated ~02:44 UTC 5 Dec",
      "IANS — dateline Washington, Dec 5; The Aviationist — published 2026-12-05",
      "CENTCOM X post (5 Dec) — confirms the rescue near the coast of Oman; pilot in good condition",
    ],
  },
  cards: [
    {
      kicker: "UNITED STATES \u00b7 POLITICS",
      headline: "TRUMP NAMES WALTZ PRESS SECRETARY",
      sources: [
        "AP via NPR — published 2026-12-05T05:33Z; announcement late Fri 4 Dec US (Truth Social)",
        "Reuters (URL dated 2026-12-05) / CNN / WSJ — Waltz starts 1 Jan 2027; Leavitt departs",
      ],
    },
    {
      kicker: "UNITED STATES \u00b7 SPORT",
      headline: "CHIP KELLY RETURNS TO OREGON AS OC",
      sources: [
        "NBC Sports — official announcement published 2026-12-05T02:08:22Z",
        "USA TODAY / 247sports — hire official Fri evening; 3-year deal ~$2.8M/yr",
      ],
    },
    {
      kicker: "NEW ZEALAND \u00b7 POLITICS",
      headline: "RECOUNTS LEAVE NZ PARLIAMENT HUNG",
      sources: [
        "Reuters — SYDNEY, Dec 5: judicial recounts confirm Labour in Wairarapa (by 71) and Hamilton East (by 189)",
        "NZ Electoral Commission (primary) via election2027.nz — final results; National 59, Labour 56, Greens 7, NZ First 1",
      ],
    },
    {
      kicker: "UNITED STATES \u00b7 BASKETBALL",
      headline: "HAWKS STUN 76ERS TO REACH NBA CUP SEMIFINALS",
      sources: [
        "AP via theScore — Hawks 107, 76ers 98; Wiggins 18 pts, all in Q4; Atlanta's first Cup semifinal",
        "USA TODAY / Bleacher Report — same score; tip-off was 00:00 UTC 5 Dec, so recaps are necessarily 5 Dec UTC",
      ],
    },
    {
      kicker: "UKRAINE \u00b7 WAR",
      headline: "RUSSIAN MISSILES POUND KYIV AND KANIV DAM",
      sources: [
        "Reuters — KYIV, Dec 5: overnight barrage on Kyiv; Kaniv hydroelectric dam hit; first wire said 4 killed",
        "President Zelenskiy on Telegram (primary) — 25 cruise missiles all shot down, 123 drones, ballistics hit Kyiv/Kaniv",
      ],
    },
    {
      kicker: "LEBANON \u00b7 POLITICS",
      headline: "HEZBOLLAH VOWS PROTESTS ON GOVERNMENT",
      sources: [
        "Reuters — BEIRUT, Dec 5, published 2026-12-05T14:52:58Z: Qassem vows a protest campaign over government policies",
        "Named primary source: Qassem's televised speech itself (single-wire + primary-source limb of the house rule)",
      ],
    },
  ],
  briefs: [
    "NBA CUP \u2014 SPURS 129, MAVS 122",
    "DOHA \u2014 QATAR PM OPENS FORUM",
    "DOHA \u2014 MI6 CHIEF WARNS ON AI",
    "GAMBIA VOTES \u2014 BARROW EYES 3RD",
    "US \u2014 HASAN FACES FIRING SQUAD",
    "AUSTRALIA \u2014 NSW FIRE RISK HIGH",
  ],
  dots: [
    [63, -13],
    [-29, -37],
    [-56, -52],
    [85, 60],
    [24, -66],
    [46, -40],
    [53, -27],
    [-79, -1],
    [76, 66],
  ],
  chips: [
    "13 VERIFIED STORIES",
    "5 REGIONS COVERED",
    "FULL EDITION \u00b7 16:20 UTC",
  ],
  honesty:
    "FULL EDITION \u2014 ALL 13 STORIES FIRST PUBLISHED ON/AFTER 00:00 UTC 5 DEC \u00b7 DUAL-SOURCE VERIFIED",
  footer_left:
    "UTC 00 \u00b7 06 \u00b7 12 \u00b7 18 \u00b7 24 \u2014 THE DAY MOVES WEST",
  footer_right: "NEWS IMAGE \u00b7 5 DEC 2026",
};

function writeStories(): string {
  const path = join(HERE, "stories.json");
  writeFileSync(path, JSON.stringify(STORIES, null, 2) + "\n", "utf8");
  return path;
}

function runRenderer(): void {
  execFileSync("python3", [join(HERE, "generate.py")], {
    cwd: HERE,
    stdio: "inherit",
  });
}

function deliver(): void {
  const src = join(HERE, "entry.png");
  const outDir = join(HERE, "out");
  mkdirSync(outDir, { recursive: true });
  copyFileSync(src, join(outDir, "entry.png"));
  try {
    mkdirSync("/output", { recursive: true });
    copyFileSync(src, "/output/entry.png");
  } catch {
    // /output may not exist in a local run; out/entry.png is the fallback.
  }
}

function main(): void {
  const storiesPath = writeStories();
  console.log("wrote", storiesPath);
  runRenderer();
  deliver();
  console.log("done: entry.png rendered (1024x1024) -> out/entry.png");
}

main();
