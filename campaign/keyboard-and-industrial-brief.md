# CoTerm-1 Rev B — 55-Key Stainless Metal-Dome Keyboard & Parametric Enclosure Brief

> **Purpose**: Document the finalized **CoTerm-1 Rev B** keyboard, electrical I/O, and parametric 3D mechanical architecture (aligned with `hardware_rev_b/kicad/` and `hardware_rev_b/exports/enclosure/`).

---

## 1. Key Upgrades from Concept Sketch (`三视图.jpg`) & Rev A → Rev B Final

| Subsystem | Early Sketch / Rev A | Rev B Final Engineering Design |
| --- | --- | --- |
| **Keyboard Mechanics** | Rev A: 55× discrete Alps `SKQGAFE010` tact switches + custom molded keycaps (`3.6 mm` above front PCB) | **55-key stainless metal-dome array (0.35 mm PSA + Ø5 mm 4-leg domes) + 0.85 mm embossed matte PET overlay (`1.35 mm` peak stack in `1.45 mm` bezel pocket)** over **paste-free ENIG concentric gold pads** on `F.Cu` (`y = 89–138 mm` 100% flat!); all 55 `BAT54WS` diodes moved to `B.Cu`. Cuts 100-unit BOM by **~\$10.00/unit** (\$91.42 total) |
| **USB-C & 4G Architecture** | Rev A: `FSUSB42` USB mux shared ESP32-S3 native USB between USB-C and Mini-PCIe 4G (could not debug USB-C while 4G ran) | **Dedicated self-powered `CP2102N-A02-GQFN24` USB-C UART + stock `esptool` DevKitC auto-reset (`Q10`/`Q11`)** on `J3`, while **ESP32-S3 native USB (`GPIO19/20`, 97.521/97.521 mm matched pair)** connects exclusively to `J5` Mini-PCIe 4G. `GPIO18` freed alongside `GPIO47` |
| **Wired Ethernet** | None | **Davicom `DM9051NP` 10/100 SPI3 MAC/PHY + HanRun `HR911105A` side RJ45 MagJack** (2 kV chassis RC isolation, 4-layer magnetics keepouts, `U7 ROW6` hardware reset) + adaptive multi-link split-routing (RJ45 LAN SSH + 4G/Wi-Fi AI uplink) |
| **Enclosure Profile** | Uniform ~27 mm block | **Parametric 128.0 × 149.0 mm R6 stepped shell**: **26.95 mm** upper 18650 battery bay tapering down to a sleek **18.00 mm** ergonomic lower metal-dome keyboard grip (`6` watertight STL + `6` validated OpenCASCADE STEP solids) |
| **Screen Visuals** | Early garbled AI placeholder | 100% authentic 480×320 English **Tactile 2.0 LVGL 9.3** firmware screenshots composited cleanly into all hero/three-view visuals |

---

## 2. 55-Key SSH-First QWERTY Metal-Dome Matrix (`TCA8418` 6×10)

Preserves the exact Rev A/B 5-row physical coordinates on the **122 × 143 × 1.60 mm** 4-layer ENIG board (`12, 11, 11, 11, 10` switches with an **18.0 mm centered Spacebar**), wired electrically as a **6-row × 10-column `TCA8418` I2C matrix** with hardware debouncing, 10-event FIFO, `KEY_IRQ` interrupt, and 55 rear-mounted `BAT54WS` anti-ghosting diodes (see `hardware_rev_b/interfaces.md` and `hardware_rev_b/exports/keyboard.svg`):

