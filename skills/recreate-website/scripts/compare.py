#!/usr/bin/env python3
"""Compare the new page with the capture and make side-by-side pictures.

    python compare.py capture site/index.html --out compare

Needs: pip install playwright pillow numpy
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from capture import EXTRACT, SIZES, launch, open_page, shoot
from PIL import Image


def match_map(a: Image.Image, b: Image.Image, width: int = 180) -> np.ndarray:
    """One value from 0 to 1 per small block. Both pictures are made tiny first, so this checks the layout and not the words or photos."""
    def small(im: Image.Image, h: int) -> np.ndarray:
        s = im.convert("L").resize((width, max(8, round(im.height * width / im.width))), Image.Resampling.BOX)
        out = np.full((h, width), 128.0)     # a missing part counts as grey, so a too short page loses points
        out[: s.height] = np.asarray(s, float)
        return out
    h = max(8, *(round(i.height * width / i.width) for i in (a, b)))
    x, y = small(a, h), small(b, h)
    k = 8
    rows = h // k
    x, y = (v[: rows * k, : width // k * k].reshape(h // k, k, -1, k).swapaxes(1, 2).reshape(-1, k * k) for v in (x, y))
    mx, my = x.mean(1), y.mean(1)
    cov = ((x - mx[:, None]) * (y - my[:, None])).mean(1)
    s = (2 * mx * my + 6.5) * (2 * cov + 58.5) / ((mx**2 + my**2 + 6.5) * (x.var(1) + y.var(1) + 58.5))
    return np.clip(s, 0, 1).reshape(rows, -1)


def similarity(a: Image.Image, b: Image.Image) -> float:
    return float(match_map(a, b).mean())


def different_areas(a: Image.Image, b: Image.Image, sections: list[dict], most: int = 3, limit: float = 0.85, band: int = 240) -> list[dict]:
    """Where the pages are different, from top to bottom. One section with the wrong height moves everything below it,
    so what counts is the section where a bad area STARTS."""
    rows = match_map(a, b).mean(1)
    px = a.width * 8 / 180                       # real height of one row of blocks
    step = max(1, round(band / px))
    bands = [[i, min(i + step, len(rows)), rows[i:i + step].mean()] for i in range(0, len(rows), step)]
    groups: list[list] = []
    for start, end, score in bands:
        if score >= limit:
            continue
        if groups and groups[-1][1] == start:    # bad areas next to each other are one problem
            groups[-1][1] = end
        else:
            groups.append([start, end])
    out = []
    for start, end in groups:
        top, bottom = round(start * px), round(end * px)
        inside = lambda s: min(bottom, s["box"]["y"] + s["box"]["h"]) - max(top, s["box"]["y"])
        # a band can touch the end of the section before, so ask for a real part of it
        first = next((s for s in sections if inside(s) >= min(120, s["box"]["h"] / 2)), None)
        name = " ".join([first["tag"], *(repr(h["text"][:60]) for h in first["headings"][:1])]) if first else "after the end of the old page"
        out.append({"from_y": top, "to_y": bottom, "match": round(float(rows[start:end].mean()), 3), "starts_in": name})
    return out[:most]


def side_by_side(a: Image.Image, b: Image.Image, path: Path) -> None:
    h = min(max(a.height, b.height), 6000)
    out = Image.new("RGB", (a.width + b.width + 24, h), "#ff00aa")   # pink line = the border between old and new
    out.paste(a.convert("RGB"), (0, 0))
    out.paste(b.convert("RGB"), (a.width + 24, 0))
    if out.width > 1600:
        out = out.resize((1600, round(out.height * 1600 / out.width)))
    out.save(path)


def compare(captured: Path, new: str, out: Path) -> dict:
    from playwright.sync_api import sync_playwright
    old = json.loads((captured / "design.json").read_text(encoding="utf-8"))["screens"]
    url = new if new.startswith(("http://", "https://")) else Path(new).resolve().as_uri()
    out.mkdir(parents=True, exist_ok=True)
    report: dict = {}
    with sync_playwright() as p:
        browser = launch(p)
        try:
            for name, size in SIZES.items():
                page, _ = open_page(browser, url, size)
                now = page.evaluate(EXTRACT)
                shoot(page, out / f"new-{name}.png", size[0])
                page.close()
                with Image.open(captured / f"{name}.png") as a, Image.open(out / f"new-{name}.png") as b:
                    side_by_side(a, b, out / f"{name}.png")
                    report[name] = {"layout_match": round(similarity(a, b), 3), "height_old_new": [old[name]["page_height"], now["page_height"]],
                                    "sections_old_new": [len(old[name]["sections"]), len(now["sections"])], "sideways_scroll": now["sideways_scroll"],
                                    "different": different_areas(a, b, old[name]["sections"])}
        finally:
            browser.close()
    (out / "report.json").write_text(json.dumps(report, indent=1))
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("captured", type=Path)
    ap.add_argument("new", help="path to index.html, or http://localhost:3000")
    ap.add_argument("--out", type=Path, default=Path("compare"))
    a = ap.parse_args()
    print(json.dumps(compare(a.captured, a.new, a.out), indent=1))
