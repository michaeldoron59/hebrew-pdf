# WeasyPrint fallback

Use this **only** if Playwright/Chromium can't be installed (locked-down sandbox, no network, etc.). Chromium is the preferred engine because its BiDi and font fallback are noticeably better. WeasyPrint output is acceptable but expect rougher Hebrew kerning and you'll need to pre-install Hebrew fonts.

## Install

```bash
pip install weasyprint markdown
# macOS system deps
brew install pango cairo fontconfig
# Debian/Ubuntu
sudo apt-get install libpango-1.0-0 libpangoft2-1.0-0 fonts-noto-hebrew
```

## Minimal converter

Save next to `md_to_pdf.py` as `md_to_pdf_weasy.py`:

```python
#!/usr/bin/env python3
import sys
from pathlib import Path
import markdown
from weasyprint import HTML, CSS

SKILL_DIR = Path(__file__).resolve().parent.parent
CSS_PATH = SKILL_DIR / "assets" / "hebrew.css"

def main(in_path: str, out_path: str, title: str = "מסמך") -> None:
    md_text = Path(in_path).read_text(encoding="utf-8")
    body = markdown.markdown(md_text, extensions=["extra", "tables", "fenced_code"])
    html = f"""<!DOCTYPE html>
<html lang="he" dir="rtl">
<head><meta charset="utf-8"><title>{title}</title></head>
<body>{body}</body>
</html>"""
    HTML(string=html, base_url=str(SKILL_DIR)).write_pdf(
        out_path,
        stylesheets=[CSS(filename=str(CSS_PATH))],
    )

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
```

## Known WeasyPrint quirks vs Chromium

| Issue | Workaround |
|---|---|
| `unicode-bidi: isolate` partially supported | Use `unicode-bidi: embed` instead in extra CSS |
| Per-glyph font fallback weaker | Make sure a Hebrew font is **first** in the family list for Hebrew-only paragraphs |
| `@page` margin is honored, but `prefer_css_page_size` doesn't apply | Pass page size via `CSS(string="@page { size: A4; }")` if needed |
| No `print_background` flag | Background colors render by default, no flag needed |
| No async — runs synchronously | Fine for one-off conversions |

## When to escalate back to Playwright

If the user complains about any of: misaligned punctuation, missing glyphs (boxes), code blocks that wrap weirdly, or tables that break across pages oddly — switch back to the Playwright pipeline. WeasyPrint is the fallback, not the recommendation.
