#!/usr/bin/env python3
"""Sets the build and setup guide as PDF: Markdown -> HTML (pandoc) -> PDF (Chrome), with a cover page, a table of
contents with page numbers, numbered figures and the firmware files as appendix.

  python3 tools/docs/build_guide_pdf.py de      docs/de/battery-light-switch-anleitung.md -> .pdf next to it
  python3 tools/docs/build_guide_pdf.py en      docs/battery-light-switch-guide.md -> .pdf next to it

The Markdown is the source and reads well on GitHub: images are normal Markdown images (alt text = caption in the PDF),
the line <!-- firmware-listing --> is replaced by the files in firmware/. The intro between the title and the first
chapter (a version line in italics, then a description) goes onto the cover page.
Needs pandoc, Chrome or Chromium (environment variable CHROME, otherwise /usr/bin/google-chrome or the Chromium of
Playwright) with Playwright, and pdfplumber; the fonts are in fonts/ (Source Sans 3, SIL Open Font License).
"""
import html
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import pdfplumber
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
FIRMWARE = REPO / "firmware"
FIRMWARE_FILES = ["lantern-balcony.yaml", "battery_light_switch/names_de.yaml", "battery_light_switch/names_en.yaml",
                  "battery_light_switch/base.yaml", "battery_light_switch/candle.h",
                  "battery_light_switch/components/xiao_ota_fix/__init__.py"]
COVER = REPO / "carrier" / "images" / "board-assembled.png"

LANGUAGES = {
    "de": dict(source=REPO / "docs" / "de" / "battery-light-switch-anleitung.md", title="Bau- und Einrichtungsanleitung",
               fig="Abb.", contents="Inhalt", footer_page='"Seite " counter(page) " von " counter(pages)',
               cover_caption="Die Platine, wie JLCPCB sie liefert"),
    "en": dict(source=REPO / "docs" / "battery-light-switch-guide.md", title="Build and setup guide",
               fig="Fig.", contents="Contents", footer_page='"Page " counter(page) " of " counter(pages)',
               cover_caption="The board as JLCPCB delivers it"),
}

CSS = """
@font-face { font-family: 'SSans'; font-weight: 400; src: url('@FONTS@/ssans-400.ttf'); }
@font-face { font-family: 'SSans'; font-weight: 600; src: url('@FONTS@/ssans-600.ttf'); }
@font-face { font-family: 'SSans'; font-weight: 700; src: url('@FONTS@/ssans-700.ttf'); }
@page { size: A4; margin: 17mm 18mm 19mm 18mm;
  @bottom-left { content: "HA Battery Light Switch – @TITLE@"; font: 8.5pt 'SSans'; color: #8a8580; }
  @bottom-right { content: @PAGE@; font: 8.5pt 'SSans'; color: #8a8580; } }
@page :first { @bottom-left { content: none; } @bottom-right { content: none; } }
html { font-family: 'SSans', sans-serif; font-size: 10.5pt; line-height: 1.42; color: #1e2226; }
body { margin: 0; }
a { color: inherit; text-decoration: none; }
p { margin: 0 0 6pt; orphans: 3; widows: 3; }
p:has(+ pre), p:has(+ div.sourceCode), p:has(+ ul), p:has(+ ol), p:has(+ table) { break-after: avoid; }
h2 { font-size: 16pt; font-weight: 700; margin: 16pt 0 7pt; padding-bottom: 3pt;
     border-bottom: 1.2pt solid #B3521F; break-after: avoid; }
h3 { font-size: 12.5pt; font-weight: 700; margin: 12pt 0 5pt; break-after: avoid; }
ul, ol { margin: 0 0 7pt; padding-left: 15pt; }
li { margin-bottom: 2.5pt; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 8.5pt; background: #F2EFEC;
       padding: 0.4pt 2pt; border-radius: 2pt; }
pre { background: #F2EFEC; padding: 6pt 9pt; border-radius: 3pt; margin: 4pt 0 9pt;
      white-space: pre-wrap; line-height: 1.3; }
pre code { background: none; padding: 0; font-size: 7.6pt; }
blockquote { margin: 6pt 0 10pt; padding: 7pt 10pt 3pt; border: 1pt solid #B3521F; border-radius: 3pt;
             background: #FBF3EE; break-inside: avoid; }
blockquote p { margin: 0 0 5pt; }
table { width: 100%; border-collapse: collapse; margin: 4pt 0 10pt; font-size: 9pt; line-height: 1.3; }
th { text-align: left; background: #ECE6E2; font-weight: 700; padding: 3pt 4pt; border-bottom: 0.8pt solid #A0938E; }
td { padding: 2.6pt 4pt; border-bottom: 0.5pt solid #DDD6D1; vertical-align: top; }
tr { break-inside: avoid; }
table.keep { break-inside: avoid; }
td code { font-size: 7.8pt; }
figure { margin: 8pt 0 12pt; break-inside: avoid; text-align: center; }
figure img { max-width: 100%; max-height: 118mm; display: inline-block; border: 0.5pt solid #DDD6D1; }
figcaption { font-size: 9pt; color: #5b5651; margin-top: 4pt; text-align: left; }
.new-page { break-before: page; }
h3.file { font-size: 10.5pt; margin: 10pt 0 3pt; }
/* cover page */
.cover { break-after: page; }
.cover h1 { font-size: 34pt; line-height: 1.05; margin: 2mm 0 1mm; letter-spacing: -0.3pt; }
.cover .sub { font-size: 16pt; color: #B3521F; font-weight: 600; margin-bottom: 2mm; }
.cover .version { font-size: 10pt; color: #6b655f; margin-bottom: 6mm; }
.cover img { width: 58%; display: block; margin: 0 auto; }
.cover .caption { font-size: 9pt; color: #6b655f; text-align: center; margin-top: 2mm; }
.cover .description { margin: 5mm 0 4mm; font-size: 11pt; }
.contents { font-size: 10.5pt; }
.contents h4 { font-size: 11pt; margin: 0 0 2mm; text-transform: uppercase; letter-spacing: 0.8pt; color: #6b655f; }
.contents div { display: flex; align-items: baseline; padding: 0.9mm 0; border-bottom: 0.4pt solid #E6E0DB; }
.contents span.t { flex: 1; }
.contents span.s { color: #6b655f; min-width: 8mm; text-align: right; }
"""


