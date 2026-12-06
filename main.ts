// Front-page image entry: ship the pre-rendered PNG to the output folder.
// Node 22, standard library only. No network access, and the output is the
// same on every run because the bytes come from the bundled file, never
// from a fresh render at grade time.
import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const LIMIT_BYTES = 1048576;
const LIMIT_SIDE = 1024;
const MAGIC = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

function die(message) {
  throw new Error(message);
}

function pngSize(png) {
  if (png.length < 24) {
    die(`entry.png is only ${png.length} bytes, too short for a PNG header`);
  }
  for (let i = 0; i < MAGIC.length; i += 1) {
    if (png[i] !== MAGIC[i]) {
      die("entry.png does not start with the PNG magic bytes");
    }
  }
  return { width: png.readUInt32BE(16), height: png.readUInt32BE(20) };
}

function main() {
  const root = dirname(fileURLToPath(import.meta.url));
  const from = join(root, "entry.png");
  if (!existsSync(from)) {
    die("entry.png is missing from the repository");
  }
  const data = readFileSync(from);
  if (data.length > LIMIT_BYTES) {
    die(`entry.png is ${data.length} bytes, above the 1 MiB cap`);
  }
  const size = pngSize(data);
  if (size.width > LIMIT_SIDE || size.height > LIMIT_SIDE) {
    die(`entry.png is ${size.width}x${size.height}, above the 1024x1024 cap`);
  }
  const dir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  mkdirSync(dir, { recursive: true });
  const to = join(dir, "entry.png");
  copyFileSync(from, to);
  const back = readFileSync(to);
  if (back.length !== data.length || !back.equals(data)) {
    die("the copy in the output folder differs from entry.png");
  }
  console.log(
    `front page ${size.width}x${size.height}, ${data.length} bytes -> ${to} (verified)`,
  );
}

main();
