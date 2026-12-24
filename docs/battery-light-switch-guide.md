# HA Battery Light Switch

*As of 24 December 2026 · board v7 · ESPHome 2026.12 · running in the wax LED candle on 3 × AA cells, with updates over Thread*

A small Thread switch module for battery-powered lights in Home Assistant (HA): retrofit it into a light you bought, or use it as the control of your own LED project. It switches the light, dims bare LEDs, lets them flicker like a candle and reports the battery level. At rest the module draws so little current that on its own it would run for years on two AA cells.

## 1 Principle of operation

- A Seeed Studio XIAO nRF52840 with ESPHome works as a Thread end device (MTD, minimal Thread device) in the network of your OpenThread Border Router (OTBR). It sleeps almost all the time and asks twice a second whether a command is waiting.
- HA adds it like any ESPHome device, through the ESPHome integration. It is not a Matter device and needs no pairing: the dataset of the Thread network is built into the firmware.
- An N-channel MOSFET (metal-oxide-semiconductor field-effect transistor) switches the minus line of the light, dimmed and with candle flicker if you like.
- The module runs from the batteries of the light. A low-dropout (LDO) regulator on the board turns them into 3.3 V for the XIAO, a voltage divider measures the battery voltage. So the battery level honestly shows when the light will go dark.
- One board and one firmware for 2, 3 and 4 cells: no wire, no jumper. The number of cells is `cells` in the device file and only affects the level in percent.
- The module sits between battery holder and light, connected through the terminal J1. The switch S2 of the light stays the main switch for light and module.
- JLCPCB makes the board and solders all SMD (surface-mounted device) parts. You only solder the XIAO on pin headers, J1 and R5.

| Cells | Batteries | Voltage | 0 % / 100 % |
| --- | --- | --- | --- |
| 2 | 2 × AA or 2 × LR14 (C) | 2.2–3.2 V | 2.2 V / 3.0 V |
| 3 | 3 × AA | 3.3–4.8 V | 3.3 V / 4.5 V |
| 4 | 4 × AA | 4.4–6.4 V | 4.4 V / 6.0 V |

**Example build:** a wax LED candle printed in PLA, with two bare LEDs and the module on 3 × AA cells. STL files, device file and its own guide in English and German are in `examples/wax-candle/` of the repository.

> **Before flashing, always take the batteries out of the battery holder. Never plug in USB while batteries are in the light.** Otherwise, with 2 cells, current flows from USB back through the regulator into the alkaline cells, and they can leak. Switching S2 off also disconnects the module, but with a switch it is easy to get it wrong.

## 2 Requirements and notes

### Requirements

- ESPHome with OpenThread on nRF52, as the ESPHome Device Builder app in HA (built with 2026.11.2, 2026.12.1 and 2026.12.2).
- A Thread network with an OpenThread Border Router in HA, and IPv6 between HA and the Thread network. The module registers with the border router, and HA finds it in the home network that way.
- ESPHome downloads the external component `nrf52_low_power` (version v0.4.1-nrf52) from GitHub while building.
- An original Seeed Studio XIAO nRF52840 (not the Sense variant) with the Adafruit UF2 bootloader it ships with. The YAML setting `board: xiao_ble` relies on its pin assignment.
- Soldering iron, flux, multimeter. No SMD soldering needed.

### Notes

- S2 stays the main switch. When it is off, the module is unavailable in HA. That is intended, for example to store the light out of season. With "After power-on: On" (default), S2 switches the light on even without HA.
- Without the module the light stays dark. To run it without the module, connect wire 1 to 2 and wire 3 to 4.
- If the battery holder contains electronics (timer, flash modes), put J1 between S2 and these electronics. The lead to the LEDs may be pulsed or reversed in polarity.
- With 2 cells the battery voltage is below 3.3 V. The regulator then passes it to the XIAO with almost no loss; the nRF52840 works from 1.7 V.
- The first flash goes over USB, later updates over Thread (see frequently asked questions). Keep the USB socket of the XIAO accessible anyway: a new Thread network or an update that leaves the module unreachable needs USB.
- The regulator input takes up to 12 V, so 4 lithium cells (up to 7.2 V) work too; the battery level is set up for alkaline cells.
- Do not enable `logger` for battery operation. For commissioning on USB, uncomment the lines for `nrf52_low_power` (`disable_usb_uart: false`) and `logger` at the end of the device file, and comment them out again afterwards.
- `reboot_timeout: 0s` keeps the module from restarting when HA is gone for a while (update, restart). Otherwise it would restart after 15 minutes and switch the light off.

