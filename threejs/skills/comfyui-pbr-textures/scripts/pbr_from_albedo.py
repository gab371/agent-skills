"""Derive calibrated PBR texture maps (Normal, Roughness, AO, Metallic, ORM, Alpha) from an Albedo image.

Works offline with Pillow + NumPy. Calibrated with Zero-Oil matte roughness ranges
so stone, wood, terracotta, plaster, fabric, and foliage never look like shiny plastic.

Usage:
  python pbr_from_albedo.py input.png --preset stone --make-seamless --size 1024 --out out/cobble
  python pbr_from_albedo.py raw_dir/ --preset wood --make-seamless --out out/
  python pbr_from_albedo.py branch.png --preset foliage --alpha-from-black --out out/pine_branch
"""
import argparse
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

# (rough_min, rough_max, metallic_val, default_normal_strength)
PRESETS = {
    "stone":      (0.78, 0.94, 0.00, 2.6),
    "terracotta": (0.74, 0.90, 0.00, 2.4),
    "wood":       (0.70, 0.88, 0.00, 2.2),
    "plaster":    (0.82, 0.95, 0.00, 1.8),
    "fabric":     (0.84, 0.96, 0.00, 1.6),
    "foliage":    (0.68, 0.86, 0.00, 1.4),
    "asphalt":    (0.72, 0.90, 0.00, 2.2),
    "ice":        (0.18, 0.55, 0.00, 2.0),
    "paint":      (0.24, 0.44, 0.15, 1.0),
    "metal":      (0.24, 0.46, 0.88, 1.8),
}


