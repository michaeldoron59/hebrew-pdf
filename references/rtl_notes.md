# RTL & Hebrew PDF — deeper notes

Read this when the basic pipeline produces wrong output. The default `hebrew.css` + Chromium pipeline handles the common cases; this file is for the long tail.

## BiDi neutrals (the parenthesis problem)

Characters like `(`, `)`, `[`, `]`, `:`, `-`, `/`, `.`, `,`, `"` are **bidirectional neutrals** — they take direction from surrounding strong characters. In an RTL paragraph that contains a Latin/code run, neutrals at the boundary attach to the wrong side and look mirrored.

Fix: wrap the LTR run so the neutrals stick to it.

```html
<p>הקוד <code>foo(bar)</code> מחזיר אמת.</p>
<p>ראה <span dir="ltr">https://example.com/path?q=1</span> לפרטים.</p>
```

`<code>` already gets `unicode-bidi: isolate` from `hebrew.css`, so inline code is safe. URLs and product names that are plain inline text are not — wrap them in `<span dir="ltr">`.

When generating Markdown for the user, prefer back-ticked code (`` `foo()` ``) over plain Latin runs — it's both nicer and BiDi-safe.

## Lists with mixed languages

A list item starting with a number/Latin letter ("3. אפשרות") may render with the number on the left even in RTL. Two ways out:

1. Use `dir="rtl"` on the `<ol>` (default in `hebrew.css`).
2. If the user wants Hebrew letter numbering (א, ב, ג), add to extra CSS:
   ```css
   ol.hebrew { list-style-type: hebrew; }
   ```

## Font fallback

Chromium walks the `font-family` list per-glyph. The default stack is:
```
'Inter', 'Noto Sans Hebrew', 'David', -apple-system, BlinkMacSystemFont,
'Segoe UI', 'Arial Hebrew', Arial, sans-serif
```
- `Inter` is preferred for Latin (clean, modern, matches the reference page).
- `Noto Sans Hebrew` / `David` / `Arial Hebrew` cover Hebrew.
- On macOS, `Arial Hebrew` is always present — Hebrew never falls through to a missing-glyph box.
- On Linux CI, install `fonts-noto-hebrew` (Debian/Ubuntu) or `noto-fonts` (Arch) before running, or bundle `NotoSansHebrew-Regular.ttf` into `assets/fonts/` and add `@font-face`:
  ```css
  @font-face {
    font-family: 'Noto Sans Hebrew';
    src: url('fonts/NotoSansHebrew-Regular.ttf') format('truetype');
    font-weight: 400;
  }
  ```

Embedded font paths in CSS are resolved relative to where the HTML is loaded. The script uses `page.set_content()` which sets the document URL to `about:blank` — so for embedded fonts you must either:
- inline the font as a `data:` URL in `@font-face`, or
- switch the script to load the HTML from a temp file (`page.goto(f"file://{tmpfile}")`).

## Page breaks

`hebrew.css` already adds:
- `page-break-after: avoid` on headings (no orphaned heading at page bottom).
- `page-break-inside: avoid` on `<pre>`, `<blockquote>`, `<table>` (these stay together when possible).

For very long code blocks or tables that must break, override with `page-break-inside: auto` in the user's extra CSS.

## Numbers, dates, RTL/LTR mixing

Numbers in a Hebrew paragraph are inherently LTR ("שנת 2026") — Chromium handles this correctly by default. Don't manually wrap them.

Dates in `dd/mm/yyyy` form may appear reversed. Either:
- Use ISO `yyyy-mm-dd` (BiDi-stable).
- Wrap the date: `<span dir="ltr">14/04/2026</span>`.

## Punctuation at line end

A Hebrew sentence ending in `.` or `?` may render the punctuation on the wrong side if it's the last visual character before a break. The fix is identical to the neutrals problem — make sure the punctuation is preceded by a strong-RTL char (Hebrew letter), which is the normal case. If it isn't (e.g., paragraph ends with a Latin word), wrap the trailing run.

## Verifying a PDF visually

The script exits 0 on success, but doesn't verify rendering. To eyeball the result without opening a viewer:

```bash
# macOS — render first page to PNG
sips -s format png output.pdf --out preview.png  # not great quality
# or with poppler
pdftoppm -png -r 150 -f 1 -l 1 output.pdf preview
open preview-1.png
```

## When Playwright can't be installed

Some sandboxes block Chromium download. Use the WeasyPrint fallback — see `weasyprint_fallback.md` in this folder.