### Standby current and battery life

- The module asks the Thread router every 500 ms, and while the light is off the main loop runs every 100 ms: a calculated 50 to 60 µA. Two alkaline AA cells hold about 2,500 mAh at such a small current: 2,500 mAh ÷ 0.055 mA ≈ 45,000 hours, so **about 5 years** for the module alone.
- With 3 or 4 cells it lasts as long: the cells are in series, and the linear regulator draws the same current from all of them.
- While the light is on, the LEDs need far more: a string with 20 mA uses as much in 10 seconds as the module in an hour.
- **Power-saving variant, about 9 years:** with `poll_period: 1s` and `idle_loop_ms: "1000"` in the device file (prepared there), switching on takes up to 2 s and switching off up to 1 s. A comparable nRF52840 Thread build was measured at 29 µA with these settings; according to their datasheets the regulator and the battery divider of this board add about 3 to 4 µA, so expect about 30 to 35 µA. That is 2,500 mAh ÷ 0.032 mA ≈ 78,000 hours, about 9 years. Alkaline cells age over such a time, so the batteries rather than the module set the limit.
- To measure the standby current of your own module, put a multimeter in the µA range in series with the battery.

## 3 The board

Board "Battery Light Switch v7", 29.5 × 21.2 mm, 2 layers. The XIAO sits on pin headers, with all SMD parts under it: regulator U2 with C2 and C3, battery divider R3, R4 and C4 at D1, MOSFET Q1 with the gate resistor R6 at D0. On the right the terminal J1 and R5 in the LIGHT+ line. The bottom side is a ground plane; under the antenna end of the XIAO there is no copper. The pin assignment of J1 is printed above it and stays readable with the terminal soldered in.

![Schematic of the board v7. All ground symbols are GND.](schematic.png)

![Bottom side of the board, seen from below: pin assignment of J1 and a note on R5](../carrier/images/board-bottom.png)

## 4 Parts

### Hand-soldered parts, per module

| Ref | Part | Type | Qty | Note |
| --- | --- | --- | --- | --- |
| – | Board Battery Light Switch v7 | 29.5 × 21.2 mm, 2 layers, SMD parts assembled by JLCPCB | 1 | Ordering: see section 7. |
| U1 | Microcontroller | Seeed Studio XIAO nRF52840 (102010448) | 1 | Only the original from Seeed, not Sense. Also available with the pin headers already soldered on. |
| – | Pin headers for U1 | 7-pin, 2.54 mm pitch | 2 | Usually come with the XIAO. The plastic strip has to be about 2.5 mm high, the SMD parts sit underneath. |
| J1 | 4-pin screw terminal or 4-pin JST-XH header, straight | screw terminal 2.54 mm pitch (flat pins 0.8 × 0.5 mm) or XH 2.50 mm pitch | 1 | The footprint takes both. Screw terminal: clamp the wires in directly, handy for retrofits. XH: the light gets the matching plug, so the module can be unplugged, handy for your own builds. |
| R5 | Wire bridge or resistor | through-hole, lying, 10.16 mm pitch | 1 | Normally a wire bridge (a cut-off resistor lead does the job). A series resistor only for bare LEDs, see section 6. |

### Assembled by JLCPCB

| Ref | Part | Type | Package | LCSC | Note |
| --- | --- | --- | --- | --- | --- |
| Q1 | N-channel MOSFET | IRLML6244TRPBF | SOT-23 | C143946 | Switches the minus line of the light, gate at D0. Extended part. |
| U2 | 3.3 V regulator | HT7333-A (UMW) | SOT-89-3 | C347191 | Input up to 12 V, quiescent current 2 to 3 µA according to the datasheet. Supplies the XIAO at 3V3. Extended part. |
| C2, C3 | Capacitor 10 µF | 25 V, X5R | 0805 | C15850 | Input and output of U2. |
| R3 | Resistor 2 MΩ | 1 % | 0603 | C22976 | Upper part of the divider at D1. |
| R4 | Resistor 1 MΩ | 1 % | 0603 | C22935 | Lower part of the divider. |
| C4 | Capacitor 100 nF | 50 V, X7R | 0603 | C14663 | Parallel to R4, gives the measurement its charge at the high-impedance divider. |
| R6 | Resistor 1 MΩ | 1 % | 0603 | C22935 | Holds the gate of Q1 low while the XIAO starts, so the light does not flash at power-on. |