def make_seamless_blend(arr: np.ndarray, margin_frac: float = 0.14) -> np.ndarray:
    """Make an RGB float32 [0..1] texture seamlessly tileable via half-offset feathering."""
    h, w, _ = arr.shape
    shifted = np.roll(np.roll(arr, h // 2, axis=0), w // 2, axis=1)

    y = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
    x = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
    # Smooth diamond/box weight = 1 in center of shifted, 0 at edges of shifted
    edge = max(0.05, min(0.45, margin_frac * 2.0))
    wx = np.clip((1.0 - np.abs(x)) / edge, 0.0, 1.0)
    wy = np.clip((1.0 - np.abs(y)) / edge, 0.0, 1.0)
    w_mask = (wx * wy)
    w_mask = w_mask * w_mask * (3.0 - 2.0 * w_mask)  # smoothstep
    w_mask = w_mask[:, :, None]

    # Blend shifted (whose seam is at border) with original (whose seam is at center)
    blended = shifted * w_mask + arr * (1.0 - w_mask)
    return np.clip(blended, 0.0, 1.0)


def compute_sobel_normal(height: np.ndarray, strength: float = 2.4) -> np.ndarray:
    """Compute OpenGL (+Y up) tangent-space normal map from seamless float32 height [0..1]."""
    # Wrap-padded Sobel gradients for 100% seamless normals across tile edges
    tl = np.roll(np.roll(height, 1, axis=0), 1, axis=1)
    t  = np.roll(height, 1, axis=0)
    tr = np.roll(np.roll(height, 1, axis=0), -1, axis=1)
    l  = np.roll(height, 1, axis=1)
    r  = np.roll(height, -1, axis=1)
    bl = np.roll(np.roll(height, -1, axis=0), 1, axis=1)
    b  = np.roll(height, -1, axis=0)
    br = np.roll(np.roll(height, -1, axis=0), -1, axis=1)

    dx = (tr + 2.0 * r + br) - (tl + 2.0 * l + bl)
    dy = (bl + 2.0 * b + br) - (tl + 2.0 * t + tr)

    nx = -dx * strength
    ny = dy * strength  # OpenGL +Y up
    nz = np.ones_like(height)
    inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-8)

    normal = np.stack([nx * inv_len * 0.5 + 0.5, ny * inv_len * 0.5 + 0.5, nz * inv_len * 0.5 + 0.5], axis=-1)
    return np.clip(normal * 255.0, 0, 255).astype(np.uint8)


def compute_ao(height_img: Image.Image, strength: float = 0.65) -> np.ndarray:
    """Estimate crevice AO by comparing local height against blurred macro neighborhood."""
    h = np.asarray(height_img, dtype=np.float32) / 255.0
    blur_s = np.asarray(height_img.filter(ImageFilter.GaussianBlur(radius=3)), dtype=np.float32) / 255.0
    blur_l = np.asarray(height_img.filter(ImageFilter.GaussianBlur(radius=12)), dtype=np.float32) / 255.0
    crevice = np.clip((blur_s - h) * 2.2 + (blur_l - h) * 1.1, 0.0, 1.0)
    ao = np.clip(1.0 - crevice * strength, 0.25, 1.0)
    return (ao * 255.0).astype(np.uint8)


def process_image(
    src_path: Path,
    out_prefix: Path,
    preset: str = "stone",
    size: int = 0,
    make_seamless: bool = False,
    normal_strength: float = None,
    alpha_from_black: bool = False,
    alpha_threshold: int = 24,
) -> dict:
    r_min, r_max, metal_val, def_norm = PRESETS[preset]
    n_strength = def_norm if normal_strength is None else normal_strength

    im = Image.open(src_path).convert("RGB")
    if size and size > 0:
        im = im.resize((size, size), Image.Resampling.LANCZOS)

    arr = np.asarray(im, dtype=np.float32) / 255.0
    if make_seamless and not alpha_from_black:
        arr = make_seamless_blend(arr)

    albedo_u8 = np.clip(arr * 255.0, 0, 255).astype(np.uint8)
    out_prefix.parent.mkdir(parents=True, exist_ok=True)

    # Height proxy from perceptual luminance (darker crevices = deeper)
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    height_u8 = np.clip(lum * 255.0, 0, 255).astype(np.uint8)
    height_img = Image.fromarray(height_u8, mode="L")

    normal_u8 = compute_sobel_normal(lum, strength=n_strength)
    ao_u8 = compute_ao(height_img)

    # Roughness: darker crevices rougher, raised parts slightly smoother within calibrated preset band
    rough_f = r_max - lum * (r_max - r_min)
    rough_u8 = np.clip(rough_f * 255.0, 0, 255).astype(np.uint8)

    # Metallic map
    metal_u8 = np.full_like(rough_u8, int(round(metal_val * 255.0)))

    # ORM packed: R=AO, G=Roughness, B=Metallic
    orm_u8 = np.stack([ao_u8, rough_u8, metal_u8], axis=-1)

    outputs = {}
    if alpha_from_black:
        max_ch = albedo_u8.max(axis=-1).astype(np.float32)
        alpha = np.clip((max_ch - alpha_threshold) / max(1.0, 48.0 - alpha_threshold), 0.0, 1.0)
        alpha_u8 = (alpha * 255.0).astype(np.uint8)
        rgba = np.dstack([albedo_u8, alpha_u8])
        albedo_path = Path(f"{out_prefix}_albedo.png")
        alpha_path = Path(f"{out_prefix}_alpha.png")
        Image.fromarray(rgba, mode="RGBA").save(albedo_path)
        Image.fromarray(alpha_u8, mode="L").save(alpha_path)
        outputs["albedo"] = str(albedo_path)
        outputs["alpha"] = str(alpha_path)
    else:
        albedo_path = Path(f"{out_prefix}_albedo.png")
        Image.fromarray(albedo_u8, mode="RGB").save(albedo_path)
        outputs["albedo"] = str(albedo_path)

    for suffix, data, mode in [
        ("normal", normal_u8, "RGB"),
        ("roughness", rough_u8, "L"),
        ("ao", ao_u8, "L"),
        ("metallic", metal_u8, "L"),
        ("orm", orm_u8, "RGB"),
    ]:
        p = Path(f"{out_prefix}_{suffix}.png")
        Image.fromarray(data, mode=mode).save(p)
        outputs[suffix] = str(p)

    return {
        "source": str(src_path),
        "preset": preset,
        "roughnessRange": [r_min, r_max],
        "metallic": metal_val,
        "seamless": bool(make_seamless and not alpha_from_black),
        "files": outputs,
    }


def main():
    parser = argparse.ArgumentParser(description="Generate calibrated PBR maps from Albedo images.")
    parser.add_argument("input", type=Path, help="Input Albedo image or directory of images")
    parser.add_argument("--preset", choices=sorted(PRESETS.keys()), default="stone")
    parser.add_argument("--size", type=int, default=0, help="Optional resize (e.g. 1024)")
    parser.add_argument("--make-seamless", action="store_true", help="Blend edges for seamless tiling")
    parser.add_argument("--normal-strength", type=float, default=None)
    parser.add_argument("--alpha-from-black", action="store_true", help="Extract alpha mask from #000000 background")
    parser.add_argument("--out", type=Path, required=True, help="Output file prefix (single) or output dir (batch)")
    args = parser.parse_args()

    results = []
    if args.input.is_dir():
        args.out.mkdir(parents=True, exist_ok=True)
        for img in sorted(args.input.iterdir()):
            if img.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
                res = process_image(
                    img, args.out / img.stem, args.preset, args.size,
                    args.make_seamless, args.normal_strength, args.alpha_from_black,
                )
                results.append(res)
                print(f"[ok] {img.name} -> {args.out / img.stem}_*.png")
    else:
        res = process_image(
            args.input, args.out, args.preset, args.size,
            args.make_seamless, args.normal_strength, args.alpha_from_black,
        )
        results.append(res)
        print(f"[ok] {args.input.name} -> {args.out}_*.png")

    manifest_path = (args.out / "pbr_manifest.json") if args.input.is_dir() else Path(f"{args.out}_pbr.json")
    manifest_path.write_text(json.dumps(results, indent=2) + "\n")
    print(f"Manifest written: {manifest_path}")


if __name__ == "__main__":
    main()
