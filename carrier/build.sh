#!/bin/bash
# Builds the carrier board: layout (board.py, needs the Python of KiCad 7), DRC report, Gerber/drill ZIP,
# BOM/CPL for JLCPCB, the geometry for the wiring drawing and the preview images (gerbv, compose.py).
set -euo pipefail
cd "$(dirname "$0")"
V=v7
N=battery-light-switch-$V
B=build
mkdir -p "$B/gerber" "$B/render" kicad images
rm -f "$B"/gerber/* "$B"/render/*
(cd "$B" && /usr/bin/python3 ../board.py "$N.kicad_pcb")
kicad-cli pcb export gerbers -o "$B/gerber/" -l "F.Cu,B.Cu,F.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts" --subtract-soldermask "$B/$N.kicad_pcb" > /dev/null
kicad-cli pcb export drill -o "$B/gerber/" --format excellon --drill-origin absolute --excellon-zeros-format decimal -u mm "$B/$N.kicad_pcb" > /dev/null
(cd "$B/gerber" && rm -f "../../$N-gerber.zip" && zip -q "../../$N-gerber.zip" ./*)
# preview: every layer rendered in the same window (board plus 0.5 mm), black on white
O="3.897638x-4.791339"; W="1.200787x0.874016"
r() { gerbv -x png -D 1000 -O "$O" -W "$W" -b '#ffffff' -f '#000000ff' -o "$B/render/l_$1.png" "$2" 2> /dev/null; }
G="$B/gerber/$N"
r F_Cu "$G-F_Cu.gtl"; r B_Cu "$G-B_Cu.gbl"; r F_Mask "$G-F_Mask.gts"; r B_Mask "$G-B_Mask.gbs"
r F_Silkscreen "$G-F_Silkscreen.gto"; r B_Silkscreen "$G-B_Silkscreen.gbo"; r Edge_Cuts "$G-Edge_Cuts.gm1"
r drill "$G.drl"
python3 compose.py "$B/render" > /dev/null
cp "$B/$N.kicad_pcb" "$B/$N.kicad_pro" kicad/
cp "$B/$N-BOM.csv" "$B/$N-CPL.csv" .
cp "$B/$N-geom.json" geometry.json
grep -v "^    Local override" "$B/$N-drc.rpt" > "drc-$V.txt"
cp "$B/render/pcb_top.png" images/board-top.png
cp "$B/render/pcb_bottom.png" images/board-bottom.png
python3 assembled_render.py > /dev/null
echo "done: $N"
