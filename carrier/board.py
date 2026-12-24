#!/usr/bin/python3
# Carrier PCB "Battery Light Switch v7" for 2, 3 or 4 cells (2.0 to 6.4 V).
# v7 = v6 with a pin legend for J1 on the top side and the R5 note on the bottom next to R5 (copper unchanged).
# JLCPCB assembles all SMD parts (top side): Q1 (MOSFET), U2 (3.3 V LDO), C2/C3 (10 uF), R3/R4/C4
# (battery divider at D1) and R6 (gate pull-down). Through-hole: XIAO on pin headers, J1, R5.
# The XIAO is always supplied at its 3V3 pin by U2; below 3.3 V U2 passes the battery voltage through.
# Coordinates in mm, origin = top left corner of the XIAO (USB end at the top).
import json
import sys
import pcbnew
from pcbnew import FromMM, VECTOR2I

OUT = sys.argv[1] if len(sys.argv) > 1 else "battery-light-switch-v7.kicad_pcb"
OX, OY = 100.0, 100.0
FPLIB = "/usr/share/kicad/footprints/%s.pretty"

board = pcbnew.CreateEmptyBoard()
ds = board.GetDesignSettings()
ds.SetCopperLayerCount(2)
ds.m_TrackMinWidth = FromMM(0.15)
ds.m_ViasMinSize = FromMM(0.5)
ds.m_MinThroughDrill = FromMM(0.3)
ds.m_CopperEdgeClearance = FromMM(0.3)
ds.m_MinClearance = FromMM(0.15)
ds.m_HoleClearance = FromMM(0.2)
ds.m_HoleToHoleMin = FromMM(0.25)
ds.m_MinSilkTextHeight = FromMM(0.6)
nc = ds.m_NetSettings.m_DefaultNetClass
nc.SetClearance(FromMM(0.2)); nc.SetTrackWidth(FromMM(0.3))
nc.SetViaDiameter(FromMM(0.6)); nc.SetViaDrill(FromMM(0.3))


def P(x, y):
    return VECTOR2I(FromMM(OX + x), FromMM(OY + y))


NETS = {}
for n in ["GND", "+3V3", "BATP", "LP", "LM", "GATE", "VSENSE"]:
    ni = pcbnew.NETINFO_ITEM(board, n)
    board.Add(ni)
    NETS[n] = ni

F, B = pcbnew.F_Cu, pcbnew.B_Cu

# ---------------------------------------------------------------- XIAO (U1) on pin headers
xiao = pcbnew.FOOTPRINT(board)
xiao.SetFPID(pcbnew.LIB_ID("battery_light_switch", "XIAO-nRF52840-PinHeaders"))
xiao.SetReference("U1"); xiao.SetValue("XIAO nRF52840")
xiao.Reference().SetVisible(False); xiao.Value().SetVisible(False)
board.Add(xiao)
xiao.SetPosition(P(0, 0))

XL, XR = 1.27, 16.51                     # pin rows, 15.24 mm apart
PIN = {}
for i in range(7):
    PIN[str(i + 1)] = (XL, 2.92 + i * 2.54)      # 1 = D0 top left (USB end)
    PIN[str(14 - i)] = (XR, 2.92 + i * 2.54)     # 14 = 5V top right
pin_net = {"1": "GATE", "2": "VSENSE", "12": "+3V3", "13": "GND"}


def add_tht(fp, num, pos, size, drill, shape, net=None):
    p = pcbnew.PAD(fp)
    p.SetNumber(num); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
    p.SetShape(shape)
    p.SetSize(VECTOR2I(FromMM(size), FromMM(size)))
    p.SetDrillSize(VECTOR2I(FromMM(drill), FromMM(drill)))
    p.SetLayerSet(pcbnew.PAD.PTHMask())
    fp.Add(p)
    p.SetPos0(VECTOR2I(FromMM(pos[0]), FromMM(pos[1]))); p.SetPosition(P(*pos))
    if net:
        p.SetNet(NETS[net])
    return p


for num, pos in PIN.items():
    add_tht(xiao, num, pos, 1.7, 1.0, pcbnew.PAD_SHAPE_RECT if num == "1" else pcbnew.PAD_SHAPE_CIRCLE,
            pin_net.get(num))


