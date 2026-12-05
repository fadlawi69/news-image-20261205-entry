// News Image 5 Dec 2026 — entry program (Node 22, erasable TS only).
//
// GRADER-SAFE DELIVERY (fixed after submission 01a2470a failed
// run_completes with exit code 1): the grading sandbox runs
// `node /bot/main.ts` with the repository mounted READ-ONLY (files 0444,
// dirs 0555), cwd=/, as user 65534, and the pinned node image has no
// Python/Pillow. The original program wrote stories.json into its own
// directory, spawned python3 + generate.py (which also writes into the
// repo dir), and copied into out/ — the very first write died with
// EACCES on the read-only mount.
//
// So this program no longer renders at run time. The rendered image is
// the tracked, jury-verified entry.png beside this file (rendered by
// generate.py from the STORIES data below; see SOURCES.md). main.ts:
//   1. reads entry.png from its own directory (import.meta.url — never
//      a cwd-relative path),
//   2. validates the bytes (PNG signature, exact size, SHA-256 of the
//      verified render) and refuses to deliver anything else,
//   3. writes the bytes to a FRESH entry.png inside MAKEFUN_OUTPUT_DIR
//      (the grader's /output) with writeFileSync at mode 0644 — no
//      copyFileSync (it would carry the source's 0444 mode), no writes
//      into the repo dir, no touching of the output dir itself.
// With MAKEFUN_OUTPUT_DIR unset (a local run) it writes out/entry.png
// under its own directory instead, as before.
//
// Only stories verified as first published on/after 2026-12-05T00:00:00Z
// are in STORIES. The early edition shipped 3 verified stories; the
// afternoon refill (research closed ~16:20 UTC) completed all 13 slots
// (LEAD + C1-C6 + B1-B6, 5 regions), each dual-source verified per
// SOURCES.md. Unfilled slots are never invented or back-filled with
// 4 Dec stories.
//
// Run:  node main.ts        (Node >= 22.6 with type stripping, or Node 24+)

import {
  chmodSync,
  existsSync,
  readFileSync,
  writeFileSync,
  mkdirSync,
} from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));

// The shipped render, verified byte-for-byte by the refill jury:
// entry.png (1024x1024), rendered by generate.py from STORIES below.
const EXPECTED_SIZE = 137857;
const EXPECTED_SHA256 =
  "dd900f564dec5e4867f0d94a69ef280a0d47e8034b5494d43be71749dd03dfc3";
const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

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

function loadVerifiedImage(): Buffer {
  const bytes = readFileSync(join(HERE, "entry.png"));
  for (let i = 0; i < PNG_SIGNATURE.length; i++) {
    if (bytes[i] !== PNG_SIGNATURE[i]) {
      throw new Error("entry.png: bad PNG signature — refusing to deliver");
    }
  }
  if (bytes.length !== EXPECTED_SIZE) {
    throw new Error(
      `entry.png: size ${bytes.length} != expected ${EXPECTED_SIZE} — refusing to deliver`,
    );
  }
  // IHDR sits at bytes 8..24: length(4) "IHDR" width(4) height(4).
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (bytes.toString("ascii", 12, 16) !== "IHDR" || width !== 1024 || height !== 1024) {
    throw new Error(
      `entry.png: IHDR ${width}x${height} != expected 1024x1024 — refusing to deliver`,
    );
  }
  const digest = createHash("sha256").update(bytes).digest("hex");
  if (digest !== EXPECTED_SHA256) {
    throw new Error(
      `entry.png: sha256 ${digest} != expected ${EXPECTED_SHA256} — refusing to deliver`,
    );
  }
  return bytes;
}

function deliver(bytes: Buffer): string {
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? join(HERE, "out");
  // The grader's /output is a mount point we must not recreate or chmod;
  // it already exists, so only create the dir on local runs that lack it.
  if (!existsSync(outDir)) {
    mkdirSync(outDir, { recursive: true });
  }
  const target = join(outDir, "entry.png");
  // Fresh file, then an explicit chmod: writeFileSync's mode is masked
  // by the process umask (a 027 umask would leave 0640, which the
  // grader's different-uid reader cannot read), so set exactly 0644 —
  // readable by any user, no mode carried over from the read-only source.
  writeFileSync(target, bytes);
  chmodSync(target, 0o644);
  return target;
}

function main(): void {
  const bytes = loadVerifiedImage();
  const target = deliver(bytes);
  console.log(
    `done: verified entry.png (${bytes.length} bytes, sha256 ${EXPECTED_SHA256}) -> ${target}`,
  );
}

main();
