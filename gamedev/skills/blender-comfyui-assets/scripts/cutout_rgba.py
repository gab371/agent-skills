"""
Surgical RGBA cutout tool (pure Pillow, zero numpy required).
Never blindly removes enclosed white pockets (protects metallic speculars, eye whites, white seams).

Modes:
  - white : border-connected flood-fill on near-white background + optional explicit --hole x,y seeds
  - green : chroma green (#00D048) background removal + despill (ideal for white/pale subjects!)

Features:
  - --union    : shares one tight union bounding box across all inputs (zero jitter between states!)
  - --pad N    : extra breathing margin in pixels around bbox
  - --qa-sheet : saves a side-by-side contact sheet on #FF00FF magenta, dark slate, and warm cream
"""
import argparse
import os
from collections import deque
from typing import List, Optional, Tuple
from PIL import Image


def is_bg_white(r: int, g: int, b: int, lo: int, sat: int) -> bool:
    return min(r, g, b) >= lo and (max(r, g, b) - min(r, g, b)) <= sat


def flood_fill_white(im: Image.Image, seeds: List[Tuple[int, int]], lo: int = 240, sat: int = 18) -> Image.Image:
    rgba = im.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()
    visited = bytearray(w * h)
    q = deque()

    def push(x: int, y: int):
        if 0 <= x < w and 0 <= y < h:
            idx = y * w + x
            if not visited[idx]:
                r, g, b, _ = px[x, y]
                if is_bg_white(r, g, b, lo, sat):
                    visited[idx] = 1
                    q.append((x, y))

    for x in range(w):
        push(x, 0)
        push(x, h - 1)
    for y in range(h):
        push(0, y)
        push(w - 1, y)
    for sx, sy in seeds:
        push(sx, sy)

    while q:
        x, y = q.popleft()
        push(x + 1, y)
        push(x - 1, y)
        push(x, y + 1)
        push(x, y - 1)

    # Set background alpha=0 + subtle 1px anti-aliased de-fringe on border pixels
    for y in range(h):
        row = y * w
        for x in range(w):
            if visited[row + x]:
                r, g, b, _ = px[x, y]
                px[x, y] = (r, g, b, 0)

    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if visited[y * w + x]:
                continue
            r, g, b, a = px[x, y]
            touches_bg = (
                visited[y * w + (x - 1)]
                or visited[y * w + (x + 1)]
                or visited[(y - 1) * w + x]
                or visited[(y + 1) * w + x]
            )
            if touches_bg and min(r, g, b) >= lo - 28 and (max(r, g, b) - min(r, g, b)) <= sat + 16:
                lum = (r + g + b) / 3.0
                new_a = int(max(0, min(255, (252 - lum) / max(1, 252 - (lo - 38)) * 255)))
                px[x, y] = (max(0, r - 18), max(0, g - 18), max(0, b - 18), min(a, new_a))

    return rgba


def key_chroma_green(im: Image.Image, green_min: int = 110, dominance: int = 32) -> Image.Image:
    rgba = im.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()
    for y in range(h):
        for x in range(w):
            r, g, b, _ = px[x, y]
            rb_max = max(r, b)
            diff = g - rb_max
            if g >= green_min and diff >= dominance:
                # Smooth ramp for anti-aliased edges
                if diff >= dominance + 45:
                    px[x, y] = (r, g, b, 0)
                else:
                    t = (diff - dominance) / 45.0
                    a = int(max(0, min(255, (1.0 - t) * 255)))
                    new_g = min(g, rb_max + 4)
                    px[x, y] = (r, new_g, b, a)
            elif diff > 8:
                # Gentle despill on edge pixels reflecting green
                px[x, y] = (r, min(g, rb_max + 8), b, 255)
    return rgba


def alpha_bbox(im: Image.Image, min_alpha: int = 12) -> Optional[Tuple[int, int, int, int]]:
    mask = im.split()[3].point(lambda a: 255 if a >= min_alpha else 0)
    return mask.getbbox()


