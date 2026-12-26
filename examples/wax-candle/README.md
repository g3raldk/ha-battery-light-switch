# Example: wax LED candle

A pillar candle printed in white PLA that looks like a wax candle burnt down a little: an uneven rim with drips, a printed flame on a clear LED, and a body that glows from inside and fades out towards the bottom. Inside sits the module of this repository on 3 × AA cells, so the candle switches, dims and flickers from Home Assistant.

<p align="center">
  <img src="images/candle-glow.png" height="420" alt="Light simulation of the candle in a dark room">
  <a href="https://g3rk.eu/media/wax-candle-video-en.mp4"><img src="images/video-poster.jpg" height="420" alt="Play the video (0:47, no sound)"></a>
</p>
<p align="center"><sub>Light simulation in a dark room, not a photo. Video (47 s, no sound): <a href="https://g3rk.eu/media/wax-candle-video-en.mp4">watch in English</a> · <a href="https://g3rk.eu/media/wax-candle-video-de.mp4">auf Deutsch ansehen</a></sub></p>

**Status:** built and in use, switched, dimmed and flickering from Home Assistant, with updates over Thread. The pictures are renders and a light simulation. German version: [README.de.md](README.de.md). Both guides as PDF: [English](wax-candle-guide.pdf), [German](wachskerze-anleitung.pdf).

| | |
| --- | --- |
| Size | Ø 82 to 86 mm, 152 mm high, flame up to 162 mm |
| Electronics | carrier board v7 with XIAO nRF52840, Thread |
| Light | LED 1 (5 mm, clear) in the flame, LED 2 (3 mm, diffused) lights the body, both warm white |
| Power | 3 × AA, no switch: the candle is switched from Home Assistant only |
| Battery life | at 3 hours a day with flicker 4 to 5 months at full brightness, 8 to 11 months at 50 % |

<p align="center">
  <img src="images/cutaway.png" width="720" alt="The candle cut open at the front, with all parts labelled">
</p>

## 1 Parts

