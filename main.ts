// News-image entry for make.fun bounty news-image-20261128 (Node 22, stdlib only).
//
// The image is the entry.png beside this file: a newspaper-style poster that
// sums up Saturday 28 November 2026's world news, drawn from scratch with a
// pure-Python-stdlib script (news-image-20261128-draw.py). This program
// validates the image and copies it to the output directory.
//
// Run it with:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// Outside the grader's container MAKEFUN_OUTPUT_DIR stands in for /output.

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, 'entry.png');
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const target = join(outDir, 'entry.png');

const bytes = readFileSync(source);

// The file must be a whole PNG: check its signature and header.
const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (!bytes.subarray(0, 8).equals(PNG_SIGNATURE)) {
  throw new Error('entry.png is not a PNG file');
}
if (bytes.length < 33 || bytes.toString('latin1', 12, 16) !== 'IHDR') {
  throw new Error('entry.png has no IHDR chunk');
}
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width > 1024 || height > 1024) {
  throw new Error(`entry.png is ${width}x${height}, over the 1024x1024 limit`);
}
if (bytes.length > 1048576) {
  throw new Error(`entry.png is ${bytes.length} bytes, over the 1 MiB limit`);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);

// Verify the copy landed byte-identical: the grader runs the program twice
// and both runs must write the same bytes.
const copied = readFileSync(target);
const sha256 = createHash('sha256').update(bytes).digest('hex');
const copiedSha256 = createHash('sha256').update(copied).digest('hex');
if (copiedSha256 !== sha256) {
  throw new Error('copied entry.png does not match the source');
}

console.log(`entry.png: ${width}x${height}, ${bytes.length} bytes, sha256 ${sha256}`);
console.log(`wrote ${target}`);