## 5 Assembly and wiring

![Board v7: assembly and wiring for 2, 3 or 4 cells](wiring.png)

1. **XIAO:** put the two pin headers into the board and the XIAO on top, the USB socket towards the print "USB". The plastic strips hold the XIAO about 2.5 mm above the SMD parts. Solder all 14 pins on top of the XIAO and under the board (with headers already on the XIAO, only under the board). Trim the pins that stick out at the bottom.
2. **R5:** a wire bridge if the light keeps its electronics or its resistors (normal case). A series resistor instead of the bridge if bare LEDs without a resistor hang on J1 (section 6). Without R5 the light stays dark.
3. **J1** last: the screw terminal with the wire entries to the right towards R5 (print "Wires >"); on the XIAO side there is no room for wires. Or a straight JST-XH header. Pin 1 is at the top towards the USB end (on the bottom the square pad). Pin assignment: 1 BAT+ (S2), 2 LIGHT+, 3 LIGHT−, 4 BAT−.
4. **Check:** there must be no short between J1 pin 1 and pin 4. In the ohm range the reading rises slowly because of the capacitors; that is fine. First test with a power supply or a battery at J1 pin 1 (+) and pin 4 (−), USB not plugged in: pin 3V3 of the XIAO shows about 3.3 V, with 2 cells just under the battery voltage.
5. **In the light,** cut the lead to the LEDs after S2, both wires. Then clamp four wires into J1: 1 from S2 (battery + after the switch), 2 to light +, 3 to light −, 4 from the minus of the last cell. In your own build: battery holder to 1 and 4, LEDs to 2 and 3.
6. **S2** stays the main switch. Off, module and light are without power; on, the module switches the light on at once with "After power-on: On", even without HA.

Do not mount the board on metal, or the radio range suffers.

## 6 Series resistor R5

R5 sits in the LIGHT+ line (J1 pin 1 to pin 2). **A wire bridge is the normal case:** a bought light keeps its electronics or resistors, and many LED strings have a resistor in the battery box. **A series resistor** only goes in when bare LEDs without a resistor hang on J1, for example in your own build or after removing the original electronics. Without either, the light stays dark.

**How to calculate it:** R5 = (battery voltage − LED voltage) ÷ current. Take the voltage of fresh cells (1.5 V per cell), the typical LED voltage and the current you want; then round up to the next standard value (E12: 10, 12, 15, 18, 22, 27, 33, 39, 47, 56, 68, 82, ×10, ×100), which gives slightly less current. Power: P = current² × R5. Every case below stays under 0.1 W, so an ordinary 1/4 W resistor (10.16 mm pitch) fits. The MOSFET adds no noticeable voltage drop, and dimming or the candle effect do not change the value.

| LED colour | LED voltage | Current per LED |
| --- | --- | --- |
| red | 1.8–2.1 V, calculate with 2.0 V | 3 or 5 mm LEDs: 5–10 mA is bright enough for decoration (20 mA is the maximum) |
| yellow, orange, amber | 2.0–2.2 V, calculate with 2.1 V | as above |
| green, blue, white, warm white | 2.8–3.3 V, calculate with 3.0 V | as above; micro LEDs in wire strings: 1–5 mA each |

**Combinations:** LEDs **in series** add their voltages and share one current; the battery has to stay clearly above the sum, otherwise they go dark long before the batteries are empty. LEDs **in parallel** share the voltage and add their currents; one common R5 only works for LEDs of the same type, otherwise give each LED its own resistor and keep R5 as a bridge. **Series strings in parallel** combine both.

