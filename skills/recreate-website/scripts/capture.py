#!/usr/bin/env python3
"""Look at a public web page like a visitor would and measure its design.

    python capture.py https://example.com --out capture

Writes one screenshot per screen size and design.json. Needs: pip install playwright, and Chrome or `playwright install chromium`.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path
from urllib.parse import urlparse

SIZES = {"desktop": (1440, 900), "tablet": (820, 1180), "phone": (390, 844)}
MAX_HEIGHT = 12_000   # endless pages would make endless screenshots
EXTRACT = (Path(__file__).parent / "extract.js").read_text(encoding="utf-8")


def launch(p):
    """Use the installed Chrome when Playwright's own browser is missing."""
    # the sandbox can't start as root (containers), so it is only switched off there
    args = ["--no-sandbox"] if hasattr(os, "geteuid") and os.geteuid() == 0 else []
    try:
        return p.chromium.launch(args=args)
    except Exception as first:
        for name in ("google-chrome", "chromium", "chromium-browser", "chrome"):
            if path := shutil.which(name):
                return p.chromium.launch(executable_path=path, args=args)
        raise SystemExit("No browser found. Run: python -m playwright install chromium") from first


def settle(page, limit_ms: int = 6000) -> None:
    """Apps draw the page with JavaScript, often after loading. Wait until the text stops changing."""
    last, same, waited = None, 0, 0
    while waited < limit_ms and same < 3:
        page.wait_for_timeout(300)
        waited += 300
        now = page.evaluate("[document.documentElement.scrollHeight, (document.body?.innerText || '').length]")
        same = same + 1 if now == last and now[1] > 0 else 0
        last = now


def open_page(browser, url: str, size: tuple[int, int]):
    page = browser.new_page(viewport={"width": size[0], "height": size[1]}, reduced_motion="reduce")
    page.set_default_timeout(30_000)
    try:
        answer = page.goto(url, wait_until="domcontentloaded")
    except Exception as e:
        raise SystemExit(f"Stopped: could not open {url} ({str(e).splitlines()[0]}). Check the address, or use references/without-shell.md.") from e
    try:
        page.wait_for_load_state("networkidle", timeout=8000)
    except Exception:
        print("  the page keeps loading things, going on without waiting", file=sys.stderr)
    settle(page)
    # scroll down slowly, so pictures that load late are there, then go back up
    page.evaluate("""async max => { for (let y = 0; y < Math.min(document.documentElement.scrollHeight, max); y += 600) {
        scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); } scrollTo(0, 0); await document.fonts.ready; }""", MAX_HEIGHT)
    page.wait_for_timeout(400)
    return page, answer


def shoot(page, path: Path, width: int) -> None:
    # cut off sideways overflow, so every picture has the width of the screen
    height = min(page.evaluate("document.documentElement.scrollHeight"), MAX_HEIGHT)
    page.screenshot(path=str(path), full_page=True, clip={"x": 0, "y": 0, "width": width, "height": height})


def blocked(status: int | None, title: str, words: int, pictures: int = 1) -> str | None:
    if status and status >= 400:
        return f"the site answered with error {status}"
    if words < 60 and any(w in title.lower() for w in ("just a moment", "attention required", "access denied", "verify")):
        return "the site is showing a bot check"
    if words == 0 and pictures == 0:
        return "the page stayed empty"
    return None


def capture(url: str, out: Path) -> dict:
    from playwright.sync_api import sync_playwright
    if urlparse(url).scheme not in ("http", "https"):
        raise SystemExit("The address must start with http:// or https://")
    out.mkdir(parents=True, exist_ok=True)
    result: dict = {"url": url, "screens": {}}
    with sync_playwright() as p:
        browser = launch(p)
        try:
            for name, size in SIZES.items():
                print("looking at", name, file=sys.stderr)
                page, answer = open_page(browser, url, size)
                data = page.evaluate(EXTRACT)
                words, pictures = page.evaluate("[document.body.innerText.split(/\\s+/).filter(Boolean).length, document.querySelectorAll('img,svg,canvas,video').length]")
                if why := blocked(answer.status if answer else None, data["title"], words, pictures):
                    raise SystemExit(f"Stopped: {why}. Do not try to get around it. Ask the user for screenshots.")
                result["final_url"] = page.url
                shoot(page, out / f"{name}.png", size[0])
                result["screens"][name] = data
                page.close()
        finally:
            browser.close()
    result["sensitive_forms"] = sorted({s for d in result["screens"].values() for s in d["sensitive_forms"]})
    (out / "design.json").write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    return result


def summary(r: dict) -> str:
    d = r["screens"]["desktop"]
    pick = lambda xs, n: ", ".join(x["value"] for x in xs[:n]) or "none"
    widest = max((s["content"]["width"] for s in d["sections"] if s["content"]), default="unknown")
    lines = [f"{d['title']} ({r['final_url']})", f"backgrounds: {pick(d['colors']['backgrounds'], 6)}", f"text: {pick(d['colors']['text'], 5)}",
             f"fonts: {pick(d['fonts'], 3)}", f"content width: {widest} px",
             f"breakpoints: {', '.join(d['breakpoints']) or 'none found'}", "sections, top to bottom:"]
    lines += [f"  y={s['box']['y']:<6} h={s['box']['h']:<5} {s['tag']:<8} {s['columns']} col  bg {s['background'] or '-'}  {' / '.join(h['text'] for h in s['headings'][:2])}" for s in d["sections"]]
    if r["sensitive_forms"]:
        lines.append(f"STOP AND READ references/rights.md: this page asks for {', '.join(r['sensitive_forms'])}.")
    return "\n".join(lines)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--out", type=Path, default=Path("capture"))
    a = ap.parse_args()
    print(summary(capture(a.url, a.out)))
