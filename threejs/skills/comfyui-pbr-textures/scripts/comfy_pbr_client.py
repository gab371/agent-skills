"""Local ComfyUI PBR Texture Client (Qwen-Image-2.1 Viggle Turbo v0.3 + automatic PBR map extraction).

Connects to local ComfyUI (default http://localhost:8188), generates a flat unlit diffuse Albedo
texture (or runs a custom ComfyUI PBR workflow JSON such as CHORD/Marigold/TRELLIS), and derives
calibrated Normal, Roughness, AO, Metallic, and ORM maps via pbr_from_albedo.py.

Usage:
  python comfy_pbr_client.py \
    --prompt "weathered golden terracotta roof shingles, Zelda Switch 2 style" \
    --preset terracotta --size 1024 --seed 42 --make-seamless --out textures/roof

  python comfy_pbr_client.py --workflow workflows/chord_api.json --out textures/chord_out
"""
import argparse
import json
import random
import tempfile
import time
import urllib.request
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pbr_from_albedo import PRESETS, process_image

DEFAULT_COMFY = "http://localhost:8188"
DEFAULT_UNET = "qwen_image_2.1_int8_convrot.safetensors"
DEFAULT_LORA = "Qwen-Image-2.1-viggle-turbo-v0.3-6step-lora-r128.safetensors"
DEFAULT_CLIP = "qwen3vl_8b_int8_convrot.safetensors"
DEFAULT_VAE = "qwen_image_2.1_vae_bf16.safetensors"
DEFAULT_SIGMAS_6 = "1.0, 0.9375, 0.875, 0.75, 0.5, 0.25"

PBR_ALBEDO_SUFFIX = (
    ", orthographic top-down flat diffuse albedo texture, even overcast shadowless lighting, "
    "zero cast shadows, zero specular glare, high micro-surface detail, seamless tileable pattern"
)


def queue_prompt(graph: dict, comfy_url: str) -> str:
    payload = json.dumps({"prompt": graph}).encode("utf-8")
    req = urllib.request.Request(
        f"{comfy_url.rstrip('/')}/prompt",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    res = json.loads(urllib.request.urlopen(req, timeout=30).read())
    return res["prompt_id"]


def wait_for_images(prompt_id: str, comfy_url: str, timeout: int = 300) -> list:
    deadline = time.time() + timeout
    while time.time() < deadline:
        res = json.loads(urllib.request.urlopen(f"{comfy_url.rstrip('/')}/history/{prompt_id}", timeout=20).read())
        if prompt_id in res:
            outputs = res[prompt_id].get("outputs", {})
            images = []
            for node_out in outputs.values():
                for img in node_out.get("images", []):
                    images.append(img)
            return images
        time.sleep(1.0)
    raise TimeoutError(f"ComfyUI prompt {prompt_id} timed out after {timeout}s")


def download_image(img_meta: dict, comfy_url: str, dest: Path) -> Path:
    params = f"filename={img_meta['filename']}&subfolder={img_meta.get('subfolder', '')}&type={img_meta.get('type', 'output')}"
    data = urllib.request.urlopen(f"{comfy_url.rstrip('/')}/view?{params}", timeout=30).read()
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return dest


def build_qwen_t2i_graph(prompt: str, width: int, height: int, seed: int) -> dict:
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": DEFAULT_UNET, "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": DEFAULT_CLIP, "type": "qwen_image"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": DEFAULT_VAE}},
        "4": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["1", 0], "lora_name": DEFAULT_LORA, "strength_model": 1.0}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": prompt}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": ""}},
        "7": {"class_type": "EmptySD3LatentImage", "inputs": {"width": width, "height": height, "batch_size": 1}},
        "8": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}},
        "9": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
        "10": {"class_type": "SplitSigmas", "inputs": {"sigmas": ["11", 0], "step": 0}},
        "11": {"class_type": "ManualSigmas", "inputs": {"sigmas": DEFAULT_SIGMAS_6}},
        "12": {"class_type": "CFGGuider", "inputs": {"model": ["4", 0], "positive": ["5", 0], "negative": ["6", 0], "cfg": 1.0}},
        "13": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["8", 0], "guider": ["12", 0], "sampler": ["9", 0], "sigmas": ["10", 1], "latent_image": ["7", 0]}},
        "14": {"class_type": "VAEDecode", "inputs": {"samples": ["13", 0], "vae": ["3", 0]}},
        "15": {"class_type": "SaveImage", "inputs": {"images": ["14", 0], "filename_prefix": "comfy_pbr_albedo"}},
    }


def main():
    parser = argparse.ArgumentParser(description="Generate PBR texture packs via local ComfyUI.")
    parser.add_argument("--comfy-url", default=DEFAULT_COMFY)
    parser.add_argument("--prompt", type=str, help="Surface material prompt (PBR albedo guards appended automatically)")
    parser.add_argument("--raw-prompt", action="store_true", help="Do not append PBR albedo guards (e.g. for skyboxes/alpha cards)")
    parser.add_argument("--workflow", type=Path, help="Optional custom ComfyUI API workflow JSON (e.g. CHORD/Marigold)")
    parser.add_argument("--preset", choices=sorted(PRESETS.keys()), default="stone")
    parser.add_argument("--size", type=int, default=1024)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--make-seamless", action="store_true")
    parser.add_argument("--alpha-from-black", action="store_true")
    parser.add_argument("--out", type=Path, required=True, help="Output file prefix (e.g. textures/roof_shingles)")
    args = parser.parse_args()

    if args.workflow:
        graph = json.loads(args.workflow.read_text())
        pid = queue_prompt(graph, args.comfy_url)
        imgs = wait_for_images(pid, args.comfy_url)
        for idx, meta in enumerate(imgs):
            dest = Path(f"{args.out}_{idx}.png")
            download_image(meta, args.comfy_url, dest)
            print(f"[ok] downloaded {dest}")
        return

    if not args.prompt:
        parser.error("Provide --prompt or --workflow")

    seed = args.seed if args.seed is not None else random.randint(1, 2**31 - 1)
    full_prompt = args.prompt if args.raw_prompt else (args.prompt + PBR_ALBEDO_SUFFIX)
    graph = build_qwen_t2i_graph(full_prompt, args.size, args.size, seed)
    print(f"Queueing Qwen-Image-2.1 on {args.comfy_url} (seed={seed}, {args.size}x{args.size})...")
    pid = queue_prompt(graph, args.comfy_url)
    imgs = wait_for_images(pid, args.comfy_url)
    if not imgs:
        raise RuntimeError("ComfyUI returned no images")

    with tempfile.TemporaryDirectory() as tmp:
        raw_path = download_image(imgs[0], args.comfy_url, Path(tmp) / "albedo_raw.png")
        res = process_image(
            raw_path, args.out, preset=args.preset, size=args.size,
            make_seamless=args.make_seamless, alpha_from_black=args.alpha_from_black,
        )
        print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
