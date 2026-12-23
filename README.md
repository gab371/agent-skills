# agent-skills

Personal agent skills (Claude Code, Cursor, and others reading `SKILL.md`), plus skills for my P2Play stack.

| Skill | What it does |
|---|---|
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

| Skill | What it does |
|---|---|
| `slop-to-spec` | Translates casual/vague game prompts into concrete Three.js / physics / P2Play specs and teaches key terms |
| `asset-pipeline-cc0-blender` | Sources zero-account CC0 assets, cleans/separates kart parts in Blender, optimizes `.glb` |
| `colab-3d-batch` | Optional Google Colab batch 3D asset generation (TRELLIS / Hunyuan3D / TripoSR) via `colab-mcp` |
| `threejs-storybook-pbr` | Bright, glare-free Switch 2 Storybook PBR lighting, SSS shaders, selective bloom, grass/flower carpets, GLSL energy pads |
| `threejs-blender-cc0-pipeline` | Automated Poly Haven CC0 fetcher, Blender Cycles botanical card baker/tree builder, safe `gltf-transform` wrapper |
| `threejs-visual-qa` | GLB primitive/shadow draw-call auditor, read-only renderer telemetry, Playwright visual QA checklist |

Tickets are a Git issue (`123`) or a Jira key (`ABC-123`), always optional.

## Install

With the [`skills`](https://skills.sh) CLI (works on any repo, public or private you can clone):

```bash
npx skills add gab371/agent-skills                      # pick interactively
npx skills add gab371/agent-skills --list               # list the skills
npx skills add gab371/agent-skills --skill create-plan implem-plan
npx skills install                                      # restore from skills-lock.json
```

Skills are discovered by their `SKILL.md` anywhere under `common/skills/`, `p2play/skills/`, and `threejs/skills/`. Each folder is self-contained.

Manual: copy or symlink a skill folder into `~/.claude/skills/` (or `.claude/skills/` of a project).
