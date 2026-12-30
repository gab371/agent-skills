"""
Generic ComfyUI API client for Qwen-Image-2.1 Viggle Turbo v0.3 (T2I & Edit/I2I).
Works with any project and any Art Direction (DA).

Usage examples:
  # 1) Create a Style Anchor (T2I)
  python comfy_qwen_client.py t2i \
    --prompt "Modern European football striker trophy..." \
    --width 768 --height 768 --seed 42 --out refs/style_ref.png

  # 2) Repaint a Blender blockout in the Style Anchor's DA (Edit)
  python comfy_qwen_client.py edit \
    --images blockout.png refs/style_ref.png \
    --prompt "Redraw the trophy from image 1 in the exact style of image 2..." \
    --width 768 --height 768 --out out/trophy_gold.png

  # 3) White/pale subject on chroma green background for clean cutout
  python comfy_qwen_client.py edit \
    --images base_jersey.png refs/style_ref.png --bg "#00D048" \
    --prompt "Recolor the jersey from image 1 to crisp white... solid flat #00D048 background." \
    --out out/jersey_white.png
"""
import argparse
import json
import os
import random
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import List, Optional, Tuple
from PIL import Image

DEFAULT_COMFY = "http://localhost:8188"
DEFAULT_UNET = "qwen_image_2.1_int8_convrot.safetensors"
DEFAULT_LORA = "Qwen-Image-2.1-viggle-turbo-v0.3-6step-lora-r128.safetensors"
DEFAULT_CLIP = "qwen3vl_8b_int8_convrot.safetensors"
DEFAULT_VAE = "qwen_image_2.1_vae_bf16.safetensors"
DEFAULT_SIGMAS_6 = "1.0, 0.9375, 0.875, 0.75, 0.5, 0.25"
DEFAULT_SIGMAS_9 = "1.0, 0.9583, 0.9167, 0.875, 0.75, 0.5, 0.25, 0.166, 0.083"


def parse_hex_color(hex_str: str) -> Tuple[int, int, int]:
    h = hex_str.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        raise ValueError(f"Invalid hex color: {hex_str}")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def flatten_if_rgba(src_path: str, bg: Tuple[int, int, int], tmp_dir: str) -> str:
    im = Image.open(src_path)
    if im.mode in ("RGBA", "LA") or ("transparency" in im.info):
        rgba = im.convert("RGBA")
        canvas = Image.new("RGBA", rgba.size, (*bg, 255))
        canvas.alpha_composite(rgba)
        out = os.path.join(tmp_dir, f"flat_{os.path.basename(src_path)}")
        canvas.convert("RGB").save(out)
        return out
    return src_path


