---
name: threejs-frame-check
description: Check a local Three.js demo for blank frames, shader errors, viewport overflow, frame pacing and draw-call overruns with Playwright. Use for desktop and mobile smoke tests after rendering changes.
---

# Three.js frame check

Run from the project directory where Node.js 20+ can resolve `playwright`. Google Chrome must be installed. The checker installs nothing. Use only trusted demos: local pages can still load external resources.

1. Replace `<skill-dir>` with this skill's directory. Choose a **new or empty** output directory each run.

   ```sh
   node "<skill-dir>/scripts/check.mjs" http://localhost:5173/ --out frame-check-01 --frames 120 --budget 150
   ```

   A file path or `file:///` URL also works. Use localhost if browser security blocks modules or assets. Defaults: 120 intervals (1–3600), 150 draw calls (positive integer).

2. Read `report.json`. Exit 0 means no detected failures, 1 means a check failed, 2 means setup or CLI failure. Check both runs and **report missing metrics as unverified**, never as zero.
   - After a one-second warmup, the checker measures `requestAnimationFrame` intervals: average FPS, p99 and worst milliseconds, and counts above 16.67 and 33.33 ms. These are browser timings, not GPU timings or actual device benchmarks. Hardware fields may be null or reflect software rendering.
   - Optional: expose a synchronous, read-only `window.__gameDebug__.getMetrics()` returning `{ drawCalls, triangles }` for the last rendered frame. Capture scene counters before post-processing resets them. Any sampled draw count above budget fails. `peaks` reports each maximum; `missing` counts unavailable or invalid samples.
   - Page exceptions, shader errors in the console, overflow beyond 1 CSS pixel, and near-uniform screenshots fail. Blank detection samples the decoded screenshot in a separate 2D canvas, not the live WebGL buffer.

3. Open `desktop.png` (1280×720) and `mobile.png` (844×390, touch emulation). Verify the scene loaded, HUD fits, highlights and shadows retain detail, and geometry has no gaps or floating objects. A HUD can hide a blank scene from the detector. Manually review motion and busy scenes: only one screenshot per viewport is captured, with no interaction.
