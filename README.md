# CoTerm-1 — Pocket Open-Source SSH Terminal with Hardware-Approved AI Assistant

> **Coming Soon on Crowd Supply** · Live Preview Page: [https://ghkjgod.github.io/CoTerm-1/](https://ghkjgod.github.io/CoTerm-1/)

![CoTerm-1 Hero View](docs/assets/02_hero_desk_final.png)

**CoTerm-1** is a pocket-sized, ESP32-S3 Linux administration cyberdeck combining a **native `libssh2` terminal (Ed25519 + RSA + 80×24 full-screen TUI)** with a side-by-side **BYOK AI Assistant** gated by **physical `[Y/N]` hardware-key approval** — zero monthly subscriptions, zero glued pouch batteries, and modular **BYO 18650 & Mini-PCIe 4G LTE** expansion.

---

## Product Views & Authentic 480×320 Firmware UI

| Orthographic Three-View (Rev A Target) | Authentic LVGL 9.3 480×320 Interface |
| :---: | :---: |
| ![Three-View](docs/assets/01_three_view_final.png) | ![Live UI Grid](docs/assets/04_ui_showcase_grid.png) |

| Modular Rear Bay (BYO 18650 & Mini-PCIe 4G) | KiCad 10.0.6 Open Hardware (4-Layer PCB) |
| :---: | :---: |
| ![Modular Rear Bay](docs/assets/03_rear_modular_bay_annotated.png) | ![KiCad 10 PCB](docs/assets/05_kicad_hardware_overview.png) |

---

## Key Highlights

- **Real Native SSH + 80×24 Full-Screen TUI**: Runs `libssh2` + Monocypher 4.0.3 (**Ed25519 / X25519 / RSA**), strict `SHA256:` host key pinning, 256-color VT100/ANSI, mouse reporting, and instant `Fn+8` toggle between a `36×13` AI split view and an `80×24` full-screen terminal (`vim`, `htop`, `tmux`).
- **Hardware-Enforced `[Y/N]` Safety Gate**: AI-suggested SSH connections, shell commands, and workspace file edits pop up in an orange approval card bound to the exact session and idle prompt — **nothing executes until you press physical `Y` or `Enter`** (touchscreen and voice cannot override). Enter `/private` anytime to cut terminal context sharing.
- **100% BYOK · Zero Monthly Fees**: Supports **OpenAI (`gpt-6-luna` default + single-key Whisper STT)**, **OpenRouter**, **Groq**, **Zhipu**, or any custom HTTPS OpenAI-compatible endpoint via MicroSD or internal Flash.
- **On-Demand Wi-Fi Key Upload**: Spin up an 8-character random-password WPA2 `CoTerm-1-Setup` hotspot anytime from Settings to push SSH private keys and API keys write-only from your phone or laptop browser.
- **55-Key SSH-First QWERTY Matrix**: 5 physical rows (`TCA8418` 6×10 matrix w/ `BAT54WS` diodes) with dedicated `Esc`, `Tab`, `Ctrl`, `Fn`, `Backspace`, single `Enter`, centered `Space`, and 4-way arrows ([keyboard layout](docs/assets/keyboard.svg)).
- **Modular BYO Hardware (Standard Edition)**: Ships **without** an 18650 cell or Mini-PCIe 4G card to avoid lithium-ion shipping bottlenecks and regional cellular band lock-in. Runs directly from **USB-C 5 V** with both bays empty, or install your own 18650 and carrier-matched 4G LTE card + Nano-SIM.

---

## Rev A Technical Specifications

| Category | Specification |
| --- | --- |
| **Board** | 122 × 143 × 1.6 mm 4-layer FR-4 PCB (237 components; KiCad 10.0.6: **0 ERC errors/warnings**, **0 DRC violations**, CERN-OHL-S v2) |
| **MCU** | Pre-certified `ESP32-S3-WROOM-1-N16R8` (240 MHz dual-core, 16 MB Flash, 8 MB Octal PSRAM) |
| **Display** | 4.0" 480×320 landscape TFT (`ST7796S` 14-pin FFC SPI) + optional capacitive touch, PWM backlight |
| **Keyboard** | 55-key SSH-first QWERTY (`TCA8418` 6×10 I2C matrix + steering diodes) |
| **Voice** | Digital I2S MEMS Mic (`Knowles SPH0645LM4H-B`) + side tactile orange PTT key |
| **Storage** | MicroSD (TF) push-push slot + 3.875 MiB internal LittleFS |
| **Power** | Standalone USB-C 5 V (`BQ25895` + `TPS63060`) + removable `Keystone 1042` 18650 bay w/ reverse-insertion & `DW01` protection *(cell BYO)* |
| **Cellular** | 52-pin Mini-PCIe USB-mode WWAN slot (`LTC3119` 3.8 V main + 3.3 V Pin-24, `FSUSB42` USB mux, UART0 debug header) + Nano-SIM *(modem BYO)* |

---

## Repository Contents (Pre-Launch Crowdfunding Kit)

- [`docs/`](docs/) — Static pre-launch website ready for GitHub Pages (`https://ghkjgod.github.io/CoTerm-1/`) & high-resolution product visuals
- [`campaign/`](campaign/) — Crowd Supply campaign copy, video storyboards, community launch kit, and keyboard/mechanical brief
- [`hardware-preview/`](hardware-preview/) — Rev A 12-page schematic PDF, KiCad 10.0.6 ERC/DRC reports, BOM cost breakdown, GPIO/pinout reference (`interfaces.md`), and CERN-OHL-S v2 license

> **Open-Source Release Note**: This pre-launch repository hosts the campaign documentation, visual press kit, and Rev A hardware verification package. The full cross-platform C99/C11 firmware, PC SDL2 simulator, editable KiCad 10 source project, and enclosure CAD files will be published openly alongside the Crowd Supply launch.