def fp_line(fp, a, b, layer, w=0.12):
    s = pcbnew.FP_SHAPE(fp, pcbnew.SHAPE_T_SEGMENT)
    s.SetLayer(layer); s.SetWidth(FromMM(w))
    fp.Add(s); s.SetStart(P(*a)); s.SetEnd(P(*b)); s.SetLocalCoord()


for a, b in [((0, 0), (17.78, 0)), ((17.78, 0), (17.78, 20.96)), ((17.78, 20.96), (0, 20.96)), ((0, 20.96), (0, 0))]:
    fp_line(xiao, a, b, pcbnew.F_Fab, 0.1)
for a, b in [((0, 0.4), (0, 20.96)), ((17.78, 0.4), (17.78, 20.96)), ((0, 20.96), (17.78, 20.96))]:
    fp_line(xiao, a, b, pcbnew.F_SilkS)
# plastic bodies of the pin headers as courtyard (2.54 mm wide, pin 1 - 1.27 to pin 7 + 1.27)
for xc in (XL, XR):
    r = pcbnew.FP_SHAPE(xiao, pcbnew.SHAPE_T_RECT)
    r.SetLayer(pcbnew.F_CrtYd); r.SetWidth(FromMM(0.05))
    xiao.Add(r); r.SetStart(P(xc - 1.27, 2.92 - 1.27)); r.SetEnd(P(xc + 1.27, 2.92 + 6 * 2.54 + 1.27)); r.SetLocalCoord()


# ---------------------------------------------------------------- library footprints
def place(lib, name, ref, value, pos, rot, nets, hide_ref=True):
    fp = pcbnew.FootprintLoad(FPLIB % lib, name)
    fp.SetReference(ref); fp.SetValue(value)
    board.Add(fp)
    fp.SetOrientationDegrees(rot); fp.SetPosition(P(*pos))
    for pad in fp.Pads():
        n = nets.get(pad.GetNumber())
        if n:
            pad.SetNet(NETS[n])
    fp.Value().SetVisible(False)
    if hide_ref:
        fp.Reference().SetVisible(False)
    return fp


# J1: shared footprint for a 4-pin screw terminal (pitch 2.54 mm, flat pins 0.8 x 0.5 mm)
# and JST-XH B4B-XH-A (pitch 2.50 mm, pins 0.64 mm): pitch 2.52 mm, drill 1.1 mm (unchanged from v5)
J1X, J1Y = 21.8, 8.0
J1C = 11.75                               # centre of the pin row
J1P = 2.52
J1 = pcbnew.FOOTPRINT(board)
J1.SetFPID(pcbnew.LIB_ID("battery_light_switch", "TerminalBlock-or-XH-1x04-P2.52"))
J1.SetReference("J1"); J1.SetValue("Screw terminal 4p / JST-XH 4p")
J1.Reference().SetVisible(False); J1.Value().SetVisible(False)
board.Add(J1); J1.SetPosition(P(0, 0))
for i, net in enumerate(("BATP", "LP", "LM", "GND")):
    pos = (J1X, J1C + (i - 1.5) * J1P)
    p = pcbnew.PAD(J1)
    p.SetNumber(str(i + 1)); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
    p.SetShape(pcbnew.PAD_SHAPE_ROUNDRECT if i == 0 else pcbnew.PAD_SHAPE_OVAL)
    if i == 0:
        p.SetRoundRectRadiusRatio(0.15)
    p.SetSize(VECTOR2I(FromMM(2.2), FromMM(1.85)))
    p.SetDrillSize(VECTOR2I(FromMM(1.1), FromMM(1.1)))
    p.SetLayerSet(pcbnew.PAD.PTHMask())
    J1.Add(p)
    p.SetPos0(VECTOR2I(FromMM(pos[0]), FromMM(pos[1]))); p.SetPosition(P(*pos))
    p.SetNet(NETS[net])
KL = (J1X - 3.1, J1C - 5.31, J1X + 3.1, J1C + 5.31)    # screw terminal 6.2 x 10.62 mm, pins centred
XH = (18.25, J1C - 6.2, 24.2, J1C + 6.2)               # JST-XH B4B-XH-A 5.95 x 12.4 mm


def fp_rect(fp, r, layer, w):
    x0, y0, x1, y1 = r
    for a, b in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
        fp_line(fp, a, b, layer, w)


