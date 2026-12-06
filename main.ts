// news-image-7dec-55c7c202 — copies the entry image to the output directory.
// Node 22, standard library only. No network, deterministic: the same
// bytes are written on every run.
import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");

const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
mkdirSync(outDir, { recursive: true });
const target = join(outDir, "entry.png");

// Read the bundled image and check it is a whole PNG within the limits:
// at most 1 MiB and at most 1024 by 1024 pixels.
const bytes = readFileSync(source);
if (bytes.length < 8) {
  throw new Error(`entry.png is ${bytes.length} bytes, too small to be a PNG`);
}
if (bytes.length > 1048576) {
  throw new Error(`entry.png is ${bytes.length} bytes, over the 1 MiB limit`);
}
const pngSignature = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);
if (!bytes.subarray(0, 8).equals(pngSignature)) {
  throw new Error("entry.png is not a PNG file");
}
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width > 1024 || height > 1024) {
  throw new Error(`entry.png is ${width}x${height}, over the 1024x1024 limit`);
}
console.log(`entry.png: ${width}x${height}, ${bytes.length} bytes — OK`);

// Copy the image to the output directory, then verify the copy byte for
// byte so a partial write can never pass silently.
copyFileSync(source, target);
const written = readFileSync(target);
if (!written.equals(bytes)) {
  throw new Error("verification failed: /output/entry.png differs from entry.png");
}
const size = statSync(target).size;
console.log(`wrote ${target} (${size} bytes) — verified identical`);
