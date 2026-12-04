"""Make the paper-page figures: sharp images for the page and vector PDFs to zoom into.

Run: python tools/figures.py   (needs pymupdf and pillow)

Sources are the original LaTeX figure files where they exist (in ~/Downloads), otherwise a crop of
the published PDF kept in tools/.sources/ (not committed). Writes site/img/papers/<slug>/ and
tools/figures.json, which build.py reads.
"""

import json
import pathlib
import statistics

import pymupdf
from PIL import Image, ImageOps

repo = pathlib.Path(__file__).resolve().parent.parent
pub = repo / "tools" / ".sources"
dl = pathlib.Path.home() / "Downloads"
miccai = dl / "MICCAI2026-3792/LatexSourceFile-3792/figs"
iccv = dl / "ICCV2025-Author-Kit"
steam = dl / "Q_Secured__resubmit_/graphics"
out_root = repo / "site" / "img" / "papers"

TEXT_PX = 13      # target size of text inside figures, in CSS pixels
MAX_W = 980       # widest a figure can be shown
DENSITY = 2.5     # image pixels per CSS pixel, so figures stay sharp on high-density screens
ZOOM = 2.2        # the click-to-zoom image is this many times larger than the page image
PT_TO_PX = 1.6    # display scale for cropped figures without readable text (CSS px per printed point)
MIN_PHOTO_W = 640  # narrowest a figure containing scans or photos is shown
MAX_PDF = 2.5e6   # largest original figure file offered as a zoomable PDF


def pdf(path, page=0, rect=None, label=None):
    return {"kind": "pdf", "path": path, "page": page, "rect": rect, "label": label}


def photo(path, label=None):
    return {"kind": "photo", "path": path, "label": label}


def row(*panels, label=None):
    return {"label": label, "panels": list(panels)}


q = iccv / "figs_qualitative"
GALLERY = [("Scenes100", "scenes100_019"), ("EgoPER", "egoper_COFF_PINW006-04-0"), ("HOIST", "hoist_ZmzY3RILf6c_199"),
           ("OV-COCO", "ovcoco_482"), ("RarePlanes", "rareplanes_737")]