fp_rect(J1, KL, pcbnew.F_SilkS, 0.12)
fp_rect(J1, KL, pcbnew.F_Fab, 0.1)
fp_rect(J1, XH, pcbnew.F_Fab, 0.1)
cy = pcbnew.FP_SHAPE(J1, pcbnew.SHAPE_T_RECT)
cy.SetLayer(pcbnew.F_CrtYd); cy.SetWidth(FromMM(0.05)); J1.Add(cy)
cy.SetStart(P(min(KL[0], XH[0]) - 0.25, min(KL[1], XH[1]) - 0.25))
cy.SetEnd(P(max(KL[2], XH[2]) + 0.25, max(KL[3], XH[3]) + 0.25)); cy.SetLocalCoord()

R5X = 27.0
R5 = place("Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "R5", "Resistor or wire bridge",
           (R5X, J1Y), 270, {"1": "BATP", "2": "LP"})
for pad in R5.Pads():
    ls = pad.GetLayerSet(); ls.RemoveLayer(pcbnew.F_Paste); ls.RemoveLayer(pcbnew.B_Paste)
    pad.SetLayerSet(ls)

# ---------------------------------------------------------------- SMD parts under the XIAO (JLCPCB)
# Rotation 90: SOT-89 pins at the bottom (1 GND left, 2 VIN, 3 VOUT right), tab (VIN) on top.
Q1C = (8.9, 13.3)                        # unchanged from v5: drain to the USB end, gate and source at the bottom
U2C = (12.0, 4.6)
SMD = [
    # ref, lib, footprint, value, position, rotation, pad nets, LCSC, comment for BOM
    ("Q1", "Package_TO_SOT_SMD", "SOT-23", "IRLML6244TRPBF", Q1C, 90,
     {"1": "GATE", "2": "GND", "3": "LM"}, "C143946", "IRLML6244TRPBF"),
    ("U2", "Package_TO_SOT_SMD", "SOT-89-3", "HT7333-A", U2C, 90,
     {"1": "GND", "2": "BATP", "3": "+3V3"}, "C347191", "HT7333-A"),
    ("C2", "Capacitor_SMD", "C_0805_2012Metric", "10uF 25V X5R", (7.7, 3.7), 0,
     {"1": "GND", "2": "BATP"}, "C15850", "10uF 25V X5R 0805"),
    ("C3", "Capacitor_SMD", "C_0805_2012Metric", "10uF 25V X5R", (14.1, 9.2), 90,
     {"1": "GND", "2": "+3V3"}, "C15850", "10uF 25V X5R 0805"),
    ("R3", "Resistor_SMD", "R_0603_1608Metric", "2M 1%", (5.0, 3.0), 90,
     {"1": "VSENSE", "2": "BATP"}, "C22976", "2M 1% 0603"),
    ("R4", "Resistor_SMD", "R_0603_1608Metric", "1M 1%", (5.0, 7.3), 90,
     {"1": "GND", "2": "VSENSE"}, "C22935", "1M 1% 0603"),
    ("C4", "Capacitor_SMD", "C_0603_1608Metric", "100nF 50V X7R", (6.75, 7.3), 90,
     {"1": "GND", "2": "VSENSE"}, "C14663", "100nF 50V X7R 0603"),
    ("R6", "Resistor_SMD", "R_0603_1608Metric", "1M 1%", (5.4, 15.8), 0,
     {"1": "GND", "2": "GATE"}, "C22935", "1M 1% 0603"),
]
FP = {}
for ref, lib, name, val, pos, rot, nets, lcsc, comment in SMD:
    FP[ref] = place(lib, name, ref, val, pos, rot, nets)


def padpos(fp, num):
    for pad in fp.Pads():
        if pad.GetNumber() == num:
            v = pad.GetPosition()
            return (round(pcbnew.ToMM(v.x) - OX, 4), round(pcbnew.ToMM(v.y) - OY, 4))
    raise KeyError(num)


J = {n: padpos(J1, n) for n in "1234"}
R = {n: padpos(R5, n) for n in "12"}
PD = {ref: {p.GetNumber(): padpos(fp, p.GetNumber()) for p in fp.Pads()} for ref, fp in FP.items()}
for ref in FP:
    print(ref, PD[ref])

W, WN, WP = 0.3, 0.25, 0.5    # default, narrow between header pads, power (light current)
TRACKS = []


