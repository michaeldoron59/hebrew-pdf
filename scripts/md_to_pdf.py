#!/usr/bin/env python3
"""Convert Markdown (or HTML) to a Hebrew-RTL PDF using Playwright/Chromium.

Usage:
    md_to_pdf.py INPUT.md OUTPUT.pdf [--title TITLE] [--css EXTRA.css]
    md_to_pdf.py --html INPUT.html OUTPUT.pdf
    md_to_pdf.py - OUTPUT.pdf < input.md     # stdin

The stylesheet at ../assets/hebrew.css is always applied. Pass --css to append
an additional sheet on top of it.
"""
from __future__ import annotations

import argparse
import asyncio
import importlib
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CSS = SKILL_DIR / "assets" / "hebrew.css"


def ensure_dependency(module: str, pip_name: str | None = None) -> None:
    try:
        importlib.import_module(module)
    except ImportError:
        pkg = pip_name or module
        print(f"Installing {pkg}...", file=sys.stderr)
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--quiet", pkg])


def ensure_chromium() -> None:
    """Install the Playwright Chromium browser if missing."""
    from playwright._impl._driver import compute_driver_executable, get_driver_env

    try:
        driver = compute_driver_executable()
        env = get_driver_env()
        result = subprocess.run(
            [*driver, "install", "chromium"],
            env=env,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0 and "already installed" not in (result.stderr or ""):
            print(result.stdout, file=sys.stderr)
            print(result.stderr, file=sys.stderr)
    except Exception as exc:
        print(f"Warning: could not auto-install chromium: {exc}", file=sys.stderr)
        print("Run: python3 -m playwright install chromium", file=sys.stderr)


def md_to_html(markdown_text: str) -> str:
    import markdown as md

    return md.markdown(
        markdown_text,
        extensions=["extra", "tables", "fenced_code", "sane_lists", "toc"],
        output_format="html5",
    )


def wrap_html(body_html: str, title: str, css_blocks: list[str]) -> str:
    style = "\n".join(f"<style>\n{block}\n</style>" for block in css_blocks)
    return f"""<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<title>{title}</title>
{style}
</head>
<body>
{body_html}
</body>
</html>
"""


async def html_to_pdf(html: str, output: Path) -> None:
    from playwright.async_api import async_playwright

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        try:
            page = await browser.new_page()
            await page.set_content(html, wait_until="networkidle")
            await page.pdf(
                path=str(output),
                format="A4",
                margin={"top": "20mm", "right": "20mm", "bottom": "20mm", "left": "20mm"},
                print_background=True,
                prefer_css_page_size=True,
            )
        finally:
            await browser.close()


def read_input(arg: str, is_html: bool) -> str:
    if arg == "-":
        return sys.stdin.read()
    return Path(arg).read_text(encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Hebrew RTL Markdown/HTML → PDF")
    parser.add_argument("input", help="Input file path, or '-' for stdin")
    parser.add_argument("output", help="Output PDF path")
    parser.add_argument("--html", action="store_true", help="Treat input as HTML, not Markdown")
    parser.add_argument("--title", default="מסמך", help="Document title (default: מסמך)")
    parser.add_argument("--css", action="append", default=[], help="Extra CSS file(s) to append")
    args = parser.parse_args()

    ensure_dependency("markdown")
    ensure_dependency("playwright")
    ensure_chromium()

    raw = read_input(args.input, args.html)
    body_html = raw if args.html else md_to_html(raw)

    css_blocks = [DEFAULT_CSS.read_text(encoding="utf-8")]
    for extra in args.css:
        css_blocks.append(Path(extra).read_text(encoding="utf-8"))

    html = wrap_html(body_html, args.title, css_blocks)

    out = Path(args.output).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    asyncio.run(html_to_pdf(html, out))
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
