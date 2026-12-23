#!/usr/bin/env node
/**
 * Zero-dependency GLB budget auditor for Three.js web games.
 * Prints file size, nodes, meshes, primitives, estimated shadowed draw calls, and warnings.
 *
 * Usage:
 *   node audit-glb-budget.mjs <models-dir> [--max-prims 12] [--max-kb 350]
 */
import fs from "node:fs";
import path from "node:path";

const args = process.argv.slice(2);
if (args.includes("--help") || args.includes("-h") || args.length === 0) {
  console.log("Usage: node audit-glb-budget.mjs <models-dir> [--max-prims 12] [--max-kb 350]");
  process.exit(0);
}

const getNum = (flag, def) => {
  const i = args.indexOf(flag);
  return i >= 0 && args[i + 1] ? Number(args[i + 1]) : def;
};

const dir = args[0];
const maxPrims = getNum("--max-prims", 12);
const maxKb = getNum("--max-kb", 350);

const files = fs.readdirSync(dir).filter((f) => f.endsWith(".glb")).sort();
if (files.length === 0) {
  console.log(`No .glb files found in ${dir}`);
  process.exit(0);
}

console.log(
  "FILE".padEnd(26),
  "KB".padStart(7),
  "NODES".padStart(6),
  "MESH".padStart(5),
  "PRIMS".padStart(6),
  "SHAD~".padStart(6),
  "MATS".padStart(5),
  "FLAG",
);
console.log("-".repeat(78));

let warns = 0;
let totalKb = 0;
let totalPrims = 0;

for (const f of files) {
  const full = path.join(dir, f);
  const buf = fs.readFileSync(full);
  const kb = buf.length / 1024;
  totalKb += kb;
  if (buf.readUInt32LE(0) !== 0x46546c67) {
    console.log(f.padEnd(26), "INVALID GLB MAGIC");
    warns++;
    continue;
  }
  const jsonLen = buf.readUInt32LE(12);
  const j = JSON.parse(buf.slice(20, 20 + jsonLen).toString("utf8"));
  const nodes = (j.nodes || []).length;
  const meshes = (j.meshes || []).length;
  const prims = (j.meshes || []).reduce((s, m) => s + (m.primitives || []).length, 0);
  const mats = (j.materials || []).length;
  totalPrims += prims;
  const flags = [];
  if (prims > maxPrims) flags.push(`prims>${maxPrims}`);
  if (kb > maxKb) flags.push(`kb>${maxKb}`);
  if (flags.length) warns++;
  console.log(
    f.padEnd(26),
    kb.toFixed(1).padStart(7),
    String(nodes).padStart(6),
    String(meshes).padStart(5),
    String(prims).padStart(6),
    String(prims * 2).padStart(6),
    String(mats).padStart(5),
    flags.length ? `WARN(${flags.join(",")})` : "OK",
  );
}

console.log("-".repeat(78));
console.log(`TOTAL: ${files.length} files, ${(totalKb / 1024).toFixed(2)} MB, ${totalPrims} prims (~${totalPrims * 2} if all cast shadows), ${warns} warnings`);