| Batteries | LEDs | Wiring | LED voltage | Current | R5 = (battery − LED) ÷ current | Pick | Power |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 × AA, 3.0 V | 1 red | single | 2.0 V | 10 mA | (3.0 − 2.0) ÷ 0.010 = 100 Ω | 100 Ω | 0.01 W |
| 2 × AA, 3.0 V | 1 warm white | single | 3.0 V | – | no voltage left for a resistor | bridge | – |
| 3 × AA, 4.5 V | 1 warm white | single | 3.0 V | 10 mA | (4.5 − 3.0) ÷ 0.010 = 150 Ω | 150 Ω | 0.02 W |
| 3 × AA, 4.5 V | 3 warm white | parallel | 3.0 V | 3 × 10 = 30 mA | (4.5 − 3.0) ÷ 0.030 = 50 Ω | 56 Ω | 0.04 W |
| 3 × AA, 4.5 V | wire string, 20 micro LEDs | parallel | 3.0 V | 20 × 3 = 60 mA | (4.5 − 3.0) ÷ 0.060 = 25 Ω | 27 Ω | 0.08 W |
| 3 × AA, 4.5 V | 2 red | series | 2 × 2.0 = 4.0 V | 10 mA | (4.5 − 4.0) ÷ 0.010 = 50 Ω | 56 Ω | < 0.01 W |
| 4 × AA, 6.0 V | 1 warm white | single | 3.0 V | 15 mA | (6.0 − 3.0) ÷ 0.015 = 200 Ω | 220 Ω | 0.04 W |
| 4 × AA, 6.0 V | 1 red | single | 2.0 V | 10 mA | (6.0 − 2.0) ÷ 0.010 = 400 Ω | 470 Ω | 0.03 W |
| 4 × AA, 6.0 V | 2 red | series | 4.0 V | 10 mA | (6.0 − 4.0) ÷ 0.010 = 200 Ω | 220 Ω | 0.02 W |
| 4 × AA, 6.0 V | 2 strings of 2 red | series, 2 in parallel | 4.0 V | 2 × 10 = 20 mA | (6.0 − 4.0) ÷ 0.020 = 100 Ω | 100 Ω | 0.04 W |

Remarks on the table: white LEDs on 2 cells run on a bridge, bright with fresh cells, but they soon get dimmer; for white or blue, 3 cells are the better choice. With 2 red LEDs in series on 3 cells only 0.5 V is left, and they dim early as the batteries drain. In general the current falls as the batteries empty; the more volts left over the resistor, the more even the brightness.

## 7 Ordering the board

Production files in the folder `carrier/` of the repository: `battery-light-switch-v7-gerber.zip` (Gerber and drill data), `battery-light-switch-v7-BOM.csv` (bill of materials), `battery-light-switch-v7-CPL.csv` (component placement list) and the KiCad project in `carrier/kicad/` (KiCad 7 or later).

1. Upload `battery-light-switch-v7-gerber.zip` at jlcpcb.com. Settings: FR-4, 2 layers, 1.6 mm, 5 boards (or more), surface finish "LeadFree HASL".
2. "Mark on PCB": leave it at "Remove Mark" (preselected). JLCPCB no longer prints an order number, so the board has no `JLCJLCJLCJLC` placeholder. Leave the other options as preselected.
3. Switch on "PCB Assembly": PCBA Type "Economic", Assembly Side "Top Side", PCBA Qty as many as boards.
4. "Tooling holes": "Added by JLCPCB". Check in the preview that none hits a pad. "Confirm Parts Placement": "Yes"; JLCPCB then sends the placement for approval before production.
5. "NEXT" on the right, check the board view, "NEXT" again. On the following page upload `battery-light-switch-v7-BOM.csv` and `battery-light-switch-v7-CPL.csv`, then "Process BOM & CPL". JLCPCB shows six BOM lines with eight parts, all with their LCSC part numbers; U2 and Q1 are extended parts. For Q1 and U2 JLCPCB adds a few spare pieces; that is normal.
6. Check the rotation in the placement preview. **Q1:** the single pin (drain) at the top towards the USB end, the other two at the bottom. **U2:** the wide tab at the top towards the USB end, the three legs at the bottom, pin 1 (GND) on the left. If a part is rotated wrongly, turn it by 180° there. Capacitors and resistors are right either way round.
7. Choose a matching "Product Description", "Save to Cart", and choose the shipping method at checkout.
8. After ordering, confirm the placement in the DFM (design for manufacturing) analysis under "Order History", otherwise production waits.

**Cost** (December 2026, example: 5 boards to Austria, prices without tax):