FIGURES = {
    "japc": {
        "overview": [row(pdf(miccai / "overview.pdf", label="(a) Few-shot multi-rater pipeline"), pdf(miccai / "JAPC.pdf", label="(b) Inside JAPC")),
                     row(pdf(miccai / "SSL.pdf", label="(c) Pseudo-style generation"))],
        "ct": [row(pdf(miccai / "quali.pdf"))],
        "mri": [row(pdf(miccai / "qualitative2.pdf"))],
    },
    "prompt-adaptation": {
        "arch": [row(pdf(iccv / "figs/arch.pdf", label="(a) GroundingDINO"), pdf(iccv / "figs/arch_enhancer.pdf", label="(b) With the proposed enhancer"))],
        "gallery": [row(*[photo(q / f"{k}_gt.jpg", label=n) for n, k in GALLERY], label="Ground truth"),
                    row(*[photo(q / f"{k}_unadapt.jpg") for n, k in GALLERY], label="Pre-trained GroundingDINO"),
                    row(*[photo(q / f"{k}_unseen.jpg") for n, k in GALLERY], label="With the trained prompt enhancer")],
        "lowdata": [row(*[pdf(iccv / f"figs_supp/gdino_{f}_divides.pdf", label=n) for n, f in (("Scenes100", "scenes100"), ("EgoPER", "egoper"), ("HOIST", "hoist"))]),
                    row(*[pdf(iccv / f"figs_supp/gdino_{f}_divides.pdf", label=n) for n, f in (("OV-COCO", "ovcoco"), ("RarePlanes", "rareplanes"), ("Average", "overall"))])],
        "rank": [row(pdf(pub / "prompt.pdf", 6, (56.0, 441.6, 297.0, 529.1)))],
    },
    "scene-adaptive-detection": {
        "overview": [row(pdf(pub / "moe.pdf", 1, (14.0, 26.5, 383.5, 129.0)))],
        "latency": [row(pdf(pub / "moe.pdf", 8, (43.5, 26.0, 372.0, 137.0)))],
        "ablation": [row(pdf(pub / "moe.pdf", 9, (32.5, 28.0, 363.5, 110.5)))],
    },
    "steam": {
        "results": [row(pdf(steam / "s4.pdf"))],
        "paths": [row(pdf(steam / "paths.pdf"))],
        "locked": [row(pdf(steam / "STEAM.pdf"))],
        "hungarian": [row(pdf(steam / "ha_simple.pdf"))],
        "terrains": [row(*[pdf(steam / f"{f}_crop.pdf", label=n) for n, f in (("Ha Noi", "hanoi"), ("Thai Binh", "thaibinh"), ("Lam Dong", "lamdong"))]),
                     row(*[pdf(steam / f"{f}_crop.pdf", label=n) for n, f in (("Bac Giang", "bacgiang"), ("Son La", "sonla"))])],
    },
    "sparta-gemstone": {
        "deployment": [row(pdf(pub / "sparta.pdf", 17, (101.5, 52.5, 495.0, 443.5)))],
        "flow": [row(pdf(pub / "sparta.pdf", 3, (358.6, 52.5, 506.1, 323.5)))],
        "terrains": [row(pdf(pub / "sparta.pdf", 9, (103.0, 473.6, 493.0, 658.1)))],
        "phase2": [row(pdf(pub / "sparta.pdf", 9, (101.0, 52.5, 495.0, 444.5)))],
    },
    "hsa": {
        "solutions": [row(pdf(pub / "hsa.pdf", 19, (84.5, 52.5, 511.0, 512.0)))],
        "model": [row(pdf(pub / "hsa.pdf", 3, (47.0, 314.0, 279.0, 542.5)))],
        "loop": [row(pdf(pub / "hsa.pdf", 6, (107.0, 52.5, 488.5, 422.5)))],
        "dataset": [row(pdf(pub / "hsa.pdf", 10, (85.0, 52.5, 511.0, 508.0)))],
    },
    "gla-cmfa": {
        "result": [row(pdf(pub / "gla.pdf", 17, (85.5, 53.5, 511.0, 469.5)))],
        "regions": [row(pdf(pub / "gla.pdf", 3, (67.0, 363.0, 258.5, 539.0)))],
        "clusters": [row(pdf(pub / "gla.pdf", 7, (84.5, 53.5, 507.0, 431.0)))],
        "map": [row(pdf(pub / "gla.pdf", 16, (85.5, 53.5, 511.0, 457.0)))],
    },
}


def text_ratio(page, rect):
    """Median text size as a share of the panel width, or None when the panel has no real text."""
    sizes = [s["size"] for b in page.get_text("dict", clip=rect)["blocks"] for line in b.get("lines", [])
             for s in line["spans"] if s["text"].strip()]
    # Upper quartile, so subscripts and tick labels do not make ordinary text look tiny.
    return statistics.quantiles(sizes, n=4)[2] / rect.width if len(sizes) >= 3 else None


def has_photo(page, rect):
    return any(page.get_image_rects(x[0]) and page.get_image_rects(x[0])[0].intersects(rect) for x in page.get_images())