def firmware_listing():
    """The firmware files as Markdown: one heading and one code block per file."""
    out = []
    for name in FIRMWARE_FILES:
        text = (FIRMWARE / name).read_text(encoding="utf-8").rstrip("\n")
        lang = "cpp" if name.endswith(".h") else "python" if name.endswith(".py") else "yaml"
        heading = name.replace("_", r"\_")   # __init__.py would turn bold otherwise
        out.append(f'### {heading} {{.file}}\n\n```{lang}\n{text}\n```\n')
    return "\n".join(out)


def markdown_to_html(source, L):
    md = source.read_text(encoding="utf-8")
    head, rest = md.split("\n## ", 1)
    md = "## " + rest
    paragraphs = [p.strip() for p in head.split("\n\n") if p.strip() and not p.startswith("# ")]
    version = paragraphs[0].strip("*")
    description = " ".join(paragraphs[1:])
    if md.count("<!-- firmware-listing -->") != 1:
        sys.exit("marker <!-- firmware-listing --> must be there exactly once")
    md = md.replace("<!-- firmware-listing -->", firmware_listing())

    body = subprocess.run(["pandoc", "-f", "markdown-smart", "-t", "html5", "--wrap=none"],
                          input=md, capture_output=True, text=True, check=True).stdout
    body = re.sub(r"<colgroup>.*?</colgroup>", "", body, flags=re.S)
    # short tables (up to 8 rows) stay on one page
    body = re.sub(r"<table([^>]*)>(.*?)</table>",
                  lambda m: f'<table{m.group(1)}{" class=\"keep\"" if m.group(2).count("<tr") <= 9 else ""}>{m.group(2)}</table>',
                  body, flags=re.S)
    # the appendix starts on a new page
    body = re.sub(r'<h2 id="(anhang|appendix)', r'<h2 class="new-page" id="\1', body)
    # images: paths relative to the Markdown file; figures numbered
    def img(m):
        return f'src="{(source.parent / m.group(1)).resolve().as_uri()}"'
    body = re.sub(r'src="(?!file:|https?:)([^"]+)"', img, body)
    count = iter(range(1, 100))
    body = re.sub(r"<figcaption>", lambda m: f'<figcaption><b>{L["fig"]} {next(count)}</b> ', body)
    # long names in inline code may break after / _ - .
    def break_code(m):
        if m.group(1):
            return m.group(0)
        s = m.group(2).replace("/", "/<wbr>").replace("_", "_<wbr>")
        return "<code>" + s + "</code>"
    body = re.sub(r"(<pre[^>]*>\s*)?<code>(.*?)</code>", break_code, body, flags=re.S)
    # a number and its unit stay on one line (not inside code blocks)
    unit = re.compile(r"(\d) (%|V|mA|µA|mAh|Ω|kΩ|MΩ|W|s|ms|mm|µF|nF|°|€|\$)(?![\w-])")
    times = re.compile(r"(\d) × ")
    parts = re.split(r"(<pre.*?</pre>)", body, flags=re.S)
    def keep_together(x):
        x = unit.sub("\\1\u00a0\\2", x)
        x = times.sub("\\1\u00a0×\u00a0", x)
        return x.replace("&lt; ", "&lt;\u00a0")
    body = "".join(x if x.startswith("<pre") else keep_together(x) for x in parts)
    chapters = re.findall(r'<h2[^>]*id="([^"]+)"[^>]*>(.*?)</h2>', body)
    return body, chapters, version, description


