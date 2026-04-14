# hebrew-pdf

A Claude Code [skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills) that converts Hebrew (or any RTL) Markdown / HTML into a clean A4 PDF, with layout matching the [Hebrew Markdown reference page](https://dorpascal.com/hebrew-markdown/).

## Features

- Right-to-left body, right-aligned text
- Lists with bullets on the right
- Blockquotes with the accent border on the right
- Code blocks forced to LTR (so code, URLs, and identifiers render correctly inside an RTL document)
- Headings with bottom borders (h1, h2)
- Blue links, light-grey code/blockquote backgrounds
- A4 page, 20mm margins
- Font stack with Hebrew fallback (`Inter` → `Noto Sans Hebrew` → `David` → `Arial Hebrew` → `Arial`)

Renders via headless Chromium (Playwright) for accurate BiDi shaping and per-glyph font fallback. A WeasyPrint fallback is documented for environments where Chromium isn't available.

## Install as a Claude Code skill

```bash
git clone https://github.com/michaeldoron59/hebrew-pdf ~/.claude/skills/hebrew-pdf
```

The skill auto-triggers on requests like "PDF בעברית", "convert markdown to Hebrew PDF", "RTL PDF", etc.

## Use as a standalone CLI

```bash
# Markdown → PDF
python3 scripts/md_to_pdf.py input.md output.pdf

# HTML → PDF
python3 scripts/md_to_pdf.py --html input.html output.pdf

# From stdin
echo "# שלום עולם" | python3 scripts/md_to_pdf.py - output.pdf

# With custom title and extra CSS
python3 scripts/md_to_pdf.py input.md output.pdf --title "המסמך שלי" --css extra.css
```

First run installs `markdown`, `playwright`, and the Chromium browser automatically (~1 minute). Subsequent runs are fast.

## Layout

| Element | Behavior |
|---|---|
| `<body>` | `dir="rtl"`, `text-align: right`, max-width 800px |
| `h1`, `h2` | Bottom border (`1px solid #ccc`) |
| `ul`, `ol` | `padding-right: 1.5em`, `padding-left: 0` |
| `blockquote` | `border-right: 4px solid #0070f3`, light-grey background |
| `pre`, `code` | `direction: ltr`, `unicode-bidi: isolate` |
| `table` | RTL columns, light-grey header row |
| `a` | `#0070f3` |
| `@page` | A4, 20mm margins |

Customize by editing `assets/hebrew.css` — the script reads it at runtime, no rebuild needed.

## Repo layout

```
hebrew-pdf/
├── SKILL.md                          # Claude skill manifest + usage docs
├── README.md                         # this file
├── assets/
│   └── hebrew.css                    # the stylesheet
├── scripts/
│   └── md_to_pdf.py                  # Markdown/HTML → PDF converter
└── references/
    ├── rtl_notes.md                  # BiDi gotchas, font fallback, page breaks
    └── weasyprint_fallback.md        # alternate engine when Chromium isn't available
```

## Why Chromium and not WeasyPrint by default?

Chromium has the strongest BiDi implementation, the best per-glyph font fallback, and handles `unicode-bidi: isolate` fully. WeasyPrint works for simple Hebrew documents but its handling of mixed Hebrew/Latin/code content is rougher. The fallback is there for sandboxes that can't install a browser.

## License

MIT
