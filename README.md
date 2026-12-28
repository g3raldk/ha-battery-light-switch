# HA Battery Light Switch

<p>
  <a href="https://esphome.io"><img src="https://img.shields.io/badge/ESPHome-2026.12-3D7DD8?logo=esphome&amp;logoColor=white" alt="ESPHome: 2026.12"></a>
  <a href="#communication-with-home-assistant"><img src="https://img.shields.io/badge/Thread-sleepy%20end%20device-3D7DD8" alt="Thread: sleepy end device"></a>
  <a href="#home-assistant"><img src="https://img.shields.io/badge/Home%20Assistant-ESPHome%20API-3D7DD8?logo=homeassistant&amp;logoColor=white" alt="Home Assistant: ESPHome API"></a>
  <a href="#esphome"><img src="https://img.shields.io/badge/API-local%20%C2%B7%20encrypted-3D7DD8" alt="API: local · encrypted"></a>
  <a href="#updates-over-thread-ota"><img src="https://img.shields.io/badge/updates-over%20Thread-3D7DD8" alt="updates: over Thread"></a><br>
  <a href="#required-parts"><img src="https://img.shields.io/badge/MCU-XIAO%20nRF52840-D97757" alt="MCU: XIAO nRF52840"></a>
  <a href="#battery-life-and-switching-times"><img src="https://img.shields.io/badge/standby-~50%20%C2%B5A%20(calculated)-D97757" alt="standby: about 50 µA (calculated)"></a>
  <a href="#battery-life-and-switching-times"><img src="https://img.shields.io/badge/batteries-2%E2%80%934%20%C3%97%20AA-D97757" alt="batteries: 2–4 × AA"></a>
  <a href="#costs"><img src="https://img.shields.io/badge/assembled%20board-~%E2%82%AC7%20delivered-D97757" alt="assembled board: about €7 delivered"></a>
  <a href="carrier/"><img src="https://img.shields.io/badge/carrier%20board-KiCad%20%C2%B7%20SMD%20by%20JLCPCB-D97757?logo=kicad&amp;logoColor=white" alt="carrier board: KiCad · SMD by JLCPCB"></a><br>
  <a href="#license"><img src="https://img.shields.io/badge/firmware-MIT-2E9D57" alt="firmware: MIT"></a>
  <a href="LICENSE-CC-BY-NC-SA-4.0.txt"><img src="https://img.shields.io/badge/hardware%20%26%20docs-CC%20BY--NC--SA%204.0-2E9D57?logo=creativecommons&amp;logoColor=white" alt="hardware & docs: CC BY-NC-SA 4.0"></a>
  <img src="https://img.shields.io/badge/status-running%20on%20hardware-2E8B57" alt="status: running on hardware">
  <a href="docs/battery-light-switch-guide.pdf"><img src="https://img.shields.io/badge/guide-PDF%20%C2%B7%20EN%20%C2%B7%20DE-6B7480" alt="guide: PDF · EN · DE"></a>
  <a href="#example-wax-led-candle"><img src="https://img.shields.io/badge/example-wax%20LED%20candle-6B7480" alt="example: wax LED candle"></a>
</p>