def track(pts, net, layer=F, w=W):
    for a, b in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(P(*a)); t.SetEnd(P(*b))
        t.SetWidth(FromMM(w)); t.SetLayer(layer); t.SetNet(NETS[net])
        board.Add(t)


VIAS = []


def via(pos, net):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(P(*pos)); v.SetWidth(FromMM(0.6)); v.SetDrill(FromMM(0.3))
    v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetNet(NETS[net]); board.Add(v)
    VIAS.append((pos[0], pos[1], net))


Q, U = PD["Q1"], PD["U2"]
TAB_R, TAB_L = U2C[0] + 0.5, U2C[0] - 0.5          # inside the tab strip (x 11.13 to 12.87)

# BATP: J1 pin 1 -> R5 pad 1 (light current); J1 pin 1 -> between XIAO pins 14 and 13 -> U2 tab (VIN)
track([J["1"], R["1"]], "BATP", F, WP)
BY = (PIN["14"][1] + PIN["13"][1]) / 2               # 4.19
track([J["1"], (18.0, BY)], "BATP")
track([(18.0, BY), (15.2, BY)], "BATP", F, WN)
track([(15.2, BY), (TAB_R, BY)], "BATP")
# BATP: C2 (input capacitor) and R3 (top of the divider) left of the tab
track([PD["C2"]["2"], (TAB_L, PD["C2"]["2"][1])], "BATP")
track([PD["R3"]["2"], (PD["C2"]["2"][0], PD["R3"]["2"][1]), PD["C2"]["2"]], "BATP")
# +3V3: U2 VOUT -> C3 (output capacitor) -> XIAO pin 12
track([U["3"], (U["3"][0], 7.65), PD["C3"]["2"], PIN["12"]], "+3V3")
# VSENSE: R3 -> via -> bottom layer to XIAO pin 2 (D1, AIN1); R4 and C4 to GND
VS = (PD["R3"]["1"][0], PIN["2"][1])
track([PD["R3"]["1"], VS, PD["R4"]["2"]], "VSENSE")
track([(VS[0], 5.95), (PD["C4"]["2"][0], 5.95), PD["C4"]["2"]], "VSENSE")
via(VS, "VSENSE")
track([PIN["2"], VS], "VSENSE", B, WN)
# GATE: XIAO pin 1 (D0) -> left side under the XIAO -> Q1 gate; R6 pull-down to GND
track([PIN["1"], (3.4, PIN["1"][1]), (3.4, 12.8), (4.84, Q["1"][1]), Q["1"]], "GATE")
track([PD["R6"]["2"], (PD["R6"]["2"][0], Q["1"][1])], "GATE")
# LM: Q1 drain -> between XIAO pins 11 and 10 -> J1 pin 3 (light current)
LY = (PIN["11"][1] + PIN["10"][1]) / 2               # 11.81
track([Q["3"], (Q["3"][0], LY), (15.3, LY)], "LM", F, WP)
track([(15.3, LY), (17.7, LY), (18.9, J["3"][1])], "LM", F, WN)
track([(18.9, J["3"][1]), J["3"]], "LM", F, WP)
# LP: R5 pad 2 -> J1 pin 2 (passing J1 on the right)
LX = 24.6
track([R["2"], (LX, R["2"][1]), (LX, J["2"][1]), J["2"]], "LP", F, WP)
# GND: vias to the ground plane on the bottom layer
QS = Q["2"]
track([QS, (QS[0], 15.6), (QS[0] + 1.05, 15.6)], "GND", F, WP)
via((QS[0], 15.6), "GND"); via((QS[0] + 1.05, 15.6), "GND")
for ref, num, vpos in (("U2", "1", (U["1"][0], 8.1)), ("C2", "1", (PD["C2"]["1"][0], 5.0)),
                       ("C3", "1", (PD["C3"]["1"][0], 11.0)), ("R4", "1", (PD["R4"]["1"][0], 9.1)),
                       ("C4", "1", (PD["C4"]["1"][0], 9.1)), ("R6", "1", (3.5, PD["R6"]["1"][1]))):
    track([PD[ref][num], vpos], "GND")
    via(vpos, "GND")

# ---------------------------------------------------------------- outline
X0, X1, Y0, Y1 = -0.5, 29.0, 0.0, 21.2
for a, b in [((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0))]:
    s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FromMM(0.1))
    s.SetStart(P(*a)); s.SetEnd(P(*b))
    board.Add(s)