Besides the module from this repository (the assembled carrier board v7, a XIAO nRF52840, a 4-pin screw terminal for J1 and a wire bridge in R5, see [Required parts](../../README.md#required-parts)), the candle needs only these parts:

| Part | Qty | Note |
| --- | --- | --- |
| LED 5 mm, clear, warm white, 20° | 1 | the flame; forward voltage about 3.0 to 3.4 V |
| LED 3 mm, diffused, warm white | 1 | lights the body |
| Resistor 150 Ω, ¼ W | 1 | for LED 1 (5 mm) |
| Resistor 390 Ω, ¼ W | 1 | for LED 2 (3 mm) |
| Battery holder 3 × AA with wires | 1 | open, 57 × 47 mm, 16.5 mm high with cells, two countersunk holes 32 mm apart |

For assembly you also need:

- 2 screws M3 × 16 (insert to shell) and 1 screw M3 × 10 (locks the board). Self-tapping screws for plastic or plain machine screws, both cut their thread in PLA.
- 2 countersunk screws M3 × 8 with nuts for the battery holder. The insert has the matching holes: 32 mm apart, across the cells. For a holder without holes, use thin double-sided tape of at most 0.3 mm. Foam tape is too thick, the cells would then touch the bottom lid.
- Thin stranded wire (at most 1.5 mm thick with insulation), heat-shrink tubing, two-part epoxy or hot glue.
- About 330 g white PLA and about 35 g black or dark PLA.

## 2 Printing

Every part comes in two forms, already in print position:

- **[`3mf/`](3mf/): projects for Bambu Studio** with all print settings, made for a Bambu Lab A1 with 0.4 mm nozzle and Bambu PLA Basic. Open the file, assign your filament, slice, print. The projects list more filaments than a part needs, because several were loaded in the printer; only the one assigned to the part is used.
- **[`stl/`](stl/): the bare parts** for other printers and slicers. Take the settings from section 2.1.

**Leave supports off everywhere:** the light chamber in the shell is closed all round, and you could not get supports out of it.

| File (`.3mf` and `.stl`) | Qty | Contains | Colour |
| --- | --- | --- | --- |
| `candle_insert` | 1 | insert with tower, deck and board rails | **black** or dark and opaque |
| `candle_light_sleeve_3x` | 1 | three light sleeves: loose, normal, tight | white |
| `candle_flame_tongues_thick_and_thin` | 1 | two flames: 0.84 mm wall and 0.45 mm wall | white |
| `candle_lid_bayonet` | 1 | bottom lid with bayonet lock and coin slot, about 20 g | white |
| `candle_shell` | 1 | shell, about 290 g, about 18 hours | white |

- The shell needs 100 % infill, otherwise the infill pattern shows in the wall when it glows. With 10 wall loops the glowing wall consists of loops only.
- The wall gets thicker towards the bottom (1.35 to 8.5 mm), so the light fades out evenly. Below the light chamber it stays about 7 mm thick down to the insert, so the dark parts inside do not show through in daylight. A white insert would carry light downwards, so print it dark.
- **Flames:** each one stands on a thin disc that keeps it on the bed; without it, the narrow foot broke loose during printing. So no brim. After printing, snap the disc off: it hangs on eight tabs that are only one layer thick. Trim what is left of the tabs, then clear the slot in the foot if it is stringy.
- Both flames fit the same light sleeve: the 0.84 mm wall glows more evenly, the 0.45 mm wall gives a brighter tip. Two wall loops suit both, only one line fits into the thin wall anyway.
- The three light sleeves are marked at the lower edge: 1 notch loose, 2 notches normal, 3 notches tight. Try them on the insert without the LED and keep the one that goes on with a firm push and stays on by itself.
- The lid clamps like a flat thread: two long hooks run up on two long lugs in the shell. Small deviations of the print only change how far it turns, between about 25° and 43°. If it turns up to the stop without clamping, or clamps much earlier, only the lid needs printing again: change `LID_GAP` in `source/model.py`, 0.1 mm less closes about 2° earlier.
- Print insert, light sleeve and flames first and try the board and the battery holder in them. If something does not fit, only a small part needs printing again, not the shell.

### 2.1 Print settings

These are the settings in the `3mf/` projects (Bambu Studio 2.9). Everything not listed stays as in the starting profile. Other slicers have the same settings under similar names.

| Setting | Shell | Flames | Light sleeve | Insert | Lid |
| --- | --- | --- | --- | --- | --- |
| **Quality:** starting profile | 0.12mm High Quality @BBL A1 | 0.08mm High Quality @BBL A1 | 0.20mm Standard @BBL A1 | 0.20mm Standard @BBL A1 | 0.12mm High Quality @BBL A1 |
| Layer height | 0.12 | 0.08 | 0.20 | 0.20 | 0.12 |
| Seam position | Back | Back | Aligned | Aligned | Aligned |
| Wall generator | Arachne | Arachne | Classic | Classic | Classic |
| Only one wall on top surfaces | off | off | on | on | on |
| Avoid crossing walls | on | on | off | off | off |
| **Strength:** wall loops | 10 | 2 | 2 | 3 | 4 |
| Sparse infill density | 100 % | 0 % | 0 % | 20 % | 40 % |
| Sparse infill pattern | Rectilinear | – | – | Grid | Gyroid |
| Infill/wall overlap | 100 % | 15 % | 15 % | 15 % | 15 % |
| **Speed (mm/s):** initial layer | 25 | 20 | 50 | 50 | 50 |
| Initial layer infill | 50 | 20 | 50 | 105 | 105 |
| Outer wall | 50 | 30 | 50 | 200 | 60 |
| Inner wall | 100 | 30 | 50 | 300 | 150 |
| Sparse infill | 100 | 30 | 50 | 270 | 180 |
| Internal solid infill | 100 | 30 | 50 | 250 | 180 |
| Top surface | 50 | 150 | 50 | 200 | 150 |
| Gap infill | 50 | 30 | 50 | 250 | 230 |
| Normal printing acceleration (mm/s²) | 4000 | 2000 | 6000 | 6000 | 4000 |
| Outer wall acceleration (mm/s²) | 2000 | 1000 | 5000 | 5000 | 2000 |
| **Others:** brim | inner only, 8 mm | none (disc in the model) | outer only, 3 mm | auto | auto |
| Supports | off | off | off | off | off |

Keep the layer heights of light sleeve and flames, their fit was tried with them. Leave X-Y compensation and elephant foot compensation as they are, otherwise the fits no longer match.

## 3 Wiring

<p align="center">
  <img src="images/wiring.svg" width="720" alt="Wiring: J1 of the board, 150 ohm for LED 1, 390 ohm for LED 2, battery holder 3 × AA">
</p>

| J1 | Wire |
| --- | --- |
| 1 BAT+ | red wire of the battery holder |
| 2 LIGHT+ | through 150 Ω to the long lead (+) of LED 1 and through 390 Ω to the long lead of LED 2 |
| 3 LIGHT− | short leads (−) of both LEDs |
| 4 BAT− | black wire of the battery holder |

R5 on the board is a wire bridge, because each LED has its own resistor. With fresh cells (4.8 V) 12 mA flow through LED 1 and about 5 mA through LED 2, without flicker at 100 %. The 390 Ω were chosen on the finished candle in a dark room, at 50 % brightness: with 150 Ω the body is too bright next to the flame, with 680 Ω it hardly glows. The long lead of an LED is plus; if it has been cut already, the minus side is the flat side of the rim.

## 4 Firmware

The candle runs the normal firmware of this repository with its own device file, [`wax-led-candle.yaml`](wax-led-candle.yaml). Compared with `lantern-balcony.yaml`, it switches dimming and effects on from the first start and starts with the effect "Candle normal", because bare LEDs hang on the module. Do this section before assembly, while the USB socket of the XIAO is easy to reach.

1. Follow [Flashing over USB](../../README.md#flashing-over-usb) in the main README, steps 1 to 3, but copy `wax-led-candle.yaml` instead of `lantern-balcony.yaml` to `/config/esphome/`. In it set `device_name`, `friendly_name` and `language`; `cells` stays at 3.
2. **The candle has no switch: take all cells out of the holder before plugging in USB.** Then flash as in steps 5 to 7 of the main README.
3. Leave the XIAO on USB. It joins the Thread network, and Home Assistant shows the candle as a new ESPHome device. Add it, then unplug USB.

After that first flash over USB, all further updates go over Thread with the candle closed: in the Device Builder, "Install" → "Wirelessly" (see [Updates over Thread](../../README.md#updates-over-thread-ota)). On this candle an upload took about 4 minutes and the restart about 40 seconds. Afterwards the candle is as it was before: off stays off, on comes back with the same brightness and effect.

| Entity | What it does |
| --- | --- |
| light (name of the device) | on, off, brightness and effects; the brightness follows the eye, 50 % looks about half as bright |
| Battery | battery level in percent, hourly; without cells it means nothing |
| Dimming and effects | on from the start, leave it on for this candle |
| Effect on switch-on | "Restore last" from the start: the candle comes on with the effect you chose last, the first time with "Candle normal" |
| After power-on | "On": the candle lights up by itself after a battery change (but not after an update) |
| five numbers "Flicker …" | act only on the effect "my settings:" |

| Problem | Remedy |
| --- | --- |
| "Validate" cannot find a file | the folder must be called exactly `battery_light_switch` and sit directly in `/config/esphome/` |
| Home Assistant does not find the candle | wait a few minutes; is `openthread_tlv` complete and from the preferred network? |
| The candle stays unavailable after several failed starts | ESPHome is in safe mode, with only Thread and updates running: press the reset button of the XIAO once or wait 5 minutes |
| "After power-on" has changed from "Restore last" to "On" after a battery change | Home Assistant took longer than "Fallback after" to reconnect: set a longer time there and choose "Restore last" again |
| On in Home Assistant, but one LED stays dark | LED reversed: the long lead goes through the resistor to J1 pin 2 |

## 5 Assembly

<p align="center">
  <img src="images/exploded.png" width="480" alt="All parts of the candle, pulled apart">
</p>

<p align="center">
  <img src="images/insert.png" width="720" alt="Insert from the front and the back, with board, LEDs and resistors">
</p>

1. **Prepare the threads:** screw each screw in once and take it out again (M3 × 10 into the rail, 2 × M3 × 16 into the shell).
2. **LED 2 (3 mm):** push it from above into the two holes in the middle of the tower. The long lead goes to the side of the USB socket.
3. **LED 1 (5 mm):** shorten the leads to about 8 mm, marking the long one first. Solder a thin stranded wire to each and insulate it with heat-shrink tubing. Pull both wires from above through the **light sleeve** until the LED sits straight on the tip with its rim. Test the LED briefly, then glue it in: two-part epoxy or a little hot glue into the hole around the leads. Keep the outside of the tip free of glue, the flame clamps there. Superglue can fog the clear lens.
4. **Push the light sleeve on:** lay the two wires into the grooves of the tower and push the sleeve down to the shoulder with a slight twist, holding it at its wide lower part. Then solder at the front of the tower: 150 Ω into the wire of the long lead of LED 1, 390 Ω into that of LED 2, none into the short ones. Insulate everything.

<p align="center">
  <img src="images/sleeve.png" width="720" alt="Light sleeve with LED 1 above LED 2">
</p>

5. **Battery holder:** hold it against the deck with its opening down and lead the wires through the hole opposite the USB side. Screw it on with 2 × M3 × 8 countersunk screws from below and nuts above the deck; the heads must sit flush in the holder. Do this before the board goes in, afterwards one nut is hard to reach.
6. **Board:** cut solder tips on the back shorter than 3 mm (there are 3.4 mm of room). Slide the board from above into the rails, terminal at the top, USB socket to the side. The rails take boards up to 21.5 mm wide and 1.9 mm thick. Screw in the M3 × 10; it locks the board.
7. **Wires** into J1 (section 3).
8. **Test run without the shell:** put the cells in. Both LEDs must flicker and switch from Home Assistant. Take the cells out again.
9. **Shell:** slide it from above over the insert; the funnel guides LED 1 through the opening in the wax floor. The insert goes in with 0.8 mm of play and can be turned; a small groove on the underside of each of the two long lugs in the shell shows where the two screw holes of the deck belong. Then screw in 2 × M3 × 16 from below, only until the insert sits firmly.
10. **Flame** last: push it from above over LED 1 and down until it rests on the wax floor. Two ribs in its foot clamp on the tip of the light sleeve, the slot lets the foot give a little. To take it off, pull it straight up.

<p align="center">
  <img src="images/fits.png" width="520" alt="Section through light sleeve and flame">
</p>

11. **Cells:** put them in and set the bottom lid into the shell, with its two hooks beside the long sides of the battery holder. It fits in two positions, half a turn apart. Turn it by about 35° with a coin in the direction of the arrow (clockwise, seen from below) until it clamps. To open it, turn it the other way. The closed lid sits inside the shell, the candle stands on the edge of the shell.

<p align="center">
  <img src="images/bottom.png" width="720" alt="Underside with and without the bottom lid">
</p>

## 6 Battery life

Calculated from the LED currents, for alkaline cells with 2,500 mAh, the effect "Candle normal" and 1 to 2 mA for the XIAO while the light is on.

| Brightness | 3 hours a day | 5 hours a day |
| --- | --- | --- |
| 100 % | 4 to 5 months | about 3 months |
| 50 % | 8 to 11 months | 5 to 7 months |

## Files

```
examples/wax-candle/
├── README.md, README.de.md    this guide in English and German
├── *.pdf                      the same as PDF
├── wax-led-candle.yaml        device file, goes next to battery_light_switch/
├── 3mf/                       the printed parts as Bambu Studio projects
├── stl/                       the same parts as bare STL
├── images/                    pictures of the guide, German ones in images/de/
└── source/                    scripts for the printed parts and the PDFs
```

The parts come from `source/model.py` (with `wax.py` for the wax surface and `flame.py` for the flame): `python3 model.py` in `source/` writes all five STL files into `source/stl/`. It needs numpy, scipy, scikit-image, trimesh and manifold3d. The pictures are renders of these parts; the light simulation assumes typical values for white PLA.

The candle is under the same licenses as the rest of the repository: the device file under MIT, the printed parts, their scripts, the guide and the pictures under CC BY-NC-SA 4.0.