def chrome(pw):
    exe = os.environ.get("CHROME") or ("/usr/bin/google-chrome" if Path("/usr/bin/google-chrome").exists() else None)
    return pw.chromium.launch(executable_path=exe)


def write_pdf(page_html, folder, target):
    file = folder / "guide.html"
    file.write_text(page_html, encoding="utf-8")
    with sync_playwright() as pw:
        b = chrome(pw)
        s = b.new_page()
        s.goto(file.as_uri())
        s.wait_for_load_state("networkidle")
        s.pdf(path=str(target), prefer_css_page_size=True, print_background=True, tagged=True, outline=True)
        b.close()


def find_pages(target, chapters):
    names = {i: re.sub(r"<[^>]+>", "", html.unescape(t)).strip() for i, t in chapters}
    found = {}
    with pdfplumber.open(target) as pdf:
        for nr, s in enumerate(pdf.pages[1:], start=2):
            lines = [z.strip() for z in (s.extract_text() or "").splitlines()]
            for i, n in names.items():
                if i not in found and n in lines:
                    found[i] = nr
        count = len(pdf.pages)
    missing = [names[i] for i, _ in chapters if i not in found]
    if missing:
        sys.exit(f"not found: {missing}")
    return found, count


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in LANGUAGES:
        sys.exit(__doc__)
    lang = sys.argv[1]
    L = LANGUAGES[lang]
    source = L["source"]
    target = source.with_suffix(".pdf")
    body, chapters, version, description = markdown_to_html(source, L)
    css = (CSS.replace("@TITLE@", L["title"]).replace("@PAGE@", L["footer_page"])
           .replace("@FONTS@", (HERE / "fonts").as_uri()))
    description_html = subprocess.run(["pandoc", "-f", "markdown-smart", "-t", "html5"], input=description,
                                      capture_output=True, text=True, check=True).stdout
    description_html = re.sub(r"</?p>", "", description_html).strip()

    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)

        def build(pages):
            rows = "".join(f'<div><span class="t"><a href="#{i}">{t}</a></span><span class="s">{pages.get(i, "00")}</span></div>'
                           for i, t in chapters)
            cover = f"""
<section class="cover">
  <h1>HA Battery Light Switch</h1>
  <div class="sub">{L["title"]}</div>
  <div class="version">{html.escape(version)}</div>
  <img src="{COVER.as_uri()}">
  <div class="caption">{L["cover_caption"]}</div>
  <p class="description">{description_html}</p>
  <div class="contents"><h4>{L["contents"]}</h4>{rows}</div>
</section>"""
            page = (f'<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><title>HA Battery Light Switch – '
                    f'{L["title"]}</title><style>{css}</style></head><body>{cover}{body}</body></html>')
            write_pdf(page, folder, target)

        build({})  # placeholder "00": the contents lines never equal a bare chapter title
        first, _ = find_pages(target, chapters)
        build(first)
        second, count = find_pages(target, chapters)
        if first != second:
            sys.exit(f"page numbers moved: {first} {second}")
    print(target.relative_to(REPO), count, "pages")


if __name__ == "__main__":
    main()