# ---------------------------------------------------------------- ground plane (bottom) and antenna keep-out
ANT_Y, ANT_X = 17.0, 18.3                 # no copper under the antenna end of the XIAO


def polygon(zone, pts):
    ol = zone.Outline(); ol.NewOutline()
    for x, y in pts:
        ol.Append(FromMM(OX + x), FromMM(OY + y))


gz = pcbnew.ZONE(board)
gz.SetLayer(B); gz.SetNet(NETS["GND"])
polygon(gz, [(X0, Y0), (X1, Y0), (X1, Y1), (ANT_X, Y1), (ANT_X, ANT_Y), (X0, ANT_Y)])
gz.SetLocalClearance(FromMM(0.3))
gz.SetMinThickness(FromMM(0.25))
gz.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
gz.SetThermalReliefGap(FromMM(0.3))
gz.SetThermalReliefSpokeWidth(FromMM(0.4))
gz.SetZoneName("GND plane")
board.Add(gz)

ka = pcbnew.ZONE(board)
ka.SetIsRuleArea(True)
ls = pcbnew.LSET(); ls.AddLayer(F); ls.AddLayer(B)
ka.SetLayerSet(ls)
ka.SetDoNotAllowCopperPour(True); ka.SetDoNotAllowTracks(True); ka.SetDoNotAllowVias(True)
ka.SetDoNotAllowPads(False); ka.SetDoNotAllowFootprints(False)
ka.SetZoneName("antenna keep-out")
polygon(ka, [(X0, ANT_Y), (ANT_X, ANT_Y), (ANT_X, Y1), (X0, Y1)])
board.Add(ka)


# ---------------------------------------------------------------- silkscreen
def text(t, pos, layer=pcbnew.F_SilkS, size=0.8, rot=0, bold=False, just="C"):
    x = pcbnew.PCB_TEXT(board)
    x.SetText(t); x.SetPosition(P(*pos)); x.SetLayer(layer)
    x.SetTextSize(VECTOR2I(FromMM(size), FromMM(size)))
    x.SetTextThickness(FromMM(max(0.15, size * (0.2 if bold else 0.15))))
    if just == "L":
        x.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    if rot:
        x.SetTextAngleDegrees(rot)
    if layer == pcbnew.B_SilkS:
        x.SetMirrored(True)
    board.Add(x)


SILK = [
    # text, x, y, size, rotation, bold, layer
    ("USB", 8.9, 0.95, 0.9, 0, True, "F"),
    ("D0", 3.0, 1.25, 0.7, 0, False, "F"),
    ("XIAO nRF52840", 8.9, 18.3, 0.9, 0, False, "F"),
    ("on pin headers", 8.9, 19.5, 0.7, 0, False, "F"),
    ("U2", 12.0, 1.75, 0.6, 0, False, "F"),
    ("R3", 5.0, 1.15, 0.6, 0, False, "F"),
    ("C2", 7.7, 5.25, 0.6, 0, False, "F"),
    ("R4", 5.0, 10.0, 0.6, 0, False, "F"),
    ("C4", 6.75, 10.0, 0.6, 0, False, "F"),
    ("C3", 12.6, 9.6, 0.6, 0, False, "F"),
    ("Q1", 11.35, 13.3, 0.6, 0, False, "F"),
    ("R6", 5.4, 17.0, 0.6, 0, False, "F"),
    ("R5", R5X, 13.1, 0.9, 90, True, "F"),
    ("J1", J1X - 1.5, J["4"][1] + 3.3, 0.9, 0, True, "F"),
    ("Wires >", J1X + 2.0, J["4"][1] + 3.3, 0.7, 0, False, "F"),
    ("BATTERY LIGHT", 8.9, 1.3, 0.8, 0, False, "B"),
    ("SWITCH v7", 8.9, 2.35, 0.8, 0, False, "B"),
    ("2, 3 or 4 cells", 8.9, 3.4, 0.7, 0, False, "B"),
    ("(2.0 to 6.4 V)", 8.9, 4.35, 0.7, 0, False, "B"),
    ("g3raldk", 22.8, 18.9, 0.8, 0, False, "B"),
    ("R5: resistor", R5X - 0.6, 13.08, 0.75, 90, False, "B"),
    ("or bridge", R5X + 0.6, 13.08, 0.75, 90, False, "B"),
]
SILK = [s + ("C",) for s in SILK]
# pin legend of J1 above the terminal, readable with the terminal or the JST-XH header soldered in
for k, lab in enumerate(("1 BAT+ (S2)", "2 LIGHT+", "3 LIGHT-", "4 BAT-")):
    SILK.append((lab, 18.7, 0.9 + 1.25 * k, 0.9, 0, True, "F", "L"))
