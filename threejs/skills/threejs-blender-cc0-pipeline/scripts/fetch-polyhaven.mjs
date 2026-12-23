#!/usr/bin/env node
/**
 * Zero-account Poly Haven CC0 fetcher for Three.js games.
 * Fetches 1K PBR sets (diff/nor/rough), split 1K HDRI + 4K sky JPG, and size-guarded glTF models.
 *
 * Example:
 *   node fetch-polyhaven.mjs --out ./public/assets \
 *     --hdri kloofendal_48d_partly_cloudy_puresky \
 *     --sky4k kloofendal_48d_partly_cloudy_puresky \
 *     --tex castle_brick_01:stone,leafy_grass:meadow \
 *     --models rock_moss_set_01:ph_moss_rock,fern_02:ph_fern \
 *     --max-mb 15
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const args = process.argv.slice(2);
if (args.includes("--help") || args.includes("-h") || args.length === 0) {
  console.log(`Usage: node fetch-polyhaven.mjs --out <assets-dir> [options]
Options:
  --out <dir>              Destination assets root (creates env/, textures/, models_raw/)
  --hdri <slug>            Poly Haven sky slug to fetch as 1K HDRI (env/sky_1k.hdr)
  --sky4k <slug>           Poly Haven sky slug to fetch as crisp 4K JPG (env/sky_4k.jpg)
  --tex <slug:prefix,...>  Comma-separated 1K PBR texture sets (diff/nor/rough)
  --models <slug:name,...> Comma-separated 1K glTF models (downloaded to models_raw/)
  --max-mb <num>           Skip any model whose total size exceeds this cap (default: 15)
  --help                   Show this help message`);
  process.exit(0);
}

const getArg = (flag, fallback = null) => {
  const i = args.indexOf(flag);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};

const outRoot = getArg("--out");
if (!outRoot) {
  console.error("Error: --out <dir> is required.");
  process.exit(1);
}
const hdriSlug = getArg("--hdri");
const sky4kSlug = getArg("--sky4k");
const texSpec = getArg("--tex", "");
const modelSpec = getArg("--models", "");
const maxBytes = Number(getArg("--max-mb", "15")) * 1024 * 1024;

const envDir = path.join(outRoot, "env");
const texDir = path.join(outRoot, "textures");
const rawDir = path.join(outRoot, "models_raw");

const parsePairs = (spec) =>
  spec
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean)
    .map((pair) => {
      const [slug, alias] = pair.split(":");
      return [slug, alias || slug];
    });

async function fetchJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status} for ${url}`);
  return res.json();
}

async function download(url, dest) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status} for ${url}`);
  const buf = Buffer.from(await res.arrayBuffer());
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  fs.writeFileSync(dest, buf);
  return buf.length;
}

async function fetchHdri(slug) {
  const files = await fetchJson(`https://api.polyhaven.com/files/${slug}`);
  const url = files.hdri?.["1k"]?.hdr?.url;
  if (!url) throw new Error(`Missing 1k hdr for ${slug}`);
  const sz = await download(url, path.join(envDir, "sky_1k.hdr"));
  console.log(`HDRI  sky_1k.hdr (${slug}): ${Math.round(sz / 1024)} KB`);
}

async function fetchSky4k(slug) {
  const files = await fetchJson(`https://api.polyhaven.com/files/${slug}`);
  const url = files.tonemapped?.url;
  if (!url) throw new Error(`Missing tonemapped jpg for ${slug}`);
  const tmpRaw = path.join(envDir, "_sky_raw.jpg");
  const outJpg = path.join(envDir, "sky_4k.jpg");
  await download(url, tmpRaw);
  try {
    execFileSync("sips", ["-Z", "4096", "-s", "format", "jpeg", "-s", "formatOptions", "86", tmpRaw, "--out", outJpg], { stdio: "ignore" });
    fs.unlinkSync(tmpRaw);
  } catch {
    fs.renameSync(tmpRaw, outJpg);
    console.warn("WARN  sips unavailable; kept original tonemapped sky resolution.");
  }
  console.log(`SKY4K sky_4k.jpg (${slug}): ${Math.round(fs.statSync(outJpg).size / 1024)} KB`);
}

async function fetchTextureSet(slug, prefix) {
  const files = await fetchJson(`https://api.polyhaven.com/files/${slug}`);
  const findJpg = (keys) => {
    for (const k of keys) {
      const entry = files[k]?.["1k"]?.jpg;
      if (entry?.url) return entry.url;
    }
    return null;
  };
  const diffUrl = findJpg(["Diffuse", "col", "col_01", "Color"]);
  const norUrl = findJpg(["nor_gl", "Normal"]);
  const roughUrl = findJpg(["Rough", "roughness"]);
  if (!diffUrl || !norUrl || !roughUrl) {
    console.warn(`WARN  ${slug} missing map:`, { diff: !!diffUrl, nor: !!norUrl, rough: !!roughUrl, keys: Object.keys(files) });
  }
  const tasks = [];
  if (diffUrl) tasks.push(download(diffUrl, path.join(texDir, `${prefix}_diff.jpg`)));
  if (norUrl) tasks.push(download(norUrl, path.join(texDir, `${prefix}_nor.jpg`)));
  if (roughUrl) tasks.push(download(roughUrl, path.join(texDir, `${prefix}_rough.jpg`)));
  const sizes = await Promise.all(tasks);
  console.log(`TEX   ${prefix} (${slug}): ${Math.round(sizes.reduce((a, b) => a + b, 0) / 1024)} KB`);
}

async function fetchModel(slug, outName) {
  const files = await fetchJson(`https://api.polyhaven.com/files/${slug}`);
  const g1k = files.gltf?.["1k"]?.gltf;
  if (!g1k?.url) {
    console.warn(`WARN  model ${slug} missing 1k gltf`);
    return;
  }
  const includes = Object.entries(g1k.include || {});
  const totalEst = (g1k.size || 0) + includes.reduce((s, [, m]) => s + (m.size || 0), 0);
  if (totalEst > maxBytes) {
    console.warn(`SKIP  ${outName} (${slug}): ${Math.round(totalEst / (1024 * 1024))} MB exceeds --max-mb cap`);
    return;
  }
  const dir = path.join(rawDir, outName);
  fs.mkdirSync(dir, { recursive: true });
  const gltfName = path.basename(new URL(g1k.url).pathname);
  let total = await download(g1k.url, path.join(dir, gltfName));
  await Promise.all(includes.map(async ([rel, meta]) => { total += await download(meta.url, path.join(dir, rel)); }));
  console.log(`MODEL ${outName} (${slug}): ${gltfName}, ${includes.length} includes, ${Math.round(total / 1024)} KB`);
}

async function main() {
  if (hdriSlug) await fetchHdri(hdriSlug);
  if (sky4kSlug) await fetchSky4k(sky4kSlug);
  for (const [slug, prefix] of parsePairs(texSpec)) await fetchTextureSet(slug, prefix);
  for (const [slug, name] of parsePairs(modelSpec)) await fetchModel(slug, name);
  console.log("DONE.");
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
