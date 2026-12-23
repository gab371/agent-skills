---
name: colab-3d-batch
description: >-
  Runs batch open-source 3D asset generation (TRELLIS / TRELLIS.2, Hunyuan3D, or TripoSR)
  on Google Colab using the user's Google AI Pro compute units (200 CCUs/mo) via
  googlecolab/colab-mcp, caching weights and saving raw .glb exports to Google Drive,
  then handing off cleanup to asset-pipeline-cc0-blender. Use ONLY when generating
  custom hero 3D assets on Colab (never for the CC0-based MVP, never via public ComfyUI tunnels).
---

# Colab 3D Batch Pipeline (`colab-mcp` + Google AI Pro)

Generates custom stylized hero meshes (karts, trophies, track landmarks, item props) in **short batch sessions** using open-weights 3D models on Google Colab, keeping **zero third-party accounts** and **zero public tunnels**.

## Hard Rules

1. **No MVP blocking:** Use `asset-pipeline-cc0-blender` (CC0 + Blender) for prototyping and gameplay MVP. Run Colab batches **only** after the gameplay loop works or when custom hero art is explicitly requested.
2. **No ComfyUI tunnels on Colab:** Do **not** expose ComfyUI via `ngrok` (1 GB free cap) or `trycloudflare` as a headless backend server — it risks Colab ToS disconnection and wastes CCUs.
3. **Cache weights on Google Drive:** TRELLIS.2-4B + DINOv3 weights (~15–18 GB) must persist under `/content/drive/MyDrive/peerkart-ai-cache/` so restarts skip re-downloading.
4. **Disconnect immediately after batch:** Always remind the user (or verify) to disconnect/delete the runtime once `.glb` exports finish so A100 CCUs are never burned idle.
5. **Client compatibility check:** `googlecolab/colab-mcp` requires a client supporting `notifications/tools/list_changed` and a Colab tab open in the browser. If the `colab-mcp` tools do not appear in the current runner, hand the user [peerkart_3d_batch.ipynb](./references/peerkart_3d_batch.ipynb) to open directly in Colab instead of hacking around it.

## GPU Selection Guide (200 CCUs / month on Google AI Pro)

| GPU | VRAM | Burn rate | Approx. monthly budget | Best use |
| --- | --- | --- | --- | --- |
| **A100** | 40 / 80 GB | ~10.5–13 CU/h | ~15–19 h | **Default choice** for TRELLIS.2 / full PBR batch |
| **L4** | 24 GB | ~3.0 CU/h | ~65 h | Lower-res TRELLIS / lighter image-to-3D batches |
| **T4** | 16 GB | ~1.1–1.96 CU/h | ~100–180 h | **TripoSR / lightweight tests only** (high OOM risk on TRELLIS.2) |

*(Check live CU/h in Colab's RAM/Disk meter before starting long runs.)*

## Batch Workflow

1. **Prepare clean concept inputs locally:**
   - Single object per image, neutral/transparent background, 3/4 view, strong silhouette, bright even lighting (ideal for stylized Mario Kart / Speedstorm proportions).
   - Place inputs in Google Drive: `MyDrive/peerkart-3d/inputs/`.
2. **Open [peerkart_3d_batch.ipynb](./references/peerkart_3d_batch.ipynb)** in Google Colab and pick **Runtime → Change runtime type → A100** (or L4/T4 for lighter models).
3. **Run cells via `colab-mcp` (or interactively):**
   - Cell 1: Verify GPU VRAM + mount Google Drive + create cache/input/output directories.
   - Cell 2: Clone/install chosen open-weights repo (`TripoSR` for fast low-VRAM prototyping, or `TRELLIS.2` / `Hunyuan3D` with CUDA wheels matching Colab's active PyTorch/CUDA version — inspect `torch.__version__` and `nvcc --version` first!).
   - Cell 3: Set `HF_HOME` / `TORCH_HOME` to `MyDrive/peerkart-ai-cache/` and run batch image-to-3D over `inputs/` → write `.glb` to `MyDrive/peerkart-3d/outputs_raw/`.
   - Cell 4: Print file sizes & summary, flush Drive (`drive.flush_and_unmount()` optional), remind user to **Runtime → Disconnect and delete runtime**.
4. **Handoff to `asset-pipeline-cc0-blender`:**
   - Download `outputs_raw/*.glb` locally (or sync via Google Drive Desktop).
   - Run Blender cleanup (decimation, `Z=0` grounding, wheel separation, pivot centering, PBR check) + `@gltf-transform/cli` optimization (`meshopt` + `webp` ≤ 1024px) + `validate`.

## Troubleshooting

- **CUDA wheel build errors on TRELLIS.2** (`cumesh`, `nvdiffrast`, `flex_gemm`, `o_voxel`): print `torch.__version__`, `torch.version.cuda`, and `python --version` in Cell 1 before installing. Colab periodically upgrades PyTorch/Python; fall back to prebuilt matching wheels or **TripoSR** if a dependency hasn't caught up.
- **OOM during mesh texturing:** switch from L4/T4 to A100, or lower texture resolution (`512`–`1024`) and run `torch.cuda.empty_cache()` between items.
