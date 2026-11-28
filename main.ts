// news-image-20261128: the finished picture sits beside this file as
// entry.png, and this program's whole job is to place a copy of it where
// the grader expects it, at $MAKEFUN_OUTPUT_DIR/entry.png (or /output
// when that variable is unset). Node 22, standard library only.

import { copyFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const here = new URL('.', import.meta.url).pathname;

mkdirSync(outDir, { recursive: true });
copyFileSync(join(here, 'entry.png'), join(outDir, 'entry.png'));
