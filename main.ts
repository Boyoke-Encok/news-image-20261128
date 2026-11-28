// news-image-20261128 entrypoint (Node 22, standard library only).
//
// The poster itself is drawn by news-image-20261128-draw.py and stored
// here as entry.png. This program's only job is to hand that file to the
// grader: check it is a whole PNG inside the gate's limits, drop it in
// MAKEFUN_OUTPUT_DIR (or /output), then prove the copy is byte-identical
// to the file in this repository.
//
// Local check:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;

const here = dirname(fileURLToPath(import.meta.url));
const sourcePath = join(here, 'entry.png');
const destDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const destPath = join(destDir, 'entry.png');

const picture = readFileSync(sourcePath);

const pngMagic = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (picture.length < 33 || !picture.subarray(0, 8).equals(pngMagic)) {
  throw new Error('entry.png is not a PNG (bad signature)');
}
if (picture.toString('ascii', 12, 16) !== 'IHDR') {
  throw new Error('entry.png has no IHDR chunk where one belongs');
}
if (picture.toString('ascii', picture.length - 8, picture.length - 4) !== 'IEND') {
  throw new Error('entry.png has no IEND chunk at its end (truncated file)');
}
const width = picture.readUInt32BE(16);
const height = picture.readUInt32BE(20);
const problems: string[] = [];
if (picture.length > MAX_BYTES) {
  problems.push(`file is ${picture.length} bytes, over the ${MAX_BYTES} byte cap`);
}
if (width > MAX_SIDE || height > MAX_SIDE) {
  problems.push(`image is ${width}x${height}, over the ${MAX_SIDE}x${MAX_SIDE} cap`);
}
if (width < 1 || height < 1) {
  problems.push(`image is ${width}x${height}, which is not a real size`);
}
if (problems.length > 0) {
  for (const p of problems) console.error(`gate: ${p}`);
  throw new Error('entry.png fails the gate limits above');
}

if (!existsSync(destDir)) mkdirSync(destDir, { recursive: true });
writeFileSync(destPath, picture);

const copied = readFileSync(destPath);
const fingerprint = (buf: Buffer): string =>
  createHash('sha256').update(buf).digest('hex');
if (fingerprint(copied) !== fingerprint(picture)) {
  throw new Error('copied entry.png does not match the repository file');
}

console.log(
  `entry ready: ${width}x${height} PNG, ${picture.length} bytes, ` +
  `sha256 ${fingerprint(picture)} -> ${destPath}`,
);