A small Thread switch module for battery-powered lights, for Home Assistant. Put it into a light you already own, or build it into your own LED project from the start, like the [wax LED candle](#example-wax-led-candle) below. It switches the light, dims bare LEDs and lets them flicker like a candle, and reports the battery level, while drawing so little current that the module alone would run for years on two AA cells.

<p align="center">
  <img src="carrier/images/board-assembled.png" width="560" alt="The carrier board as JLCPCB delivers it, with all SMD parts soldered">
</p>
<p align="center"><sub>The board as JLCPCB delivers it: all SMD parts soldered (a drawing, not a photo). The XIAO goes on top of them on pin headers.</sub></p>

**Status:** running on hardware. The carrier board v7, made and assembled by JLCPCB, runs in the wax LED candle shown below: two LEDs on 3 × AA cells, switched, dimmed and flickering from Home Assistant over Thread, and new firmware arrives over Thread as well. The firmware builds with ESPHome 2026.11.2, 2026.12.1 and 2026.12.2 in both languages; the module runs with 2026.12.2. Standby current and runtimes below are calculated.

**Build and setup guide:** [PDF](docs/battery-light-switch-guide.pdf) or [Markdown](docs/battery-light-switch-guide.md), in German [PDF](docs/de/battery-light-switch-anleitung.pdf) or [Markdown](docs/de/battery-light-switch-anleitung.md). It covers parts, ordering, assembly, wiring, series resistors for bare LEDs, flashing and all settings, with the firmware files as appendix.

## Required parts

Per light, nothing more than this:

1. **The assembled carrier board** from JLCPCB, all SMD parts already soldered ([what it costs](#costs), [how to order](#ordering-the-boards)).
2. **A Seeed Studio XIAO nRF52840** (the original from Seeed), with its two 7-pin headers, which usually come with it.
3. **One connector for J1**, whichever suits the light:
   - a **4-pin screw terminal** with 2.54 mm pitch: the four wires are clamped in directly, no crimping. Handy for retrofits.
   - a **4-pin JST-XH header** (2.50 mm): the light gets the matching plug with wires, so the module can be unplugged. Handy for your own builds.
4. **R5, only if needed:** in the normal case a wire bridge (a cut-off resistor lead does the job). A series resistor goes there only when bare LEDs without their own resistor hang directly on the module ([how to pick it](#r5-wire-bridge-or-series-resistor)).

You solder the XIAO on its headers, J1 and R5, all through-hole. No other parts, no SMD soldering. For flashing you need a USB-C data cable; in Home Assistant a Thread border router (see [below](#home-assistant)).

## What it does

- **Switch from Home Assistant:** on and off for lights that run on 2, 3 or 4 AA cells in series (2.0 to 6.4 V). A MOSFET switches the minus line of the light.
- **Retrofit or new build:** in a bought light the module sits between battery holder and LEDs, and the light keeps its own electronics and switch. In your own project it is the whole control: battery holder in, LEDs out.
- **Very low standby current:** the XIAO runs as a Thread sleepy end device. Calculated 50 to 60 µA with the default settings, about 30 µA in the power-saving variant ([battery life](#battery-life-and-switching-times)).
- **Quick enough for a tap in the app:** on within about 0.6 s, off within about 0.5 s.
- **Candle flicker for bare LEDs:** dimming and candle effects: five presets from calm to windy and “my settings:” with adjustable strength, jitter, speed and short dips. Off by default, because lights with their own electronics only know on and off. With dimming on, no effect runs unless you pick one.
- **Battery level:** battery voltage once an hour and a level in percent, from the number of cells set in the device file.
- **Keeps the switch of the light:** the switch stays in the battery line. After power-on the light either switches on right away (default), so the switch still works as a normal switch, or restores its last state; if it was off and Home Assistant does not connect within 60 s, it switches on.
- **Settings stay on the device:** all settings are configuration entities in Home Assistant and stored in the module, so they also apply without a connection.
- **Updates over Thread:** after the first flash over USB, new firmware goes over Thread from the ESPHome Device Builder, with the light closed ([how it works](#updates-over-thread-ota)). Afterwards the light is as it was before: off stays off, on comes back with the same brightness and effect.
- **Two languages:** entity names in English or German, chosen at compile time.
- **Local only:** the native ESPHome API, encrypted, over Thread and your own Thread border router. No cloud, no Matter.

## Costs

Example from December 2026: 5 boards to Austria with the cheapest shipping. Prices without tax unless noted.

| Item | Price |
| --- | --- |
| 5 boards (FR-4, 2 layers, 1.6 mm, lead-free HASL) | €4.71 |
| Assembly of all SMD parts on 5 boards, parts included | €17.94 |
| Shipping “Global Standard Direct Line”, 10 to 12 working days | US$1.50 (special offer, normally US$6.29) |
| Import VAT (20 % in Austria), collected by JLCPCB at checkout | about €5 |
| EU flat customs duty since 1 July 2026, paid to the carrier on import | €3 per item category |
| EU handling fee | about €2 |
| **Total** | **about €35, so about €7 per assembled board** |

With express shipping (DHL about US$23) and the carrier's fee for advancing the duty, expect €12 to €14 per board. JLCPCB shows the exact price, including the shipping options for your country, before you pay. On top of the board, each light needs the XIAO nRF52840 (about €10 to €15) and a screw terminal or JST-XH header (under €1).

## Battery life and switching times

**How long the batteries last.** The module alone draws a calculated 50 to 60 µA with the default settings. Two alkaline AA cells hold about 2,500 mAh at such a small current: 2,500 mAh ÷ 0.055 mA ≈ 45,000 hours, **about 5 years**. With 3 or 4 cells it is the same, because the cells are in series and the linear regulator draws the same current from all of them. While the light is on, the LEDs need far more than the module: a string with 20 mA uses as much in 10 seconds as the module in an hour.

**Why it reacts within about half a second.** The module sleeps almost all the time. A command from Home Assistant waits at the Thread router until the module asks for messages (`poll_period`, every 500 ms). While the light is off, the main loop of ESPHome also runs only every 100 ms (`idle_loop_ms`), and incoming data does not wake it on the nRF52. So switching on takes at most 0.5 + 0.1 ≈ 0.6 s and switching off at most about 0.5 s (while the light is on, the loop runs every 16 ms for the candle effect). On average it takes about half of that.

**Power-saving variant: about 9 years.** If switching within up to 2 s is fine, for example because the light mostly runs from automations, uncomment two lines in the device file:

```yaml
  poll_period: 1s
  idle_loop_ms: "1000"
```

Then switching on takes up to 2 s and switching off up to 1 s. A comparable nRF52840 Thread build was measured at 29 µA with these settings (see [Credits](#credits)); the regulator and the battery divider on this board add about 3 to 4 µA, so expect about 30 to 35 µA. That is roughly 2,500 mAh ÷ 0.032 mA ≈ 78,000 hours, **about 9 years** on two AA cells. In practice alkaline cells age over such a time, so the batteries rather than the module set the limit.

To measure the standby current of your own module, put a multimeter in the µA range in series with the battery.

## Communication with Home Assistant

**ESPHome over Thread, not Matter.** Thread is only the radio here: an IEEE 802.15.4 mesh that carries IPv6, just as WiFi carries IP for other ESPHome devices. On top of it runs the normal native ESPHome API. Home Assistant talks to the module through the ESPHome integration, with the full ESPHome entity model (light with effects, sensors, configuration entities). There is no Matter controller, no Matter fabric and no pairing code.

**No pairing: the Thread network is built into the firmware.** Your Thread network is defined by its active operational dataset: network name, PAN ID, extended PAN ID, channel, network key and a few more values. You copy this dataset once from Home Assistant (Settings → Devices & services → Thread → network information) into `secrets.yaml` as `openthread_tlv`, and ESPHome compiles it into the firmware. On its first start the module joins your Thread network right away, with no commissioning step. Home Assistant reports it as a new ESPHome device and only asks for the API encryption key.

**What happens on the network.** The module joins as a minimal Thread device (MTD) that sleeps between polls; a router in the mesh (a mains-powered Thread device or the border router itself) keeps messages for it until it asks. The OpenThread Border Router (OTBR) connects the mesh to your LAN. The module registers itself with the border router, which advertises it by mDNS, so Home Assistant finds it like any other ESPHome device and connects to port 6053 over IPv6.

Two consequences of the dataset in the firmware:

- If you set up your border router anew (new dataset), the module stays in the old network. Put the new dataset into `secrets.yaml`, add `force_dataset: true` under `openthread:` and flash once more.
- The compiled `.uf2` contains the network key of your Thread network. Do not share it; anyone else builds their own from this repository.

## Carrier board

29.5 × 21.2 mm, two layers. JLCPCB assembles all SMD parts on the top side; they sit under the XIAO.

<p align="center">
  <img src="carrier/images/board-top.png" width="400" alt="Carrier board v7, top side">
  <img src="carrier/images/board-bottom.png" width="400" alt="Carrier board v7, bottom side">
</p>

<p align="center">
  <img src="carrier/images/boards-photo.png" width="600" alt="Photo: the bare carrier board, the same board with XIAO and screw terminal, and a 2 euro coin">
</p>
<p align="center"><sub>Left: the board as delivered. Middle: with the XIAO and a screw terminal soldered on, R5 still empty. The 2 euro coin (25.75 mm) shows the size.</sub></p>

| Ref | Part | Purpose |
| --- | --- | --- |
| U1 | Seeed Studio XIAO nRF52840 on 2 × 7-pin headers | microcontroller with Thread radio (you solder it) |
| U2 | HT7333-A, SOT-89 | 3.3 V regulator, about 2 µA quiescent current; below 3.3 V it passes the battery voltage through |
| Q1 | IRLML6244, SOT-23 | N-channel MOSFET, switches the minus line of the light, gate at D0 |
| R3, R4, C4 | 2 MΩ, 1 MΩ, 100 nF | battery divider at D1 (factor 3.0) |
| R6 | 1 MΩ | gate pull-down: the light does not flash while the XIAO starts |
| C2, C3 | 10 µF | input and output of U2 |
| J1 | 4-pin screw terminal or JST-XH (you solder it) | 1 BAT+ (after the switch of the light), 2 LIGHT+, 3 LIGHT−, 4 BAT− |
| R5 | wire bridge or resistor, through-hole (you solder it) | bridge in the normal case; a series resistor only for bare LEDs without their own |

<p align="center">
  <img src="docs/wiring.png" width="820" alt="Wiring drawing: board, connector J1, switch of the light, battery holder with 2 to 4 cells">
</p>

The schematic is in [`docs/schematic.png`](docs/schematic.png) (also as SVG).

### R5: wire bridge or series resistor

R5 sits in the LIGHT+ line (from J1 pin 1 to pin 2). **A wire bridge is the normal case:** a bought light keeps its own electronics or resistors, and many LED strings have a resistor in the battery box. **A series resistor** goes in only when bare LEDs without any resistor hang on J1, for example in your own build or after removing the original electronics. Without either, the light stays dark.

**How to calculate it:** R5 = (battery voltage − LED voltage) ÷ current. Take the voltage of fresh cells (1.5 V per cell), the typical LED voltage and the current you want; then round up to the next standard value (E12: 10, 12, 15, 18, 22, 27, 33, 39, 47, 56, 68, 82, ×10, ×100), which gives slightly less current. Power: P = current² × R5. Every case below stays under 0.1 W, so an ordinary 1/4 W resistor (body 6 mm, 10.16 mm pitch) fits the footprint. The MOSFET adds no noticeable voltage drop, and dimming or the candle effect do not change the value.

| LED colour | LED voltage, typical | Current per LED |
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

Remarks on the table: white LEDs on 2 cells run on a bridge: bright with fresh cells, but they soon get dimmer; for white or blue, 3 cells are the better choice. With 2 red LEDs in series on 3 cells, only 0.5 V is left: they dim early as the batteries drain. In general the current falls as the batteries empty; the more volts left over the resistor, the more even the brightness.

### Ordering the boards

1. Upload `carrier/battery-light-switch-v7-gerber.zip` at [jlcpcb.com](https://jlcpcb.com): FR-4, 2 layers, 1.6 mm, 5 boards, surface finish “LeadFree HASL”. Leave “Mark on PCB” at “Remove Mark” (preselected): JLCPCB no longer prints an order number, so the board has no `JLCJLCJLCJLC` placeholder. Leave the other options as preselected.
2. Switch on “PCB Assembly”: Economic, top side, 2 or 5 boards. Tooling holes “Added by JLCPCB”; check in the preview that none hits a pad. “Confirm Parts Placement”: yes.
3. After “NEXT”, upload `battery-light-switch-v7-BOM.csv` and `battery-light-switch-v7-CPL.csv`. JLCPCB shows six BOM lines with eight parts, all with their LCSC part numbers; U2 and Q1 are extended parts.
4. Check the rotation in the placement preview: the single pin (drain) of Q1 and the wide tab of U2 point to the USB end of the board.
5. Choose the shipping method at checkout; the cheapest one takes about two weeks.

## Home Assistant

### Requirements

- Home Assistant with the ESPHome Device Builder 2026.11.2 or later (built with 2026.11.2, 2026.12.1 and 2026.12.2)
- a Thread border router (OpenThread Border Router app, or a device with OTBR) and IPv6 between Home Assistant and the Thread network
- the active dataset of your Thread network for `secrets.yaml` (Settings → Devices & services → Thread → network information)

### Entities

The light takes the name of the device (`friendly_name` in the device file), the other entities add their own name to it. A light named “Lantern balcony” becomes `light.lantern_balcony`, `sensor.lantern_balcony_battery` and so on.

| Kind | English | German | Range, default |
| --- | --- | --- | --- |
| light | (name of the device) | (name of the device) | on/off, brightness, effects “None” and “Candle calm”, “gentle”, “normal”, “lively”, “windy”, “my settings:” / „Kerze ruhig“, „sanft“, „normal“, „lebhaft“, „windig“, „meine Einstellungen:“ |
| sensor | Battery | Batterie | 0–100 %, from voltage and `cells` (1.1 V per cell = 0 %, 1.5 V = 100 %) |
| sensor | Battery voltage | Batteriespannung | V, once an hour |
| switch | Dimming and effects | Dimmen und Effekte | off: only on and off, without PWM; on: brightness follows the eye, 1 to 100 % |
| select | Effect on switch-on | Effekt beim Einschalten | Off / one of the five candles / “my settings:” / Restore last, Off |
| number | Flicker strength | Flackern-Stärke | 0–100 %, 40 % |
| number | Flicker jitter | Flackern-Unruhe | 5–100 %, 20 % |
| number | Flicker speed | Flackern-Tempo | 25–400 %, 100 % |
| number | Flicker dip frequency | Flackern-Einbruchhäufigkeit | 0–30 %, 6 % |
| number | Flicker dip depth | Flackern-Einbruchtiefe | 0–100 %, 50 % |
| select | After power-on | Nach dem Einschalten | On / Restore last, On |
| number | Fallback after | Rückfall nach | 10–120 s, 60 s |

The five numbers “Flicker …” only act on the effect “my settings:”; the values of the five presets and a simulation of each are in the [guide](docs/battery-light-switch-guide.md#candle-effects).

The number of cells is not an entity but `cells` in the device file: each light has its own device file anyway, and the number of batteries is known when you flash it. It only affects the battery level in percent; the module works with 2, 3 or 4 cells either way.

## ESPHome

- `firmware/lantern-balcony.yaml` is the device file: one copy per light, named after the light (`star-window.yaml` …). In each copy set `device_name` (host name, lower case with hyphens) and `friendly_name` (name in Home Assistant). `firmware/battery_light_switch/` holds the shared package and the entity names.
- OpenThread as MTD with `poll_period: 500ms`; while the light is off the main loop runs every 100 ms. Both can be overridden in the device file ([power-saving variant](#battery-life-and-switching-times)).
- The external component `nrf52_low_power` turns off the USB console and puts the external flash of the XIAO to sleep; ESPHome downloads it while building. The DC/DC converter of the nRF52840 is on.
- **Updates over Thread** with MCUmgr (`ota: platform: zephyr_mcumgr`). The first install goes over USB, later ones over the air; for the XIAO this needs a small component with two fixes, see [Updates over Thread](#updates-over-thread-ota).

The YAML files in `firmware/` are the source. The guides take them over as their appendix each time the PDF is built.

## Flashing over USB

The firmware goes onto the XIAO as a `.uf2` file, copied like a file onto a USB stick. No drivers and no extra tools; the XIAO has the bootloader for it built in. The first flash always goes this way; after that, updates can go [over Thread](#updates-over-thread-ota).

1. **Add the secrets once.** In the ESPHome Device Builder, click “Secrets” at the top right and add two lines (template in `firmware/secrets.example.yaml`):
   - `openthread_tlv`: the active dataset of your Thread network as a hex string. In Home Assistant: Settings → Devices & services → Thread → your preferred network → network information.
   - `api_encryption_key`: 32 random bytes in Base64, for example from `openssl rand -base64 32`. All lights can share it.
2. **Create the device.** The Device Builder shows every YAML file in the top level of its folder `/config/esphome/` as a device, so you create a device by putting its file there. It cannot create the subfolder for the shared package, so you need access to that folder, for example with the Samba share app (`\\homeassistant\config\esphome`), Studio Code Server or the File editor.
   - **Once for all lights:** copy the folder `firmware/battery_light_switch/` with everything in it (four files and the subfolder `components/xiao_ota_fix/`) to `/config/esphome/battery_light_switch/`. Files in a subfolder do not show up as devices.
   - **For each light:** copy `firmware/lantern-balcony.yaml` to `/config/esphome/` and name it after the light, for example `garden-lantern.yaml`. In the file set `device_name` (the same as the file name: lower case, hyphens), `friendly_name` (the name in Home Assistant, for example `Garden lantern`), `language` (`"en"` or `"de"`) and `cells` (the number of batteries of the light).
   - Reload the Device Builder in the browser. The light appears as a new device and shows as offline until the module runs. In its menu (⋮), “Validate” checks the configuration.
3. **Build:** in the menu of the device → Install → Manual download. If it asks for a format, pick the `.uf2` file. The first build downloads the Zephyr toolchain and takes several minutes; the `.uf2` lands in your downloads.
4. **Take the batteries out of the light.** Never plug in USB while batteries are in the light: with 2 cells, current would flow from USB back through the regulator into the alkaline cells, and they can leak. Switching the light off also disconnects the module, but with a switch it is easy to get it wrong.
5. **Connect the XIAO** to the computer with a USB-C data cable (charge-only cables do not work).
6. **Double-press the reset button**, the tiny button next to the USB-C socket. The XIAO starts its bootloader and a USB drive appears, named `XIAO-SENSE`, `XIAO-BOOT` or `XIAO BLE` depending on the bootloader version. If no drive appears, press twice again a little faster.
7. **Copy the `.uf2` onto that drive** (drag and drop, or in the macOS terminal for example `cp ~/Downloads/garden-lantern.uf2 /Volumes/XIAO-SENSE/`). Copying is the flashing: the bootloader writes the file, the drive disappears by itself and the XIAO starts the new firmware. A message that the drive was not ejected properly is normal. Do not unplug while copying.
8. **Unplug USB promptly.** The new firmware starts at once and switches the light on; while USB is plugged in, the light may glow faintly, powered from USB backwards through the regulator.
9. **Put the batteries back in** and switch the light on. The module joins the Thread network on its own (there is no pairing mode; the network data is in the firmware). Home Assistant reports a new ESPHome device; add it and enter the `api_encryption_key`.

For logs during commissioning, uncomment the lines for `nrf52_low_power` and `logger` at the end of the device file. Comment them out again before battery operation; the USB console costs current.

The [guide](docs/battery-light-switch-guide.pdf) has the same steps in section 8 and answers to common questions in section 10.

## Updates over Thread (OTA)

After the first flash over USB, new firmware goes over Thread: in the Device Builder, menu of the device → "Install" → "Wirelessly". The light stays closed and the batteries stay in. ESPHome sends the image with MCUmgr over UDP (`ota: platform: zephyr_mcumgr` with `transport: udp: true` in `base.yaml`); the module stores it in a second slot, restarts, and the new firmware takes over. The upload takes about 4 minutes, the restart into the new firmware about 40 seconds.

Notes on updates:

- **The update port has no login.** The module accepts updates on UDP port 1337 without a password and without encryption. According to the [ESPHome docs](https://esphome.io/components/ota/zephyr_mcumgr/), any device that can reach the module can upload firmware or restart it, and it does not need the key of your Thread network for that. Use this only in a network you trust, or block the port in your firewall for everything except the machine that runs the ESPHome Device Builder.
- **Leave the module alone** during the upload and for two minutes after the restart: no reset, no battery change. The new firmware confirms itself after one minute of running. If it crashes or restarts before that, MCUboot goes back to the old one. If the upload stops halfway, the old firmware simply keeps running.
- **The light comes back as it was before the update:** on or off, brightness and effect, whatever "After power-on" says. The state is saved within about 10 seconds, so a change right before the restart can get lost.
- **"Logger is not configured!"** at the end is not a failure. The Device Builder tries to open the log after the upload, and this firmware has none, to save current and flash.
- **"The same image already confirmed"** means that the firmware on the module is identical to the new one. A changed comment in the YAML does not make a new firmware.
- **The module stays unavailable after a crash loop:** after ten failed starts ESPHome goes into safe mode, with only Thread and updates running. You can install a new firmware over Thread then; otherwise press reset once or wait 5 minutes for a normal start.

**What changes in the flash.** The Adafruit UF2 bootloader of the XIAO stays as it is and keeps working for USB. Behind it, the first install with this firmware adds MCUboot as a second stage, which manages two image slots:

| Range | Content |
| --- | --- |
| 0x00000–0x27000 | SoftDevice S140 that came with the Adafruit bootloader (this firmware does not use it) |
| 0x27000–0x30000 | MCUboot, 36 KB |
| 0x30000–0x91000 | slot 0: the running firmware, up to 389,120 bytes |
| 0x91000–0xF2000 | slot 1: the next firmware during an update |
| 0xF2000–0xF4000 | settings storage |
| from 0xF4000 | Adafruit UF2 bootloader |

A slot has 397,312 bytes. MCUboot needs a few sectors of it for swapping the two images, which leaves 389,120 bytes for the firmware; it takes about 385,000 to 387,000, depending on the ESPHome version. Should a later ESPHome version make it bigger than that, the build stops with an error and the light keeps running its old firmware. The `.uf2` file still contains everything, so USB flashing works as before; it is needed for the first install with updates over Thread, after setting up a new Thread network (new dataset), and if an update leaves the module unreachable.

**Two fixes for the XIAO.** ESPHome 2026.11.2 to 2026.12.2 needs two corrections for updates over Thread on the XIAO nRF52840. Both are in the small external component [`firmware/battery_light_switch/components/xiao_ota_fix/`](firmware/battery_light_switch/components/xiao_ota_fix/__init__.py), which `base.yaml` loads as a local component.

*The build* stops with `undefined node label 'reserved_partition_0'`. ESPHome deletes this devicetree node before it lays out the two slots, but the Zephyr board `xiao_ble`, which describes the flash of the XIAO with its Adafruit bootloader, has no such node. The component adds an empty node with that label first, in the firmware and in the MCUboot image; ESPHome deletes it again right away.

*The receiver* for the updates (MCUmgr over UDP, thread `smp_udp6`) gets only 512 bytes of stack, the default of Zephyr. On a module this overflowed as soon as it had joined the Thread network, and it restarted every 32 seconds. The component raises it to 2,048 bytes and gives two more network threads a reserve, about 3 KB of RAM in total.

Once ESPHome handles both itself, the component and its lines in `base.yaml` can go.

**Status:** builds with ESPHome 2026.11.2, 2026.12.1 and 2026.12.2 (firmware and MCUboot). Run on a module with 2026.12.2, three updates in a row; a light that was off stays off, one that was on comes back on.

## Repository layout

```
firmware/
├── lantern-balcony.yaml               device file, one copy per light, named after the light
├── battery_light_switch/
│   ├── base.yaml                      package: Thread, API, light with PWM and candle effects, start behaviour, battery
│   ├── candle.h                       dimming curve and the flicker shared by the six candle effects
│   ├── names_de.yaml, names_en.yaml   entity names
│   └── components/xiao_ota_fix/       two fixes for updates over Thread on the XIAO
└── secrets.example.yaml
carrier/                               carrier board v7: Gerber ZIP, BOM and CPL for JLCPCB, KiCad files, generator scripts, images
examples/wax-candle/                   example build: printed wax candle with two LEDs (Bambu Studio projects, STL, device file, guide EN and DE)
docs/                                  build and setup guide (Markdown, PDF), wiring drawing, schematic, candle presets (SVG, PNG)
└── de/                                the same in German
tools/docs/                            draws the figures (candle presets from base.yaml), sets the guides as PDF
```

`carrier/build.sh` rebuilds the board from `carrier/board.py` (KiCad 7 Python API, `kicad-cli`, `gerbv`) together with the board images. How to redraw the drawings and set the guides is in [`tools/README.md`](tools/README.md).

## Example: wax LED candle

<p align="center">
  <img src="examples/wax-candle/images/candle-glow.png" height="420" alt="The wax LED candle in a dark room (light simulation)">
  <a href="https://g3rk.eu/media/wax-candle-video-en.mp4"><img src="examples/wax-candle/images/video-poster.jpg" height="420" alt="Play the video (0:47, no sound)"></a>
</p>

A pillar candle printed in white PLA that looks like a wax candle burnt down a little: an uneven rim with drips, a printed flame on a clear 5 mm LED, and a body that glows from a 3 mm LED inside and fades out towards the bottom. The module sits in the base with 3 × AA cells and makes the candle switch, dim and flicker from Home Assistant. Besides the module it needs only two LEDs, two resistors and a battery holder.

**Everything for it is in [`examples/wax-candle/`](examples/wax-candle/):** Bambu Studio projects with all print settings, STL files, device file and a guide in [English](examples/wax-candle/README.md) and [German](examples/wax-candle/README.de.md), also as PDF. Video (47 s, no sound): [watch in English](https://g3rk.eu/media/wax-candle-video-en.mp4) · [auf Deutsch ansehen](https://g3rk.eu/media/wax-candle-video-de.mp4). The pictures and the video are renders and a light simulation.

## Credits

This project builds on the work of **Carsten** ([carsten19](https://github.com/carsten19)):

- His [Thread candle with the XIAO nRF52840](https://github.com/carsten19/carstensworld/tree/main/ikea-smalom-kerze-nrf52840) was the starting point. The candle effect is adapted from it, and its Thread settings run there in daily use. He measured 29 µA standby on it with a Power Profiler Kit II at 3.0 V, the basis of the power-saving calculation above.
- His component [`nrf52_low_power`](https://github.com/carsten19/esphome-bthome) turns off the USB console and puts the external flash of the XIAO to sleep; this firmware uses it as it is.

## License

- **Code** in `firmware/` and `tools/` and the device file of the example: MIT license ([LICENSE](LICENSE)). The candle effect is adapted from Carsten's project, also under the MIT license; its notice is in [LICENSE](LICENSE).
- **Hardware and docs**: the carrier board in `carrier/`, the guide and drawings in `docs/` and the candle in `examples/wax-candle/` (printed parts, their scripts, guide, pictures) are under [CC BY-NC-SA 4.0](LICENSE-CC-BY-NC-SA-4.0.txt). You may share and adapt them for non-commercial purposes, with credit to g3raldk and under the same license.
- **Fonts** in `tools/docs/fonts/` (Source Sans 3, used for the PDF guides): SIL Open Font License 1.1, see [OFL-SourceSans3.txt](tools/docs/fonts/OFL-SourceSans3.txt).
