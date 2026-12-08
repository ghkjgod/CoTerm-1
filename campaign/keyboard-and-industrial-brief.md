# CoTerm-1 Rev A — 55-Key SSH Keyboard & Industrial Design Correction Brief

> **Purpose**: Document the exact engineering corrections moving from the early AI concept sketch (`三视图.jpg`) to the Crowd Supply / Rev A manufacturable design (aligned with `hardware/kicad/`).

---

## 1. Fixes Applied Over Early Concept Sketch (`三视图.jpg`)

| Issue in Early `三视图.jpg` | Rev A Engineering Correction |
| --- | --- |
| Keyboard missing **Space**, **Esc**, **Tab**, **Backspace**; duplicate Enter keys | Replaced with **55-key (5×11) TCA8418 SSH-First QWERTY Matrix** with dedicated `Esc`, `Tab`, `Ctrl`, `Fn`, `Alt`, `Shift`, centered wide `Space`, `Backspace`, single `Enter`, and 4-way arrow cluster |
| Screen showed garbled AI placeholder text and wrong label `AI Agent` | All campaign visuals composite **100% authentic 480×320 English LVGL screenshots** rendered directly from the `CoTerm-1` firmware (`CoTerm-1` top bar + `AI Assistant` side pane) |
| Side profile appeared ~15 mm thick (physically impossible for an 18650 cell) | Corrected enclosure thickness target to **~25–27 mm** (realistic stack-up for 18 mm 18650 cell + holder + 1.6 mm 4-layer PCB + 4.0" IPS LCD + front/rear translucent walls) |
| Rear ESP32 chip silkscreen garbled; Mini-PCIe card clipped right edge | Aligned to real `hardware/kicad/` Rev A PCB footprint: pre-certified `ESP32-S3-WROOM-1-N16R8` with top-edge RF keepout, proper interior setback for 52-pin Mini-PCIe + M2 standoffs + Nano-SIM + IPEX 4G FPC antenna |
| Implied 18650 & 4G card included by default | Standard Edition clearly presented as **Modular BYO 18650 & Mini-PCIe 4G** (runs directly from USB-C 5 V with bay empty) |

---

## 2. 55-Key SSH-First QWERTY Matrix Layout (5 Physical Rows / 6×10 `TCA8418` Matrix)

Designed for thumb typing on the **122 × 143 × 1.6 mm** 4-layer Rev A board, giving single-press access to essential Linux, SSH, and Vim control keys. Physically arranged in 5 clean rows (12, 11, 11, 11, and 10 switches with an 18 mm centered spacebar), wired electrically as a **6-row × 10-column `TCA8418` matrix** (within the IC's 8×10 max limit) with `BAT54WS` steering diodes on every switch (see `hardware/interfaces.md` and `hardware/exports/keyboard.svg` for exact scan codes and switch coordinates):

```text
Row 0 (12): [Esc ] [ 1 ] [ 2 ] [ 3 ] [ 4 ] [ 5 ] [ 6 ] [ 7 ] [ 8 ] [ 9 ] [ 0 ] [ BS ]
Row 1 (11): [Tab ] [ Q ] [ W ] [ E ] [ R ] [ T ] [ Y ] [ U ] [ I ] [ O ] [ P ]
Row 2 (11): [Ctrl] [ A ] [ S ] [ D ] [ F ] [ G ] [ H ] [ J ] [ K ] [ L ] [Enter]
Row 3 (11): [Shft] [ Z ] [ X ] [ C ] [ V ] [ B ] [ N ] [ M ] [ , ] [ . ] [ ↑ ]
Row 4 (10): [ Fn ] [Alt] [ ` ] [ - ] [     Space     ] [ / ] [ ; ] [ ← ] [ ↓ ] [ → ]
```

### High-Frequency `Fn` Layer (Linux / CoTerm-1 Shortcuts)
- `Fn + 1..0`: Send `F1..F10` (or CoTerm-1 system shortcuts: `Fn+2` Focus, `Fn+3` Host cycle, `Fn+4` Connect/Disconnect, `Fn+6` Local, `Fn+7` Settings, `Fn+8` Full-screen 80×24 toggle, `Fn+9` Remote F-key prefix)
- `Fn + Tab`: Switch focus (SSH Terminal ↔ AI Assistant)
- `Fn + Space`: Toggle English / Built-in Pinyin IME
- `Fn + Q..P` / Symbols: Quick access to `~` `` ` `` `!` `@` `#` `$` `%` `^` `&` `*` `(` `)` `_` `+` `[` `]` `{` `}` `\` `|` `:` `;` `'` `"` `<` `>` `?`
- Real dedicated **`Ctrl`** key means `Ctrl+C`, `Ctrl+D`, `Ctrl+Z`, `Ctrl+L`, `Ctrl+A..Z` work natively without awkward workarounds (while keeping `Fn+C/D/L/Z` compatibility for CardKB muscle memory).

---

## 3. Realistic Mechanical Stack-Up Budget (Z-Axis)

| Layer (Front → Rear) | Thickness (mm) | Engineering Note |
| --- | --- | --- |
| Front translucent PC bezel + 4.0" glass lens recess | 1.8 | Flush glass/bezel lip protecting IPS panel |
| 4.0" 480×320 IPS TFT + touch panel + foam gasket | 3.6 | Overlaps upper front half of PCB |
| Main 4-layer FR-4 PCB (component clearance both sides) | 1.6 | Front side: LCD FPC + 55-key SMD switches; Rear side: MCU, PMIC, Mini-PCIe, 18650 holder |
| Rear bay height (dominated by 18650 cell Ø18.4 mm + holder base) | 19.5 | Mini-PCIe H=5.6 mm + modem (~3.2 mm) + Nano-SIM sit well inside this 19.5 mm envelope |
| Rear translucent smoked service cover (4× M2.5 captive screws) | 1.5 | Tool-assisted quick access to 18650, Mini-PCIe 4G, and Nano-SIM |
| **Total Realistic Enclosure Thickness** | **~26.5 – 28.0 mm** | Honest pocketable cyberdeck profile (comparable to a thick retro handheld / walkie-talkie) |

---

## 4. Visual Asset Usage Policy for Crowd Supply

- **Pre-Launch / Proposal Stage**: Clearly label all 3D/concept renders as *"Industrial Design Concept / CAD Target — EVT Prototype In Progress"* alongside real screenshots from the running firmware and KiCad 10 PCB/schematic exports from `hardware/exports/`.
- **Campaign Launch Stage**: Replace concept hero shots with **unedited real photographs and uncut video of the working EVT/DVT physical hardware**, keeping the CAD cutaway / KiCad PCB renders as supplementary technical diagrams.
