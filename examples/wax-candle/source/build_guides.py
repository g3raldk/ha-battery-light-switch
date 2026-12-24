"""Sets the two guides of the wax candle (README.md, README.de.md) as PDF.

python3 build_guides.py    writes wax-candle-guide.pdf and wachskerze-anleitung.pdf next to the READMEs.
Needs pandoc, Chrome or Chromium (the environment variable CHROME may point to it) and Python with Playwright.
Links to other files of the repository become links to GitHub, so they also work in the PDF.
"""
import os, re, subprocess, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent.parent          # examples/wax-candle
REPO = HERE.parent.parent
FONTS = REPO / "tools" / "docs" / "fonts"
GITHUB = "https://github.com/g3raldk/ha-battery-light-switch/blob/main/examples/wax-candle/"
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")
GUIDES = {
    "README.md": ("wax-candle-guide.pdf", "en", "Wax LED candle", "page", "of"),
    "README.de.md": ("wachskerze-anleitung.pdf", "de", "Wachs-LED-Kerze", "Seite", "von"),
}
CSS = """
@font-face{font-family:SS;src:url(%(f)s/ssans-400.ttf)}
@font-face{font-family:SS;font-weight:600;src:url(%(f)s/ssans-600.ttf)}
@font-face{font-family:SS;font-weight:700;src:url(%(f)s/ssans-700.ttf)}
body{font:10.5pt/1.42 SS,sans-serif;color:#26282b;margin:0;max-width:none;padding:0}
h1{font-size:22pt;margin:0 0 6pt}h2{font-size:15pt;margin:16pt 0 6pt;break-after:avoid}
h3{font-size:12.5pt;margin:12pt 0 4pt;break-after:avoid}p,ul,ol{margin:0 0 7pt}li{margin-bottom:3.5pt;break-inside:avoid}
table{border-collapse:collapse;width:100%%;margin:4pt 0 9pt;break-inside:avoid;font-size:10pt}
th,td{border-bottom:.6pt solid #ccd0d5;padding:3.4pt 6pt;text-align:left;vertical-align:top}th{border-bottom:1.2pt solid #7a7f86}
tr{break-inside:avoid}table:has(tbody tr:nth-child(12)){break-inside:auto}       /* long tables may run over two pages */
thead:has(th:empty:first-child+th:empty){display:none}
p[align=center]{text-align:center;margin:4pt 0 2pt;break-inside:avoid}p[align=center] img{max-width:100%%}
p[align=center] img[height]{height:100mm;width:auto;margin:0 2mm}
sub{font-size:9pt;color:#5c6066;vertical-align:baseline}
code{font-size:9pt;background:#f1f2f4;padding:0 2pt;border-radius:2pt}
pre{background:#f1f2f4;border-radius:3pt;padding:6pt 8pt;margin:4pt 0 8pt;break-inside:avoid;white-space:pre;font-size:8.6pt}
pre code{background:none;padding:0}a{color:#1f5fa8;text-decoration:none}
#title-block-header{display:none}
p:has(+table),p:has(+ul),h2+p,h3+p{break-after:avoid}
"""


def html_for(source, lang, title):
    md = (HERE / source).read_text(encoding="utf-8")
    # links to other files of the repository point to GitHub (images stay local)
    md = re.sub(r"(?<!!)\]\((?!https?:|#)([^)]+)\)", lambda m: "](" + GITHUB + m.group(1) + ")", md)
    body = subprocess.run(["pandoc", "-f", "gfm", "-t", "html5", "-s", "--metadata", f"title={title}",
                           "--metadata", f"lang={lang}", "--embed-resources", "--resource-path", str(HERE),
                           "--css", css_file.name], input=md, capture_output=True, text=True, check=True, cwd=HERE).stdout
    return body


with tempfile.NamedTemporaryFile("w", suffix=".css", delete=False) as css_file:
    css_file.write(CSS % {"f": FONTS.as_posix()})
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
    for source, (pdf, lang, title, page, of) in GUIDES.items():
        html = HERE / f".{pdf}.html"
        html.write_text(html_for(source, lang, title), encoding="utf-8")
        tab = browser.new_page(); tab.goto(html.as_uri()); tab.wait_for_timeout(500)
        footer = (f'<div style="font-size:8pt;width:100%;text-align:center;color:#777;font-family:sans-serif">{title} – '
                  f'{page} <span class="pageNumber"></span> {of} <span class="totalPages"></span></div>')
        tab.pdf(path=str(HERE / pdf), format="A4", print_background=True, display_header_footer=True,
                margin=dict(top="16mm", bottom="16mm", left="18mm", right="18mm"),
                header_template="<span></span>", footer_template=footer)
        html.unlink(); print(pdf)
    browser.close()
os.unlink(css_file.name)