def make_qa_sheet(images: List[Image.Image], labels: List[str], out_path: str):
    if not images:
        return
    cell_w, cell_h = 280, 280
    bgs = [(255, 0, 255, 255), (30, 36, 48, 255), (246, 236, 218, 255)]  # magenta, dark, cream
    sheet = Image.new("RGBA", (cell_w * len(images), cell_h * len(bgs)), (255, 255, 255, 255))
    for row, bg in enumerate(bgs):
        for col, im in enumerate(images):
            tile = Image.new("RGBA", (cell_w, cell_h), bg)
            scale = min((cell_w - 24) / im.width, (cell_h - 24) / im.height)
            nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
            rs = im.resize((nw, nh), Image.Resampling.LANCZOS)
            tile.alpha_composite(rs, ((cell_w - nw) // 2, (cell_h - nh) // 2))
            sheet.paste(tile, (col * cell_w, row * cell_h))
    parent = os.path.dirname(os.path.abspath(out_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    sheet.convert("RGB").save(out_path)
    print(f"[cutout] QA sheet saved -> {out_path} ({', '.join(labels)})")


def main():
    p = argparse.ArgumentParser(description="Surgical RGBA cutout + union bbox + QA contact sheet")
    p.add_argument("inputs", nargs="+")
    p.add_argument("--mode", choices=["white", "green"], default="white")
    p.add_argument("--white-lo", type=int, default=240)
    p.add_argument("--white-sat", type=int, default=18)
    p.add_argument("--hole", action="append", default=[], help="Explicit normalized hole seed x,y (e.g. 0.675,0.375)")
    p.add_argument("--union", action="store_true", help="Crop all outputs with the shared union bounding box")
    p.add_argument("--pad", type=int, default=6)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--qa-sheet", default=None)
    args = p.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    cut_imgs: List[Image.Image] = []
    names: List[str] = []

    for path in args.inputs:
        im = Image.open(path)
        w, h = im.size
        if args.mode == "white":
            seeds = []
            for hstr in args.hole:
                xs, ys = hstr.split(",")
                seeds.append((int(float(xs) * w), int(float(ys) * h)))
            res = flood_fill_white(im, seeds, lo=args.white_lo, sat=args.white_sat)
        else:
            res = key_chroma_green(im)
        cut_imgs.append(res)
        names.append(os.path.splitext(os.path.basename(path))[0] + ".png")

    bboxes = [alpha_bbox(im) for im in cut_imgs]
    valid = [b for b in bboxes if b is not None]
    if valid:
        if args.union:
            ux0 = max(0, min(b[0] for b in valid) - args.pad)
            uy0 = max(0, min(b[1] for b in valid) - args.pad)
            ux1 = min(cut_imgs[0].width, max(b[2] for b in valid) + args.pad)
            uy1 = min(cut_imgs[0].height, max(b[3] for b in valid) + args.pad)
            cut_imgs = [im.crop((ux0, uy0, ux1, uy1)) for im in cut_imgs]
            print(f"[cutout] union bbox: ({ux0},{uy0})-({ux1},{uy1}) -> {ux1 - ux0}x{uy1 - uy0}")
        else:
            cropped = []
            for im, b in zip(cut_imgs, bboxes):
                if b is None:
                    cropped.append(im)
                else:
                    x0 = max(0, b[0] - args.pad)
                    y0 = max(0, b[1] - args.pad)
                    x1 = min(im.width, b[2] + args.pad)
                    y1 = min(im.height, b[3] + args.pad)
                    cropped.append(im.crop((x0, y0, x1, y1)))
            cut_imgs = cropped

    for im, nm in zip(cut_imgs, names):
        dst = os.path.join(args.out_dir, nm)
        im.save(dst)
        print(f"[cutout] saved {dst} ({im.size[0]}x{im.size[1]})")

    if args.qa_sheet:
        make_qa_sheet(cut_imgs, names, args.qa_sheet)


if __name__ == "__main__":
    main()
