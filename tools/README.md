# Tools

The scripts that make the drawings and the guides of this repository. Each one runs from anywhere (paths are relative
to the repository) and says in its first lines what it needs and what it does.

| What | Make it | Result |
|---|---|---|
| Wiring drawing, schematic and chart of the candle presets | `python3 tools/docs/draw_figures.py` | `docs/wiring.*`, `docs/schematic.*`, `docs/candle-presets.*`, `docs/de/anschluss.*`, `docs/de/schaltplan.*`, `docs/de/kerzen-presets.*` (SVG and PNG) |
| Guides as PDF | `python3 tools/docs/build_guide_pdf.py en` and `… de` | `docs/battery-light-switch-guide.pdf`, `docs/de/battery-light-switch-anleitung.pdf` |

The carrier board has its own scripts in [`carrier/`](../carrier/): `build.sh` builds the layout, the production files
and the board images, and writes `carrier/geometry.json`, which the wiring drawing reads. After a change to the board,
run `carrier/build.sh` first, then the two scripts above. After a change to the candle presets in `firmware/battery_light_switch/base.yaml`, run both scripts above: the chart reads the presets from there.

The guides are written in Markdown (`docs/battery-light-switch-guide.md`, `docs/de/battery-light-switch-anleitung.md`).
`build_guide_pdf.py` puts the intro onto a cover page with the picture of the assembled board and a table of contents
with page numbers, numbers the figures, and replaces the line `<!-- firmware-listing -->` with the files in `firmware/`.
So the appendix always shows the firmware as it is in the repository.

## Requirements

Python 3 with Playwright and pdfplumber; Chrome or Chromium (the environment variable `CHROME` may point to it);
pandoc. For `carrier/build.sh`: KiCad 7 with its Python API, `kicad-cli`, `gerbv`, Pillow and numpy.

## License

Like the other code: MIT license (see the main README). The fonts in `docs/fonts/` are under the SIL Open Font
License 1.1, see `OFL-SourceSans3.txt`.