| Item | Price |
| --- | --- |
| 5 boards | €4.71 |
| Assembly of all SMD parts on 5 boards, parts included | €17.94 |
| Shipping "Global Standard Direct Line", 10 to 12 working days | US$1.50 (special offer, normally US$6.29) |
| Import VAT (20 % in Austria), collected by JLCPCB at checkout | about €5 |
| EU flat customs duty since 1 July 2026, paid to the carrier on import | €3 per item category |
| EU handling fee | about €2 |
| **Total** | **about €35, so about €7 per assembled board** |

With express shipping (DHL about US$23) and the carrier's fee for advancing the duty, expect €12 to €14 per board. On top of the board, each light needs the XIAO nRF52840 (about €10 to €15) and a screw terminal or JST-XH header (under €1).

## 8 Firmware: secrets, flashing and adding to HA

### Secrets in secrets.yaml

- `openthread_tlv`: the active dataset of your Thread network as a hex string. In HA open Settings → Devices & services → Thread, your preferred network, network information. Among other things it holds the network name, PAN ID, channel and network key, so it belongs in `secrets.yaml` only. The compiled `.uf2` file contains it too, so do not share that file.
- `api_encryption_key`: 32 bytes as Base64, for example from `openssl rand -base64 32`. This is the only "code" HA asks for when adding the device. All lights can share it.

### Building, flashing and adding the firmware

1. In the ESPHome Device Builder, click "Secrets" at the top right and add `openthread_tlv` and `api_encryption_key` (template: `firmware/secrets.example.yaml`).
2. Once: copy the folder `battery_light_switch/` with `base.yaml`, `candle.h`, `names_de.yaml`, `names_en.yaml` and the subfolder `components/xiao_ota_fix/` into the ESPHome folder, for example with the File editor, the Samba share or Studio Code Server, to `/config/esphome/battery_light_switch/`. The Device Builder cannot create the subfolder itself, and it does not show files in subfolders as devices.
3. For each light, copy the device file `lantern-balcony.yaml` into the ESPHome folder and name it after the light, for example `garden-lantern.yaml`. In it set `language` (`"en"`: entity names "Battery", "Battery voltage" …; `"de"`: German), `device_name` (host name, lower case with hyphens, for example `garden-lantern`), `friendly_name` (name in HA, for example "Garden lantern") and `cells` (the number of batteries of the light). The entity IDs follow the name: `light.garden_lantern`, `sensor.garden_lantern_battery` and so on. Changing the language later gives new entities in HA.
4. Reload the Device Builder in the browser. The light appears as a new device and shows as offline until the module runs. In its menu (⋮), "Validate" checks the configuration.
5. In the menu of the device: "Install" → "Manual download". If it asks for a format, pick the `.uf2` file. The first build downloads the Zephyr toolchain and takes several minutes.
6. **Take the batteries out of the battery holder.** Then connect the XIAO to the computer with a USB-C data cable (charge-only cables do not work) and double-press the tiny reset button next to the USB socket quickly. A USB drive appears, named "XIAO-SENSE", "XIAO-BOOT" or "XIAO BLE" depending on the bootloader. If none appears, double-press again a little faster.
7. Copy the `.uf2` file onto that drive. **Copying is the flashing:** the bootloader writes the file into memory, the drive disappears by itself and the XIAO starts the new firmware. A message that the drive was not ejected properly is normal. Do not unplug while copying.
8. Unplug USB promptly: the new firmware starts at once and switches the light on. While USB is plugged in, the light may glow faintly, powered from USB backwards through the regulator.
9. Put the batteries back in and switch S2 on. There is no pairing mode: the XIAO joins the Thread network at once and registers with the border router. HA reports a new ESPHome device; add it and enter the `api_encryption_key`. From then on the module reconnects by itself after a battery change or switching S2 off and on.
10. After a change to the YAML, install it over Thread: in the menu of the device "Install" → "Wirelessly". The batteries stay in, the upload takes about 4 minutes. Do not press reset or change the batteries during the upload and for two minutes after the restart. Afterwards the light is as it was before the update. "Logger is not configured!" at the end is not a failure: this firmware has no log. HA keeps the device as long as `device_name` and key stay the same.

## 9 Entities in Home Assistant

