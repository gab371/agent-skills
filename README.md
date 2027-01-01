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

### Visual studio: create an asset from one brief

Use [threejs-art-director](threejs/skills/threejs-art-director/SKILL.md) for direction and [blender-art-factory](gamedev/skills/blender-art-factory/SKILL.md) for the model. Copy or symlink those two skill folders from this checkout into your agent's skills directory. **No web project is needed for an asset.** Blender 5.x is needed for the supplied Blender scripts.

**1. Pick a direction.** These are different design choices, not quality levels. Textures are welcome in all three.

- **Animated Feature (`feature`)** — cinematic character appeal, rounded shapes, selective detail in fur, fabric and lacquer. [Original stylized examples](threejs/skills/threejs-art-director/directions.jpg).
- **Detailed stylized game PBR (`nintendo`, default)** — cartoon shapes with rich, physically lit surfaces. For a modern Ocarina of Time–style adventure, emphasize atmosphere, organic edges and handmade materials. For a Mario Kart World–style racer, emphasize color separation, readable landmarks and material contrast at speed.
- **Ultra Realistic (`photoreal`)** — [Ice Racing](https://ice-racing.effi10.com/) or GTA 6 as visual references. Start with real dimensions, assembly, material references and plausible wear. Require textured PBR; a lighting preset cannot make a flat model realistic.

**2. Give the agent one prompt.** Start with “Use threejs-art-director and blender-art-factory. Deliver only the original asset, editable .blend, embedded GLB and texture sources. Do not change my game.” Append one of these:

- `feature`: “A courier's satchel for a film close-up. Soft bulging leather, oversized brass clasp, broad stitching and a folded cloth strap. Keep the silhouette readable at thumbnail size.”
- `nintendo`, adventure: “A hillside shrine gate viewed from 6 m. Asymmetric stone blocks, chipped edges, painted timber, sparse moss in protected joints. Use textured PBR with quiet grain and a clear opening.”
- `nintendo`, racing: “A trackside repair kiosk readable at 100 km/h. Exaggerated roofline, bold enamel panels, rubber bumpers, brushed fasteners. Keep the road-facing silhouette uncluttered. Use textured PBR.”
- `photoreal`: “A 1.2 m rally equipment case on a frozen service apron, viewed from 1 m. Model folded sheet metal, hinges, latches and seals. Use the supplied PBR sets, mask exposed metal at impact points and distinguish frost from polished ice. Identify any missing source maps.”

**3. Specify the texture source.** For `nintendo` and `photoreal`, use matched base color, tangent normal and roughness on detailed surfaces, plus metalness masks where materials mix. Supply a folder, authorize licensed scans, or request original procedural bakes. Preserve authored UVs with native glTF; use `build_pbr` for compatible procedural materials. `build()` is a solid-color path, not a textured final.

[comfyui-pbr-textures](threejs/skills/comfyui-pbr-textures/SKILL.md) is optional. A single albedo yields estimates, not measured relief or reflectance. For an existing game only, see [Three.js integration](threejs/skills/threejs-art-director/integration.md) and [frame checks](threejs/skills/threejs-frame-check/SKILL.md).

### Additional pipeline tools

| Skill | What it does |
|---|---|
| `asset-pipeline-cc0-blender` | Sources zero-account CC0 assets, cleans/separates kart parts in Blender, optimizes `.glb` |
| `colab-3d-batch` | Optional Google Colab batch 3D asset generation (TRELLIS / Hunyuan3D / TripoSR) via `colab-mcp` |
| `threejs-storybook-pbr` | Bright, glare-free Switch 2 Storybook PBR lighting, SSS shaders, selective bloom, grass/flower carpets, GLSL energy pads |
| `threejs-blender-cc0-pipeline` | Automated Poly Haven CC0 fetcher, Blender Cycles botanical card baker/tree builder, safe `gltf-transform` wrapper |
| `threejs-visual-qa` | GLB primitive/shadow draw-call auditor, read-only renderer telemetry, Playwright visual QA checklist |
| `comfyui-pbr-textures` | Local ComfyUI image workflows, offline PBR estimates, ORM packs and foliage alpha cards |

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
