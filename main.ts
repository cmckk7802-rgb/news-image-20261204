// Entry program for news-image-20261204.
// Copies the pre-drawn front page (entry.png, built by draw.py in this
// repository) into the grader's output directory. Standard library only,
// no network, deterministic: the same bytes out on every run.
import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const repoRoot = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";

mkdirSync(outDir, { recursive: true });
copyFileSync(join(repoRoot, "entry.png"), join(outDir, "entry.png"));