for n, lab in (("1", "1 B+"), ("2", "2 L+"), ("3", "3 L-"), ("4", "4 B-")):
    SILK.append((lab, 24.1, J[n][1], 0.6, 0, False, "B", "C"))
for t, x, y, s, rot, bold, lay, just in SILK:
    text(t, (x, y), pcbnew.F_SilkS if lay == "F" else pcbnew.B_SilkS, s, rot, bold, just)

po = board.GetPlotOptions()  # tented vias
po.SetPlotViaOnMaskLayer(False)
board.SetPlotOptions(po)
pcbnew.SaveBoard(OUT, board)
# fill the ground plane on the reloaded board (the filler crashes on a board built in memory)
board = pcbnew.LoadBoard(OUT)
board.BuildConnectivity()
pcbnew.ZONE_FILLER(board).Fill(board.Zones())
pcbnew.SaveBoard(OUT, board)
print("saved:", OUT)

# ---------------------------------------------------------------- geometry for the wiring drawings, BOM, CPL
geom = {"tracks": [], "pads": [], "vias": VIAS, "parts": [], "silk": SILK}
for t in board.GetTracks():
    if t.GetClass() == "PCB_TRACK":
        s, e = t.GetStart(), t.GetEnd()
        geom["tracks"].append([t.GetLayerName(), round(pcbnew.ToMM(s.x) - OX, 4), round(pcbnew.ToMM(s.y) - OY, 4),
                               round(pcbnew.ToMM(e.x) - OX, 4), round(pcbnew.ToMM(e.y) - OY, 4),
                               round(pcbnew.ToMM(t.GetWidth()), 3), t.GetNetname()])
for fp in board.GetFootprints():
    for p in fp.Pads():
        x, y = padpos(fp, p.GetNumber())
        sz = p.GetBoundingBox()
        geom["pads"].append([fp.GetReference(), p.GetNumber(), x, y,
                             round(pcbnew.ToMM(sz.GetWidth()), 3), round(pcbnew.ToMM(sz.GetHeight()), 3),
                             p.GetNetname(), "smd" if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD else "tht"])
for ref, lib, name, val, pos, rot, nets, lcsc, comment in SMD:
    geom["parts"].append([ref, name, val, pos[0], pos[1], rot, lcsc, comment])
stem = OUT.rsplit(".", 1)[0]
with open(stem + "-geom.json", "w", encoding="utf-8") as f:
    json.dump(geom, f, indent=0, ensure_ascii=False)

# JLCPCB: rotation offset +180 for SOT-23 and SOT-89 (KiCad pins left, JLCPCB pins right), 0 for chip parts
groups = {}
for ref, lib, name, val, pos, rot, nets, lcsc, comment in SMD:
    key = (comment, name, lcsc)
    groups.setdefault(key, []).append(ref)
pkg = {"SOT-23": "SOT-23", "SOT-89-3": "SOT-89-3", "C_0805_2012Metric": "0805",
       "R_0603_1608Metric": "0603", "C_0603_1608Metric": "0603"}
with open(stem + "-BOM.csv", "w", encoding="utf-8") as f:
    f.write("Comment,Designator,Footprint,LCSC Part #\n")
    for (comment, name, lcsc), refs in groups.items():
        f.write(f'{comment},"{",".join(refs)}",{pkg[name]},{lcsc}\n')
with open(stem + "-CPL.csv", "w", encoding="utf-8") as f:
    f.write("Designator,Mid X,Mid Y,Layer,Rotation\n")
    for ref, lib, name, val, pos, rot, nets, lcsc, comment in SMD:
        r = (rot + (180 if name.startswith("SOT-") else 0)) % 360
        f.write(f"{ref},{OX + pos[0]:.4f}mm,{-(OY + pos[1]):.4f}mm,Top,{r}\n")

rpt = stem + "-drc.rpt"
pcbnew.WriteDRCReport(board, rpt, pcbnew.EDA_UNITS_MILLIMETRES, True)
print("drc:", rpt)