def upload_image(filepath: str, comfy_url: str = DEFAULT_COMFY, name: Optional[str] = None) -> str:
    if name is None:
        name = os.path.basename(filepath)
    boundary = f"----ComfyAssetsBoundary{random.randint(100000, 999999)}"
    with open(filepath, "rb") as f:
        data = f.read()
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="image"; filename="{name}"\r\n'
        f"Content-Type: image/png\r\n\r\n"
    ).encode() + data + (
        f"\r\n--{boundary}\r\n"
        f'Content-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n'
        f"--{boundary}--\r\n"
    ).encode()
    req = urllib.request.Request(
        f"{comfy_url.rstrip('/')}/upload/image",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    res = json.loads(urllib.request.urlopen(req, timeout=30).read())
    return res["name"]


def build_graph(
    mode: str,
    prompt_text: str,
    img_names: Optional[List[str]] = None,
    width: Optional[int] = 768,
    height: Optional[int] = 768,
    seed: Optional[int] = None,
    resolution: int = 768,
    sigmas: str = DEFAULT_SIGMAS_6,
    unet: str = DEFAULT_UNET,
    lora: str = DEFAULT_LORA,
    lora_strength: float = 1.0,
    clip: str = DEFAULT_CLIP,
    vae: str = DEFAULT_VAE,
    prefix: str = "assets/gen",
) -> dict:
    if seed is None:
        seed = random.randint(1, 2**48)
    img_names = img_names or []
    images_input = {}
    for i, _ in enumerate(img_names, start=1):
        images_input[f"images.image_{i}"] = [str(100 + i), 0]

    use_explicit_latent = mode == "t2i" or (width is not None and height is not None)
    latent_ref = ["65", 0] if use_explicit_latent else ["64", 2]

    g = {
        "46": {
            "class_type": "UNETLoader",
            "inputs": {"unet_name": unet, "weight_dtype": "default"},
        },
        "47": {
            "class_type": "ViggleTurboLora",
            "inputs": {
                "model": ["46", 0],
                "lora_name": lora,
                "strength": lora_strength,  # NOTE: key is "strength", NOT "strength_model"!
            },
        },
        "48": {
            "class_type": "QwenImage21Cache",
            "inputs": {"model": ["47", 0], "device": "auto", "dtype": "default"},
        },
        "49": {
            "class_type": "CLIPLoader",
            "inputs": {"clip_name": clip, "type": "qwen_image", "device": "default"},
        },
        "50": {
            "class_type": "VAELoader",
            "inputs": {"vae_name": vae},
        },
        "64": {
            "class_type": "TextEncodeQwenImage21",
            "inputs": {
                "clip": ["49", 0],
                "vae": ["50", 0],
                "prompt": prompt_text,
                "negative_prompt": "",
                "resolution": resolution,
                **images_input,
            },
        },
        "2": {
            "class_type": "BasicGuider",
            "inputs": {"model": ["48", 0], "conditioning": ["64", 0]},
        },
        "5": {
            "class_type": "KSamplerSelect",
            "inputs": {"sampler_name": "euler"},
        },
        "67": {
            "class_type": "RandomNoise",
            "inputs": {"noise_seed": seed},
        },
        "6": {
            "class_type": "ViggleTurboSigmas",
            "inputs": {"latent": latent_ref, "nodes": sigmas},
        },
        "1": {
            "class_type": "SamplerCustomAdvanced",
            "inputs": {
                "noise": ["67", 0],
                "guider": ["2", 0],
                "sampler": ["5", 0],
                "sigmas": ["6", 0],
                "latent_image": latent_ref,
            },
        },
        "3": {
            "class_type": "VAEDecode",
            "inputs": {"samples": ["1", 0], "vae": ["50", 0]},
        },
        "4": {
            "class_type": "SaveImage",
            "inputs": {"images": ["3", 0], "filename_prefix": prefix},
        },
    }
    for i, nm in enumerate(img_names, start=1):
        g[str(100 + i)] = {"class_type": "LoadImage", "inputs": {"image": nm}}
    if use_explicit_latent:
        w = width or 768
        h = height or 768
        if w % 16 != 0 or h % 16 != 0:
            raise ValueError(f"Width/height must be multiples of 16 (got {w}x{h})")
        g["65"] = {
            "class_type": "EmptyLatentImage",
            "inputs": {"width": w, "height": h, "batch_size": 1},
        }
    return g


def run_job(graph: dict, out_path: str, comfy_url: str = DEFAULT_COMFY, timeout_s: int = 300) -> str:
    t0 = time.time()
    base = comfy_url.rstrip("/")
    payload = json.dumps({"prompt": graph}).encode("utf-8")
    req = urllib.request.Request(
        f"{base}/prompt",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        resp = json.loads(urllib.request.urlopen(req, timeout=30).read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"ComfyUI HTTP {e.code}: {e.read().decode('utf-8', errors='ignore')}")
    pid = resp["prompt_id"]
    print(f"[comfy] queued prompt_id={pid}")
    while time.time() - t0 < timeout_s:
        time.sleep(2.0)
        hist = json.loads(urllib.request.urlopen(f"{base}/history/{pid}", timeout=15).read())
        if pid in hist:
            entry = hist[pid]
            status = entry.get("status", {})
            if status.get("status_str") == "error":
                raise RuntimeError(f"ComfyUI error: {json.dumps(status)[:800]}")
            for node_out in entry.get("outputs", {}).values():
                imgs = node_out.get("images", [])
                if imgs:
                    info = imgs[0]
                    qs = urllib.parse.urlencode({
                        "filename": info["filename"],
                        "subfolder": info.get("subfolder", ""),
                        "type": info.get("type", "output"),
                    })
                    raw = urllib.request.urlopen(f"{base}/view?{qs}", timeout=30).read()
                    parent = os.path.dirname(os.path.abspath(out_path))
                    if parent:
                        os.makedirs(parent, exist_ok=True)
                    with open(out_path, "wb") as f:
                        f.write(raw)
                    print(f"[comfy] DONE in {time.time() - t0:.1f}s -> {out_path} ({len(raw)//1024} KB)")
                    return out_path
    raise TimeoutError(f"ComfyUI job {pid} timed out after {timeout_s}s")


def main():
    p = argparse.ArgumentParser(description="Generic ComfyUI Qwen-Image-2.1 Viggle Turbo client")
    p.add_argument("mode", choices=["t2i", "edit"])
    p.add_argument("--prompt", required=True)
    p.add_argument("--images", nargs="*", default=[], help="Input image paths (edit mode: image_1, image_2, ...)")
    p.add_argument("--bg", default="#FFFFFF", help="Background color used when flattening RGBA inputs")
    p.add_argument("--width", type=int, default=768)
    p.add_argument("--height", type=int, default=768)
    p.add_argument("--match-image-size", action="store_true", help="Let TextEncodeQwenImage21 infer latent size from image_1")
    p.add_argument("--resolution", type=int, default=768)
    p.add_argument("--steps9", action="store_true", help="Use 9-step ViggleTurbo sigma schedule instead of 6-step")
    p.add_argument("--sigmas", default=None)
    p.add_argument("--seed", type=int, default=None)
    p.add_argument("--comfy-url", default=DEFAULT_COMFY)
    p.add_argument("--unet", default=DEFAULT_UNET)
    p.add_argument("--lora", default=DEFAULT_LORA)
    p.add_argument("--lora-strength", type=float, default=1.0)
    p.add_argument("--clip", default=DEFAULT_CLIP)
    p.add_argument("--vae", default=DEFAULT_VAE)
    p.add_argument("--prefix", default="assets/gen")
    p.add_argument("--timeout", type=int, default=300)
    p.add_argument("--out", required=True)
    args = p.parse_args()

    bg = parse_hex_color(args.bg)
    img_names: List[str] = []
    if args.mode == "edit":
        if not args.images:
            raise SystemExit("edit mode requires at least one image via --images")
        with tempfile.TemporaryDirectory() as tmp:
            for idx, path in enumerate(args.images, start=1):
                flat = flatten_if_rgba(path, bg, tmp)
                remote_name = upload_image(flat, args.comfy_url, f"qwen_in_{idx}_{os.path.basename(path)}")
                img_names.append(remote_name)

    sigmas = args.sigmas or (DEFAULT_SIGMAS_9 if args.steps9 else DEFAULT_SIGMAS_6)
    w = None if (args.mode == "edit" and args.match_image_size) else args.width
    h = None if (args.mode == "edit" and args.match_image_size) else args.height

    graph = build_graph(
        mode=args.mode,
        prompt_text=args.prompt,
        img_names=img_names,
        width=w,
        height=h,
        seed=args.seed,
        resolution=args.resolution,
        sigmas=sigmas,
        unet=args.unet,
        lora=args.lora,
        lora_strength=args.lora_strength,
        clip=args.clip,
        vae=args.vae,
        prefix=args.prefix,
    )
    run_job(graph, args.out, comfy_url=args.comfy_url, timeout_s=args.timeout)


if __name__ == "__main__":
    main()
