"""Build the home-page viewer from the brain MRI panel of the MICCAI paper (one slice, seven raters).

Run once: python tools/hero.py   (needs pymupdf, pillow, numpy). Writes site/img/hero/.
"""

import io
import pathlib

import numpy as np
import pymupdf
from PIL import Image, ImageFilter

repo = pathlib.Path(__file__).resolve().parent.parent
source = pathlib.Path.home() / "Downloads/MICCAI2026-3792/LatexSourceFile-3792/figs/qualitative2.pdf"
out = repo / "site" / "img" / "hero"
out.mkdir(parents=True, exist_ok=True)
SIZE = 720
COLORS = ["#6f8bff", "#ff5f9e", "#2fd0bd", "#b18cff", "#ff8a4c", "#7ddc5a", "#4cc9ff"]

# The first seven embedded images are the same slice with each rater's mask tinted green.
doc = pymupdf.open(source)
panels = []
for ref in doc[0].get_images()[:7]:
    pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.Pixmap(doc, ref[0]))
    panels.append(np.array(Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB"), dtype=float))
masks = [(p[..., 1] - p[..., 0]) > 18 for p in panels]

# Recover the untinted slice: take pixels from a rater who did not mark them,
# and undo the tint (fitted on pixels seen both ways) where all seven did.
gray = np.zeros(masks[0].shape)
seen = np.zeros(masks[0].shape, bool)
for panel, mask in zip(panels, masks):
    take = ~mask & ~seen
    gray[take] = panel[..., 0][take]
    seen |= take
pairs = [(panel[..., 0][mask & seen], gray[mask & seen]) for panel, mask in zip(panels, masks)]
slope, offset = np.polyfit(np.concatenate([a for a, _ in pairs]), np.concatenate([b for _, b in pairs]), 1)
gray[~seen] = np.clip(slope * panels[0][..., 0][~seen] + offset, 0, 255)

# Square crop around the head.
ys, xs = np.nonzero(gray > 12)
cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
half = max(xs.max() - xs.min(), ys.max() - ys.min()) / 2 * 1.08
box = (cx - half, cy - half, cx + half, cy + half)


def enlarge(array):
    return Image.fromarray(array.astype(np.uint8)).transform((SIZE, SIZE), Image.EXTENT, box, Image.BICUBIC)


enlarge(gray).save(out / "scan.webp", quality=92)


def outline(mask, color, width, name):
    big = enlarge(mask * 255.0).filter(ImageFilter.GaussianBlur(1.5)).point(lambda v: 255 if v > 127 else 0)
    edge = np.array(big.filter(ImageFilter.MaxFilter(width))) ^ np.array(big.filter(ImageFilter.MinFilter(width)))
    layer = Image.new("RGBA", (SIZE, SIZE), color)
    layer.putalpha(Image.fromarray(edge).filter(ImageFilter.GaussianBlur(0.6)))
    layer.save(out / f"{name}.webp", lossless=True)


for number, (mask, color) in enumerate(zip(masks, COLORS), 1):
    outline(mask, color, 3, f"rater{number}")
votes = sum(m.astype(int) for m in masks)
outline(votes >= 4, "#f2b134", 7, "majority")

# Disagreement: pixels marked by some raters but not all, brighter where the split is more even.
split = np.minimum(votes, 7 - votes) / 3
alpha = enlarge(np.where(split > 0, 90 + 165 * split, 0))
heat = Image.new("RGBA", (SIZE, SIZE), "#ff3d6e")
heat.putalpha(alpha)
heat.save(out / "disagreement.webp", lossless=True)
print("tint fit", round(slope, 3), round(offset, 1), "| unseen pixels", int((~seen).sum()),
      "| disputed share of marked area", round(float(((votes > 0) & (votes < 7)).sum() / (votes > 0).sum()), 3))
