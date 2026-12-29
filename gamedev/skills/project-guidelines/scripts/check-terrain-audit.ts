/**
 * PeerKart multi-track terrain & horizon safety audit.
 * Run: npm_config_registry=https://registry.npmjs.org/ npx --yes tsx .agents/skills/project-guidelines/scripts/check-terrain-audit.ts
 */
import { TRACK_IDS } from "../../../../src/core/constants";
import { sampleHazards } from "../../../../src/core/hazards";
import { getChasmJumpLayout } from "../../../../src/core/shortcuts";
import { getTrack, sampleTrack } from "../../../../src/core/track";
import { getBiomePreset } from "../../../../src/game/biomes";
import {
  getWorldRadii,
  sampleWorldFloorY,
  WORLD_RIDGE_ANGLES,
  WORLD_RIDGE_DIST_SCALE,
} from "../../../../src/game/worlds/index";
import { isOverpassUpperSample, smoothBridgeMask } from "../../../../src/game/worlds/shared";

const shellsSeen = new Set<string>();
let failed = false;

const check = (label: string, ok: boolean, detail: string) => {
  console.log(`${ok ? "PASS" : "FAIL"}  ${label}: ${detail}`);
  if (!ok) failed = true;
};

for (const id of TRACK_IDS) {
  const track = getTrack(id);
  const biome = getBiomePreset(track.biome);
  const { cx, cz, rx, rz } = getWorldRadii(track);
  shellsSeen.add(track.worldShell);

  // 1. Lighthouse bluff (where enabled).
  if (biome.includeLighthouse) {
    let lhX = cx + rx * 0.72;
    const lhZ = cz - 14;
    if (Math.abs(sampleTrack(track, lhX, lhZ).lateralOffset) <= track.barrierHalfWidth + 24) {
      lhX = cx + rx * 0.88;
    }
    const lhY = sampleWorldFloorY(track, lhX, lhZ, biome);
    check(`${id} lighthouse bluff`, lhY >= 2.0, `${lhY.toFixed(2)}m at (${lhX.toFixed(0)}, ${lhZ.toFixed(0)})`);
  }

  // 2. Grandstand pad (where enabled).
  if (biome.includeGrandstand) {
    const sStand = track.samples[8 % track.samples.length];
    const standX = sStand.x - sStand.rx * (track.barrierHalfWidth + 9.0);
    const standZ = sStand.z - sStand.rz * (track.barrierHalfWidth + 9.0);
    let maxStandDiff = 0;
    for (let dt = -12; dt <= 12; dt += 4) {
      for (let dr = -6; dr <= 6; dr += 3) {
        const wx = standX + sStand.tx * dt + sStand.rx * dr;
        const wz = standZ + sStand.tz * dt + sStand.rz * dr;
        const target = track.worldShell === "coastal-island" ? sStand.y - 0.58 : sStand.y - 0.65;
        maxStandDiff = Math.max(maxStandDiff, Math.abs(sampleWorldFloorY(track, wx, wz, biome) - target));
      }
    }
    check(`${id} grandstand pad`, maxStandDiff < 2.2, `maxDelta=${maxStandDiff.toFixed(3)}m`);
  }

  // 3. Distant horizon ridges (coastal-island only).
  if (track.worldShell === "coastal-island") {
    let minRadial = Infinity;
    for (let idx = 0; idx < WORLD_RIDGE_ANGLES.length; idx++) {
      const ang = WORLD_RIDGE_ANGLES[idx];
      const px = cx + Math.cos(ang) * rx * WORLD_RIDGE_DIST_SCALE;
      const pz = cz + Math.sin(ang) * rz * WORLD_RIDGE_DIST_SCALE;
      const rotY = -ang + Math.PI * 0.5;
      const c = Math.cos(rotY);
      const s = Math.sin(rotY);
      for (let ix = -210; ix <= 210; ix += 42) {
        for (let iz = -70; iz <= 70; iz += 35) {
          const wx = px + ix * 1.35 * c + iz * s;
          const wz = pz - ix * 1.35 * s + iz * c;
          const rad = Math.hypot((wx - cx) / rx, (wz - cz) / rz);
          if (rad < minRadial) minRadial = rad;
        }
      }
    }
    check(`${id} distant ridge clearance`, minRadial >= 1.15, `minRadial=${minRadial.toFixed(3)} (expected >= 1.15)`);
  }

  // 4. Finite world floor, grounded-road ratio (Maps 2-6 >= 75%), & gap drops below road elevation.
  let allFinite = true;
  let groundedCount = 0;
  let checkedCount = 0;
  for (let i = 0; i < track.samples.length; i += 4) {
    const s = track.samples[i];
    const fy = sampleWorldFloorY(track, s.x, s.z, biome);
    if (!Number.isFinite(fy)) allFinite = false;
    if (isOverpassUpperSample(track, i) || smoothBridgeMask(track, s.s, 0.01) > 0.5) continue;
    checkedCount++;
    if (Math.abs(s.y - fy) < 1.8) groundedCount++;
  }
  check(`${id} finite floor sampling`, allFinite, `shell=${track.worldShell}`);
  if (track.id !== "circuit-azur") {
    const ratio = groundedCount / Math.max(1, checkedCount);
    check(
      `${id} grounded road ratio`,
      ratio >= 0.75,
      `${(ratio * 100).toFixed(1)}% (${groundedCount}/${checkedCount} samples within 1.8m of terrain; expected >= 75%)`,
    );
  }

  for (const g of track.gapRanges) {
    const midS = (g.sStart + g.sEnd) * 0.5;
    const midIdx = Math.floor((((midS % 1) + 1) % 1) * track.samples.length) % track.samples.length;
    const s = track.samples[midIdx];
    const floorY = sampleWorldFloorY(track, s.x, s.z, biome);
    check(`${id} gap drop [${g.sStart}..${g.sEnd}]`, floorY < s.y - 3, `floorY=${floorY.toFixed(1)}m < roadY=${s.y.toFixed(1)}m`);
  }

  // Law 1 automated gate: non-Azur chasm-jump shortcuts must NEVER sit atop an extruded narrow terrain wall.
  if (track.id !== "circuit-azur") {
    for (const sc of track.shortcuts) {
      if (sc.kind !== "chasm-jump") continue;
      const lay = getChasmJumpLayout(sc);
      const offRoadSamples = sc.samples.filter(
        (s) => s.arcLength >= lay.landStartM && Math.abs(sampleTrack(track, s.x, s.z).lateralOffset) > track.barrierHalfWidth + 6,
      );
      if (offRoadSamples.length === 0) continue;
      const ss = offRoadSamples[Math.floor(offRoadSamples.length / 2)];
      const fc = sampleWorldFloorY(track, ss.x, ss.z, biome);
      const fl = sampleWorldFloorY(track, ss.x - ss.rx * 14, ss.z - ss.rz * 14, biome);
      const fr = sampleWorldFloorY(track, ss.x + ss.rx * 14, ss.z + ss.rz * 14, biome);
      const spike = fc - Math.max(fl, fr);
      const ok = fc < ss.y - 3.0 || spike < 6.0;
      check(
        `${id}/${sc.id} no terrain-wall dike`,
        ok,
        `center=${fc.toFixed(1)}m sides=(${fl.toFixed(1)}, ${fr.toFixed(1)}) spike=${spike.toFixed(1)}m`,
      );
    }
  }

  // 5. Hazards evaluate to finite positions.
  const hInst = sampleHazards(track, 1000);
  const hOk = hInst.length === track.hazards.length && hInst.every((h) => Number.isFinite(h.x) && Number.isFinite(h.y) && Number.isFinite(h.z));
  check(`${id} hazards deterministic sample`, hOk, `count=${hInst.length}`);
}

check("all 4 worldShell families present", shellsSeen.size === 4, Array.from(shellsSeen).join(", "));
process.exit(failed ? 1 : 0);