def prepare(panel, slug, stem):
    """Return panel info: aspect ratio, text ratio, and a render function taking a pixel width."""
    if panel["kind"] == "photo":
        im = Image.open(panel["path"]).convert("RGB")

        def render(px, target):
            copy = im.copy()
            copy.thumbnail((px, px * 4))
            copy.save(target, "WEBP", quality=86, method=6)
        return {"aspect": im.width / im.height, "ratio": None, "render": render, "vector": None, "photo": True}

    doc = pymupdf.open(panel["path"])
    page = doc[panel["page"]]
    rect = pymupdf.Rect(panel["rect"]) if panel["rect"] else page.rect
    cropped = panel["rect"] is not None
    # Original figure files are offered as vector PDFs for zooming; crops of published pages are not,
    # because they would carry the whole page's contents.
    vector = None
    if not cropped and pathlib.Path(panel["path"]).stat().st_size <= MAX_PDF:
        vector = f"/img/papers/{slug}/{stem}.pdf"
        (out_root / slug / f"{stem}.pdf").write_bytes(pathlib.Path(panel["path"]).read_bytes())
    photo_like = has_photo(page, rect)
    ratio = text_ratio(page, rect)

    def render(px, target):
        pix = page.get_pixmap(matrix=pymupdf.Matrix(px / rect.width, px / rect.width), clip=rect, alpha=False)
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        bbox = ImageOps.invert(im.convert("L")).point(lambda v: 255 if v > 10 else 0).getbbox()
        if bbox:
            pad = max(4, px // 200)
            im = im.crop((max(bbox[0] - pad, 0), max(bbox[1] - pad, 0), min(bbox[2] + pad, im.width), min(bbox[3] + pad, im.height)))
        if photo_like:
            im.save(target, "WEBP", quality=90, method=6)
        else:
            im.save(target, "WEBP", lossless=True, quality=100, method=6)
            if target.stat().st_size > 350_000:  # shaded 3D plots compress badly without loss
                im.save(target, "WEBP", quality=90, method=6)
        return im.width / im.height
    return {"aspect": rect.width / rect.height, "ratio": ratio, "render": render, "vector": vector, "photo": photo_like,
            "printed": rect.width * PT_TO_PX if cropped and not ratio else None}


def build():
    manifest = {}
    for slug, figures in FIGURES.items():
        folder = out_root / slug
        folder.mkdir(parents=True, exist_ok=True)
        for old in folder.iterdir():
            old.unlink()
        manifest[slug] = {}
        for name, rows in figures.items():
            infos = [[prepare(p, slug, f"{name}-{r}{c}") for c, p in enumerate(rw["panels"])] for r, rw in enumerate(rows)]
            # Width for each row so the text inside reads at about TEXT_PX; rows without text fill the width.
            row_widths = []
            for panels in infos:
                heights = [TEXT_PX / (i["ratio"] * i["aspect"]) for i in panels if i["ratio"]]
                heights += [i["printed"] / i["aspect"] for i in panels if i.get("printed")]
                if not heights:
                    row_widths.append(MAX_W)
                    continue
                h = statistics.median(heights)
                row_widths.append(sum(h * i["aspect"] for i in panels))
            # Figures with scans or photos need room for the image content, not just the labels.
            smallest = MIN_PHOTO_W if any(i["photo"] for panels in infos for i in panels) else 320
            width = round(min(MAX_W, max(smallest, max(row_widths))))
            # A grid of same-shaped panels keeps one panel size, so a shorter last row is not stretched.
            aspects = [i["aspect"] for panels in infos for i in panels]
            grid = len(infos) > 1 and max(aspects) / min(aspects) < 1.15
            widest = max(len(panels) for panels in infos)
            out_rows = []
            for r, (rw, panels) in enumerate(zip(rows, infos)):
                share = len(panels) / widest if grid else 1
                total = sum(i["aspect"] for i in panels) / share
                cells = []
                for c, (p, info) in enumerate(zip(rw["panels"], panels)):
                    px = round(width * info["aspect"] / total * DENSITY)
                    target = folder / f"{name}-{r}{c}.webp"
                    aspect = info["render"](px, target) or info["aspect"]
                    zoom = info["vector"]
                    if not zoom:
                        big = folder / f"{name}-{r}{c}-large.webp"
                        info["render"](min(round(px * ZOOM), 4200), big)
                        zoom = f"/img/papers/{slug}/{big.name}"
                    cells.append({"src": f"/img/papers/{slug}/{target.name}", "aspect": round(aspect, 4),
                                  "label": p["label"], "zoom": zoom})
                out_rows.append({"label": rw["label"], "panels": cells, "share": round(share, 4)})
            manifest[slug][name] = {"width": width, "rows": out_rows}
            size = sum(f.stat().st_size for f in folder.glob(f"{name}-??.webp")) // 1024
            print(f"{slug}/{name}: {width}px wide, {size} KB")
    (repo / "tools" / "figures.json").write_text(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    build()
