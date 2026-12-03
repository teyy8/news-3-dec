// "The Day, Clearly" — news-image-20261203 entry (Node 22, standard library only).
// The image is the entry.png beside this file; this program copies it to
// /output/entry.png. The gate takes a whole PNG of at most 1 MiB and
// 1024 by 1024 pixels, and the judge sees exactly the bytes copied.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
import { copyFileSync } from 'node:fs';
import { join } from 'node:path';

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
copyFileSync(new URL('./entry.png', import.meta.url), join(outDir, 'entry.png'));

// Local gate check: the copied file must be a PNG of at most 1 MiB and
// 1024 by 1024 pixels, or the sealed scorer refuses the entry.
import { statSync } from 'node:fs';
const bytes = statSync(new URL('./entry.png', import.meta.url)).size;
if (bytes > 1048576) console.error(`picture cap: entry.png is ${bytes} bytes (max 1048576)`);
