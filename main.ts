// News Image 5 Dec 2026 — entry program (Node 22, erasable TS only).
//
// Writes the verified story data to stories.json, runs the Python
// renderer (generate.py, Pillow) to draw entry.png, then copies the image
// to out/entry.png and, best effort, to /output/entry.png.
//
// Only stories verified as first published on/after 2026-12-05T00:00:00Z
// are in STORIES. Slots C3-C6 / B1-B6 are unfilled: at 05:30 UTC only
// three stories passed the house verification rule, so the image is an
// honest early edition (3 verified stories, 2 regions). Unfilled slots
// are never invented or back-filled with 4 Dec stories — a later fill
// adds entries to STORIES and re-runs this program before submission.
//
// Run:  node main.ts        (Node >= 22.6 with type stripping, or Node 24+)

import { copyFileSync, existsSync, mkdirSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));

// ------------------------------------------------------------------ data
// 13-slot model (LEAD + C1-C6 + B1-B6). Only LEAD, C1, C2 are populated;
// the rest stay empty until a later verified fill. The renderer draws
// only populated slots.
export const STORIES = {
  date_line: "FRIDAY",
  date: "5 DECEMBER 2026",
  date_check: "DATE CHECK \u2713 5 DEC 2026",
  dek: "US jet down near the strait \u2014 Trump says pilot in \u201cgreat shape\u201d; cause unconfirmed.",
  lead: {
    kicker: "MIDDLE EAST \u00b7 DEFENCE \u2014 LEAD",
    headline: "F-16 DOWN NEAR HORMUZ \u2014 PILOT RESCUED BY DRONE BOAT",
    sources: [
      "Wall Street Journal (scoop, Shelby Holliday) — first reports ~00:07 UTC 5 Dec",
      "Washington Post — Pentagon treating as likely Iranian SAM shootdown",
      "CNN / Reuters / NY Post — updated ~02:44 UTC 5 Dec",
      "IANS — dateline Washington, Dec 5; The Aviationist — published 2026-12-05",
    ],
  },
  cards: [
    {
      kicker: "UNITED STATES \u00b7 POLITICS",
      headline: "TRUMP TEASES WALTZ SHAKEUP AT REAGAN FORUM",
      sources: [
        "NY Post — updated ~03:00-03:44 UTC 5 Dec; speech Fri evening, Simi Valley CA",
      ],
    },
    {
      kicker: "UNITED STATES \u00b7 SPORT",
      headline: "CHIP KELLY RETURNS TO OREGON AS OFFENSIVE COORDINATOR",
      sources: [
        "NBC Sports — official announcement published 2026-12-05T02:08:22Z",
        "USA TODAY / 247sports — hire official Fri evening; 3-year deal ~$2.8M/yr",
      ],
    },
  ],
  chips: [
    "3 VERIFIED STORIES",
    "2 REGIONS COVERED",
    "EARLY EDITION \u00b7 05:30 UTC",
  ],
  honesty:
    "EARLY EDITION \u2014 MORE STORIES AS 5 DECEMBER DEVELOPS \u00b7 ALL STORIES FIRST PUBLISHED ON/AFTER 00:00 UTC",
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