The light takes the name of the device (`friendly_name`), the other entities add their own name to it. A light named "Garden lantern" becomes `light.garden_lantern`, `sensor.garden_lantern_battery` and so on.

| Kind | Name (en) | Name (de) | Range, default | Function |
| --- | --- | --- | --- | --- |
| light | name of the device | Name des Geräts | on/off, brightness, effect | Switches the light. Effects: "None" (no effect), five candles and "my settings:", see "Candle effects" below. Brightness and effects only work with "Dimming and effects" on. |
| sensor | Battery | Batterie | 0–100 % | Battery level from the battery voltage and `cells` in the device file: 0 % at 1.1 V per cell, 100 % at 1.5 V per cell. Hourly. |
| sensor | Battery voltage | Batteriespannung | V | Measured battery voltage (divider R3/R4 at D1). Hourly. |
| switch | Dimming and effects | Dimmen und Effekte | off | Off: the light only switches on and off, at full voltage without PWM; for lights with their own electronics. On: dimming and candle effects possible. An effect only runs when it is picked. |
| select | Effect on switch-on | Effekt beim Einschalten | Off / five candles / "my settings:" / Restore last, Off | The effect the light starts with whenever it is switched on without an effect of its own, also from an automation or with S2. Restore last: the effect chosen last for the light, also after a battery change. Only with "Dimming and effects" on. |
| number | Flicker strength | Flackern-Stärke | 0–100 %, 40 % | Only for "my settings:". How far the brightness swings around the base level. |
| number | Flicker jitter | Flackern-Unruhe | 5–100 %, 20 % | Only for "my settings:". Low is calm and slow, high is jumpy. |
| number | Flicker speed | Flackern-Tempo | 25–400 %, 100 % | Only for "my settings:". How often the flame picks a new target; 100 % means every 90 to 240 ms. |
| number | Flicker dip frequency | Flackern-Einbruchhäufigkeit | 0–30 %, 6 % | Only for "my settings:". Probability of a short dip per new target; 4 to 12 % is already clearly visible. |
| number | Flicker dip depth | Flackern-Einbruchtiefe | 0–100 %, 50 % | Only for "my settings:". How far a dip lowers the brightness. |
| select | After power-on | Nach dem Einschalten | On / Restore last, On | What happens when the module gets power (S2 on, battery change). On: light on at once, S2 works as a normal switch. Restore last: last state; if the light was off and HA does not connect within "Fallback after", it switches on and the select jumps to "On". After a firmware update neither applies: the light comes back as it was before, with brightness and effect. |
| number | Fallback after | Rückfall nach | 10–120 s, 60 s | Time to wait for HA with "After power-on: Restore last". In the wax LED candle HA was back about 40 s after a battery change; set more if it takes longer in your network. |

All settings from "Dimming and effects" on are configuration entities of the device in HA. The module stores them in its own flash (changes after at most 10 s), so they also apply without a connection to HA and after a battery change. The start values are substitutions in `battery_light_switch/base.yaml`.

### Candle effects

Five candles are preset, from calm to windy. The sixth entry, "my settings:", follows the five numbers "Flicker …"; their start values equal "Candle normal". Every preset can be set exactly with these numbers, so a preset is a good starting point for a candle of your own. The flame swings around about 40 to 50 % of the light that the LEDs give without an effect at the same brightness; for a brighter candle, set a higher brightness.

| Effect | Flicker strength | Flicker jitter | Flicker speed | Flicker dip frequency | Flicker dip depth |
| --- | --- | --- | --- | --- | --- |
| Candle calm | 15 % | 10 % | 50 % | 1 % | 25 % |
| Candle gentle | 25 % | 15 % | 75 % | 3 % | 35 % |
| Candle normal | 40 % | 20 % | 100 % | 6 % | 50 % |
| Candle lively | 50 % | 30 % | 150 % | 9 % | 55 % |
| Candle windy | 65 % | 50 % | 225 % | 15 % | 65 % |
| my settings: | numbers | numbers | numbers | numbers | numbers |

![The five presets, simulated with the same steps as the firmware.](candle-presets.png)

## 10 Frequently asked questions

**Do I need to build anything differently for 2, 3 or 4 cells?**\
No. Board, assembly and firmware are the same. Set `cells` in the device file, that is all. A wrong value does no harm, it only makes the percentage wrong; correcting it means flashing again.

