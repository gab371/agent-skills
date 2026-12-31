# agent-skills

Personal agent skills (Claude Code, Cursor, and others reading `SKILL.md`), plus skills for my P2Play stack.

| Skill | What it does |
|---|---|
| `slop-to-spec` | Silently upgrades casual prompts into internal specs, loads `skill-routing.json`, implements directly, and replies concisely without jargon |
| `create-plan` / `implem-plan` | Categorized plans in `.plans/`, then step-by-step implementation |
| `pr-fix-plan` | Triage a PR's review comments into a fix plan |
| `code-review` / `ci-code-review` / `publish-review` | Multi-agent review, CI variant, publish on the PR |
| `ticket-review-done` | Comment and reassign the ticket (Git issue or Jira) after a review |
| `open-pr` / `git-standards` / `worktree` | Git workflow |
| `bug-hunt` | Find or reproduce bugs |
| `testing-strategy` | What to test at which level |
| `living-docs` | Keep documentation true to the code |
| `update-libraries` / `update-dependencies` | npm / Maven updates |
| `zod-v4` | Zod v4 patterns |

## P2Play stack (`p2play/skills`)

| Skill | What it does |
|---|---|
| `p2play-new-game` | Create or port a game to the P2Play stack and register it in the hub |
| `p2play-architecture` | core / network / hooks / components layering, 300-line limit |
| `p2play-hub-integration` | Dual build, `window.mountXxx`, `hub-manifest.json`, embedded mode |
| `p2play-network-security` | Host-authoritative rules, identity, turn nonces |
| `p2play-presence-reconnect` | Disconnect grace, F5 reconnect, seat policy |
| `p2play-pre-game-config` | Decks, variants and house rules before launch |
| `p2play-ui-kit` | Shared lobby, chat, voice, spectator, Tailwind setup |
| `p2play-testing` | Vitest engine tests, Playwright, hub E2E |
| `p2play-release` | Core / game / hub release and pin flow |
| `p2play-core-dev` | Working inside `p2play-core` |

## Three.js & 3D Game Pipeline (`threejs/skills`)

### Visual studio: start with one brief

![Seven real-time looks and a Blender import](threejs/skills/threejs-art-director/directions.jpg)

Install the three folders together (each also works independently):

```sh
npx skills add gab371/agent-skills --skill threejs-art-director blender-art-factory threejs-frame-check
```

- [threejs-art-director](threejs/skills/threejs-art-director/SKILL.md): choose a look or supply a palette, scaffold a working Three.js scene or add modules only. Includes HDR, depth-based ambient occlusion, bloom, focus, material shaders, masked fur, particles and a chase camera.
- [blender-art-factory](gamedev/skills/blender-art-factory/SKILL.md): use the same palette for procedural solid-color props, editable `.blend` collections and batched GLBs. Includes a pocket camera example and shape builders.
- [threejs-frame-check](threejs/skills/threejs-frame-check/SKILL.md): inspect local desktop and touch-size frames, shader failures, overflow, browser timing and optional draw stats.

**Try it from this checkout** with Node 22.12+, Chrome and optional Blender 5.x. Use fresh output names. No installation into your agent is required for the demo.

```sh
node threejs/skills/threejs-art-director/scripts/create.mjs shot feature
cd shot
npm install
npm test
npm run proofs
# Optional Blender round trip:
blender -b --factory-startup --python-exit-code 1 --python ../gamedev/skills/blender-art-factory/scripts/camera.py -- camera-pack --palette palette.json
node model.mjs camera-pack/glb/camera.glb
npm run proofs -- --model
npm run dev
```

Open the printed URL or append `?model=1` for the imported prop. Compare the seven stills in `shot/proofs/`. For a custom look edit `art.json`, run `npm run palette`, then rebuild props into a fresh directory. The runtime requires no paid APIs. The toolchain uses npm for dependencies.

Example prompt: “Use threejs-art-director, blender-art-factory and threejs-frame-check. Make an original miniature clock shop with a brass automaton, fabric awning and drifting pollen. Keep the protagonist sharp. Deliver editable assets, scene, matched stills and measured frame costs.” If the style is omitted the director offers a single choice; it doesn't promise a quality score or require a specific model.

### Additional pipeline tools

| Skill | What it does |
|---|---|
| `asset-pipeline-cc0-blender` | Sources zero-account CC0 assets, cleans/separates kart parts in Blender, optimizes `.glb` |
| `colab-3d-batch` | Optional Google Colab batch 3D asset generation (TRELLIS / Hunyuan3D / TripoSR) via `colab-mcp` |
| `threejs-storybook-pbr` | Bright, glare-free Switch 2 Storybook PBR lighting, SSS shaders, selective bloom, grass/flower carpets, GLSL energy pads |
| `threejs-blender-cc0-pipeline` | Automated Poly Haven CC0 fetcher, Blender Cycles botanical card baker/tree builder, safe `gltf-transform` wrapper |
| `threejs-visual-qa` | GLB primitive/shadow draw-call auditor, read-only renderer telemetry, Playwright visual QA checklist |

## PeerKart / game dev (own skills)

| Skill | Where | What it does |
|---|---|---|
| `arcade-racer-game-designer` | `gamedev/skills` | Kart racer game design (cups, shortcuts, items, AI) |
| `create-map` | `gamedev/skills` | Full PeerKart welded-KCL circuit from one prompt |
| `project-guidelines` | `gamedev/skills` | PeerKart architecture, art direction, QA runbook |
| `p2play-stylized-blender` | `gamedev/skills` | Procedural stylized Blender assets (from p2play-open-assets) |
| `blender-comfyui-assets` | `gamedev/skills` | Generic DA-agnostic Blender blockout → ComfyUI `Qwen-Image-2.1 Viggle Turbo v0.3` pipeline, surgical RGBA cutouts, shared bbox, visual QA |

`colab-3d-batch` and `asset-pipeline-cc0-blender` are in `threejs/skills`.

## Third-party skills

Not copied here. They are pinned in [`skills-lock.json`](./skills-lock.json) (Blender, gamedev and `threejs-*` skills) and restored with `npx skills install`. The Flutter/Dart skills come from the Antigravity Flutter plugin.

Tickets are a Git issue (`123`) or a Jira key (`ABC-123`), always optional.

## Install

With the [`skills`](https://skills.sh) CLI (works on any repo, public or private you can clone):

```bash
npx skills add gab371/agent-skills                      # pick interactively
npx skills add gab371/agent-skills --list               # list the skills
npx skills add gab371/agent-skills --skill create-plan implem-plan
npx skills install                                      # restore from skills-lock.json
```

Skills are discovered by their `SKILL.md` anywhere under `common/skills/`, `p2play/skills/`, `threejs/skills/`, and `gamedev/skills/`. Each folder is self-contained.

Manual: copy or symlink a skill folder into `~/.claude/skills/` (or `.claude/skills/` of a project).