```text
Row 0 (12): [Esc ] [1/F1] [2/F2] [3/F3] [4/F4] [5/F5] [6/F6] [7/F7] [8/F8] [9/F9] [0/F10] [ BS ]
Row 1 (11): [Tab ] [ Q ]  [ W ]  [ E ]  [ R ]  [ T ]  [ Y ]  [ U ]  [ I ]  [ O ]  [  P  ]
Row 2 (11): [Ctrl] [ A ]  [ S ]  [ D ]  [ F ]  [ G ]  [ H ]  [ J ]  [ K ]  [ L ]  [Enter]
Row 3 (11): [Shft] [ Z ]  [ X ]  [ C ]  [ V ]  [ B ]  [ N ]  [ M ]  [ , ]  [ . ]  [  ↑  ]
Row 4 (10): [ Fn ] [Alt]  [ ` ]  [ - ]  [      Space (18 mm)      ] [ / ]  [ ; ]  [ ← ] [ ↓ ] [ → ]
```

### ENIG Metal-Dome PCB & Membrane DFM Contract
- **Contact Geometry (`CoTerm:MetalDome_4p5mm_ENIG`)**: Outer ring Ø4.4 mm / Ø3.2 mm (`ROW0–5`) with lower leg-clearance gap + inner center disc Ø1.5 mm (`K1–K55`), sized for standard **Ø5.0 mm 4-leg stainless snap domes (180–200 gf, 1M+ cycles)**.
- **Paste-Free ENIG Surface**: Contact pads open `F.Cu` + `F.Mask` only (**`F.Paste` strictly omitted**); via-in-pad filled, capped, and planarized.
- **100% Flat Front Lamination Deck (`y = 89..138 mm`)**: Zero raised SMD components, solder joints, or silkscreen bumps inside the dome adhesive perimeter (`D1–D55` live on `B.Cu`).

---

## 3. Rev B Mechanical Stack-Up Budget (Z-Axis, Parametric CAD)

| Zone / Layer | Thickness (mm) | Engineering Note |
| --- | --- | --- |
| **Upper Section (Battery & Display Bay)** | **26.95** | Front lip (`0.45`) + thin 4.0" IPS stack (`3.85`) + 4-layer ENIG PCB (`1.60`) + 18650 bay budget (`19.60`, clears `13.30 mm` RJ45 by `6.05 mm`) + rear service skin (`1.45`) |
| **Lower Section (Metal-Dome Keyboard Grip)** | **18.00** | Flush **1.45 mm pocket** holding **1.35 mm peak membrane stack** (`0.35 mm` PSA dome sheet + `0.85 mm` matte PET overlay + `0.15 mm` tactile emboss) + `1.60 mm` PCB + lower component cavity (`D1–D55`, Mini-PCIe 4G, Nano-SIM) |
| **Overall Outer Envelope** | **128.0 × 149.0** | `R6.0 mm` rounded corners, 4× M2.5 corner bosses (`H1–H4`), captive flanged orange PTT actuator aligned to rotated `SW58` |

### Left-Edge I/O Cutout Order (Top → Bottom, Exact CAD Coordinates)
1. **`J9` RJ45 Ethernet MagJack** (`16.7 × 13.85 mm`)
2. **`J3` USB-C (Always-On CP2102N UART + 5 V Power)** (`10.4 × 4.25 mm`)
3. **`J4` MicroSD (TF) Push-Push Slot** (`15.1 × 3.20 mm`)
4. **`SW58` Tactile Orange PTT Actuator** (`5.4 × 2.65 mm`)
5. **`SW60` Physical Slide Power Switch** (`8.0 × 3.15 mm`)
*(Plus top-front **`MK1` I2S MEMS Mic Acoustic Port** Ø1.2 mm at `x = 65.0, y = 4.29 mm`.)*

---

## 4. Parametric 3D CAD Deliverables (`hardware_rev_b/exports/enclosure/`)

Generated deterministically from `hardware_rev_b/design/enclosure_cad.py` + `hardware_rev_b/mechanical_cad/enclosure.json` (all 6 STL meshes watertight, all 6 STEP solids validated with zero nominal part overlap):
- `CoTerm-1_RevB_Front_Shell.{step,stl,wrl}`
- `CoTerm-1_RevB_Dome_Keyboard_Overlay.{step,stl,wrl}`
- `CoTerm-1_RevB_Rear_Chassis.{step,stl,wrl}`
- `CoTerm-1_RevB_Service_Door.{step,stl,wrl}`
- `CoTerm-1_RevB_PTT_Actuator.{step,stl,wrl}`
- `CoTerm-1_RevB_Full_Enclosure_Assembly.{step,stl,wrl}`
- `enclosure_orthographic.{svg,png}` & `enclosure_validation.json`
