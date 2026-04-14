---
name: hebrew-pdf
description: Use this skill whenever the user wants to generate, render, or export a PDF that contains Hebrew (or other right-to-left) content — especially from Markdown or HTML, and especially when the output should look like the dorpascal.com/hebrew-markdown reference layout (RTL, system font stack, blue accent, light-grey code/blockquote backgrounds, h1/h2 with bottom border). Triggers include "PDF בעברית", "מארקדאון לעברית PDF", "Hebrew PDF", "RTL PDF", "convert markdown to Hebrew PDF", "תייצא לעברית PDF", or any request that combines Hebrew text with PDF output. Also use when fixing broken RTL layout in an existing HTML→PDF pipeline (mirrored punctuation, wrong list-bullet side, code blocks rendering RTL, etc.).
---

# Hebrew (RTL) Markdown → PDF

This skill produces PDFs whose layout matches the [Hebrew Markdown reference page](https://dorpascal.com/hebrew-markdown/): RTL body, LTR code blocks, blockquote border on the right, headings underlined, blue links, and a clean A4 page.

## When to use

- User provides Markdown (a string, a `.md` file, or pasted in chat) and wants a PDF.
- User provides HTML and wants a PDF with proper Hebrew/RTL handling.
- User shows a broken Hebrew PDF (mirrored bullets, code reversed, etc.) and wants it fixed.

## Quick start

```bash
# Markdown → PDF
python3 ~/.claude/skills/hebrew-pdf/scripts/md_to_pdf.py input.md output.pdf

# HTML → PDF
python3 ~/.claude/skills/hebrew-pdf/scripts/md_to_pdf.py --html input.html output.pdf

# From stdin
echo "# שלום עולם" | python3 ~/.claude/skills/hebrew-pdf/scripts/md_to_pdf.py - output.pdf

# Override title (used in <title> and PDF metadata)
python3 ~/.claude/skills/hebrew-pdf/scripts/md_to_pdf.py input.md output.pdf --title "המסמך שלי"
```

The script auto-installs missing dependencies (`markdown`, `playwright`, `playwright install chromium`) on first run. First run takes ~1 minute; subsequent runs are fast.

## Architecture

1. **Markdown → HTML**: `markdown` (Python) with `extra`, `tables`, `fenced_code`, `codehilite` extensions.
2. **HTML wrapping**: inject `<html lang="he" dir="rtl">`, `<meta charset="utf-8">`, and the bundled stylesheet (`assets/hebrew.css`).
3. **HTML → PDF**: headless Chromium via Playwright. Chromium handles BiDi, font fallback, and Hebrew shaping correctly out of the box — this is the only reliable engine for mixed Hebrew/Latin/code content.

WeasyPrint is **not** used here: its BiDi support is acceptable but its Hebrew font fallback is fragile and code-block direction handling needs manual tuning. If the user explicitly asks for WeasyPrint, see `references/weasyprint_fallback.md`.

## What the layout gives you

- `dir="rtl"` on `<html>` + `text-align: right` on body → Hebrew flows naturally.
- Lists indent on the **right** (`padding-right: 1.5em`, no `padding-left`).
- Blockquotes have a **right-side** blue border (`border-right: 4px solid #0070f3`).
- `<pre>` and `<code>` are forced **LTR** so code, URLs, and English identifiers render correctly inside an RTL document.
- Headings (h1, h2) get a bottom border for visual separation.
- A4 page with 20mm margins, suitable for printing.
- Font stack: `'Inter', 'Noto Sans Hebrew', 'David', Arial, sans-serif` — Chromium picks the first installed font that has the glyph, so Hebrew chars fall back to Noto/David/Arial automatically without breaking Latin text.

## Customising the look

- **Change colours/spacing**: edit `assets/hebrew.css`. The script reads it at runtime — no rebuild.
- **Embed a custom font**: drop the `.ttf`/`.woff2` into `assets/fonts/` and add an `@font-face` rule at the top of `hebrew.css`. Chromium will use it.
- **Change page size/margins**: edit the `@page` block in `hebrew.css` (e.g. `size: Letter` or `margin: 15mm`).
- **Pass extra CSS one-off**: `--css extra.css` flag on the script appends a stylesheet after the default one.

## Common pitfalls (and how the skill avoids them)

| Symptom | Cause | Fix already in skill |
|---|---|---|
| Code block reads right-to-left | `<pre>` inherits `dir="rtl"` | `pre, code { direction: ltr; text-align: left; }` |
| Bullets appear on the wrong (left) side | Default `padding-left` | `ul, ol { padding-right: 1.5em; padding-left: 0; }` |
| `(parentheses)` flipped | Browser BiDi treats them as neutral | Wrap LTR runs (URLs, code) in `<span dir="ltr">` or use `<code>` |
| Hebrew renders as boxes | No Hebrew font installed | Font stack includes `Noto Sans Hebrew` and `David`; macOS has Arial Hebrew fallback |
| Mixed Hebrew + numbers look jumbled | `unicode-bidi: isolate` missing | Applied to inline `<code>` |

## When the user asks for something this skill doesn't cover

- **Form-fillable PDF**: use a different tool — this is a static layout pipeline.
- **Editing an existing PDF**: this skill only generates from Markdown/HTML. Use `pypdf` or the general PDF skill.
- **PDF → Hebrew text extraction**: out of scope; use `pdftotext` or `pypdf`.
- **Word/.docx output**: use the `docx` skill instead; this is PDF-only.

## Files in this skill

- `SKILL.md` — this file.
- `scripts/md_to_pdf.py` — the converter (Markdown/HTML → PDF via Playwright).
- `assets/hebrew.css` — the stylesheet replicating the dorpascal.com layout.
- `references/rtl_notes.md` — deeper notes on BiDi, font fallback, and per-element direction overrides. Read this only when the basic pipeline produces wrong output.
- `references/weasyprint_fallback.md` — alternate WeasyPrint-based pipeline if Playwright isn't available.