**Is it a Matter device? Is there a pairing mode?**\
No and no. Thread is only the radio here; on top of it runs the normal ESPHome API, as with other ESPHome devices over WiFi. The dataset of the Thread network is compiled into the firmware, so the module joins at its first start and remembers the network. When adding it, HA only asks for the API key.

**What happens if the border router is set up anew?**\
The module stays in the old network. Put the new dataset into `secrets.yaml`, add `force_dataset: true` under `openthread:` and flash once more.

**How fast does the light react?**\
Switching on takes at most about 0.6 s, switching off and dimming at most about 0.5 s, about half of that on average. A command waits for the next poll at the Thread router (`poll_period: 500ms`) and, while the light is off, also for the next run of the main loop (`idle_loop_ms: "100"`); incoming data does not wake the loop on the nRF52. With the power-saving variant (section 2) up to 2 s and 1 s.

**Can the firmware be updated over the air (OTA)?**\
Yes, over Thread, after the first flash over USB: in the Device Builder "Install" → "Wirelessly". ESPHome sends the image with MCUmgr; the first install also writes MCUboot as a second stage after the Adafruit bootloader, which keeps two firmware slots. An image may have up to 389,120 bytes, the firmware takes about 385,000 to 387,000; should a later ESPHome version need more than that, the build stops with an error and the light keeps its old firmware. For the XIAO, ESPHome needs two fixes, both in the component `components/xiao_ota_fix/` in the package folder: without it the build stops with "undefined node label 'reserved_partition_0'", and the module would restart in a loop because the receiver for the updates has too little stack (details in the README of the repository). The new firmware confirms itself after one minute of running; if it crashes before that, the module goes back to the old one. After a new Thread network (new dataset) or if an update leaves the module unreachable, flash over USB again. Tested on a module with ESPHome 2026.12.2.

**What can be done if the module stays unavailable after several failed starts?**\
After ten failed starts ESPHome goes into safe mode, with only Thread and updates running, so HA cannot connect. Press the reset button once or wait 5 minutes, then it starts normally. A new firmware can be installed over Thread in safe mode, too.

**Can I copy the .uf2 file in the terminal?**\
Yes. On a Mac, find the drive name with `ls /Volumes`, then for example `cp ~/Downloads/garden-lantern.uf2 /Volumes/XIAO-SENSE/` (adjust file and drive names).

**How accurate is the battery voltage?**\
R3 and R4 have 1 % tolerance, so the measurement is within about 2 %. Compare it once with a multimeter at J1 pin 1 and pin 4 and adjust `battery_factor` in the device file: new factor = 3.0 × (multimeter ÷ displayed).

**Can the light flicker like a candle?**\
Yes. Switch on "Dimming and effects" and pick one of the candles for the light (section 9, "Candle effects"), or set a candle under "Effect on switch-on"; with "Restore last" the light comes on with the candle you chose last. D0 drives the MOSFET with PWM (pulse-width modulation, 2 kHz) for this. Flicker and dimming only for LEDs without their own electronics.

**Can I dim without an effect?**\
Yes. Switch on "Dimming and effects", leave the effect of the light at "None" and "Effect on switch-on" at "Off" (both are the defaults). The module never starts an effect by itself. "None" is the built-in ESPHome entry for "no effect".

**Where do I change the running effect?**\
In the dialog of the light: tap its name (not the switch), then the effect symbol below the brightness slider. "Effect on switch-on" only takes effect the next time the light is switched on.

**How does the brightness slider work?**\
It follows the eye, with and without an effect: 50 % looks about half as bright as 100 %, although the LEDs then give only a quarter of the light and draw a quarter of the current. At 1 % they still glow. The curve is `dim_curve()` in `candle.h`.

**Does the light come on without HA?**\
Yes, with "After power-on: On" (default) it switches on as soon as S2 is on. With "Restore last" the module only waits if the light was off last, and after "Fallback after" it switches on even without HA.

## Appendix – Firmware files

The files are in the folder [`firmware/`](../firmware/) of the repository: the device file `lantern-balcony.yaml` and the package `battery_light_switch/` with `base.yaml`, the candle effect `candle.h`, `names_de.yaml` and `names_en.yaml`.

<!-- firmware-listing -->
