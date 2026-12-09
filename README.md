# CoTerm-1 — Pocket Open-Source SSH, Wired Ethernet & AI Cyberdeck (Rev B)

> **Coming Soon on Crowd Supply** · Live Preview Page: [https://ghkjgod.github.io/CoTerm-1/](https://ghkjgod.github.io/CoTerm-1/) · Interactive UI Demo: [Live Demo](https://ghkjgod.github.io/CoTerm-1/demo.html)

![CoTerm-1 Rev B Metal-Dome & Wired Ethernet Hero](docs/assets/06_revb_ethernet_hero.png)

**CoTerm-1 (Rev B)** is a pocket-sized, ESP32-S3 Linux administration cyberdeck combining a **native `libssh2` terminal (Ed25519 + RSA + 80×24 full-screen TUI)**, a **flush 55-key stainless metal-dome membrane keyboard**, **10/100 wired RJ45 Ethernet (`DM9051NP`)**, an **always-on `CP2102N` USB-C UART with DevKitC auto-flash**, **dedicated native USB exclusively for the Mini-PCIe 4G slot**, and a side-by-side **BYOK AI Assistant** gated by **physical `[Y/N]` hardware-key approval** — zero monthly subscriptions, zero locked-in models, zero glued pouch batteries, and modular **BYO 18650 & Mini-PCIe 4G LTE** expansion.

---

## Product Views, Rev B Metal-Dome Hardware, 3D Enclosure CAD & Tactile 2.0 UI

| Rev B Metal-Dome & Wired Ethernet Hero | Authentic LVGL 9.3 480×320 Interface |
| :---: | :---: |
| ![Rev B Hero](docs/assets/06_revb_ethernet_hero.png) | ![Live UI Grid](docs/assets/04_ui_showcase_grid.png) |

| Rev B 4-Layer ENIG PCB (55 Gold Dome Pads + Rear CP2102N/RJ45) | 1.35 mm Metal-Dome Stackup & Parametric 3D Enclosure CAD |
| :---: | :---: |
| ![KiCad 10 PCB](docs/assets/05_kicad_hardware_overview.png) | ![Rev B 3D PCB & Enclosure](docs/assets/07_revb_pcb_3d.png) |

| Rev B Orthographic Three-View (128×149 mm) | Rev B Open Modular Rear Bay |
| :---: | :---: |
| ![Three-View](docs/assets/01_three_view_final.png) | ![Modular Rear Bay](docs/assets/03_rear_modular_bay_annotated.png) |

---

## Key Highlights

- **Real Native SSH + 80×24 TUI + Adaptive Multi-Network Rack Ops**: Runs `libssh2` + Monocypher (**Ed25519 / X25519 / RSA**), strict `SHA256:` host key pinning, 256-color VT100/ANSI, mouse reporting, one-tap 80×24 full-screen toggle (`vim`, `htop`, `tmux`), **Rev B 10/100 wired Ethernet (`DM9051NP` SPI3 + `HR911105A` MagJack)**, and read-only local network diagnostics (`net_info`, `net_dns`, `net_ping`, `net_port_check`). Designed for server-room split-homing: plug wired RJ45 into an isolated management LAN for SSH while **4G LTE or Wi-Fi** simultaneously provides internet uplink to your cloud AI/STT models.
- **55-Key Stainless Metal-Dome Membrane Keyboard (`TCA8418`)**: Upgraded in Rev B from discrete switches/keycaps to **paste-free ENIG concentric gold PCB contacts**, **55 rear-mounted `BAT54WS` diodes** (100% flat front dome zone), and a **1.35 mm PSA Ø5 mm stainless snap-dome + embossed matte PET overlay** ([keyboard layout](docs/assets/keyboard.svg)) seated in a 1.45 mm pocket for an **18.0 mm ergonomic lower grip** and ~\$10/unit BOM reduction.
- **Always-On `CP2102N` USB-C UART + Dedicated Native USB for 4G**: Self-powered `CP2102N-A02-GQFN24` with standard Espressif DevKitC `DTR/RTS` auto-reset gives continuous charging, flashing (`esptool`), and serial debugging **while 4G runs**. ESP32-S3 native USB (`GPIO19/20`, **97.521/97.521 mm** matched pair) connects directly and exclusively to the Mini-PCIe 4G slot with zero USB mux overhead.
- **Hardware-Enforced `[Y/N]` Safety Gate + Instant `CTX / AUTO` Control**: AI-suggested SSH connections, shell commands, and workspace file edits pop up in an orange approval card bound to the exact session and idle prompt — **nothing executes until you press physical `Y` or `Enter`**. Toggle `CTX ↔ AUTO` per host or live via `/auto` / `/ask`, or enter `/private` anytime.
- **100% BYOK · Zero Monthly Fees · 12-Step Incident Harness**: Ships with **zero bundled API keys or locked-in models**. Connect OpenAI, OpenRouter (paid or `:free`), Groq, Zhipu, custom HTTPS endpoints, or **zero-cost private-LAN Ollama / vLLM / llama.cpp** (no key needed), with MicroSD `/sdcard/incident/` log overflow (`grep`/`read`), live 21-bar voice waveform PTT, and editable STT models.
- **Parametric 3D Mechanical Enclosure CAD**: Complete **128 × 149 mm** stepped enclosure (**26.95 mm** 18650 bay / **18.00 mm** lower grip) with **6 watertight STL + 6 OpenCASCADE STEP solids** (`Front_Shell`, `Dome_Keyboard_Overlay`, `Rear_Chassis`, `Service_Door`, `PTT_Actuator`, and `Full_Enclosure_Assembly`).

---

## Rev B Technical Specifications

| Category | Specification |
| --- | --- |
| **Board** | 122 × 143 × 1.60 mm 4-layer ENIG FR-4 PCB (KiCad 10.0.6: **0 ERC errors/warnings**, **0 DRC violations**, **0 parity mismatches**, CERN-OHL-S v2) |
| **MCU** | Pre-certified `ESP32-S3-WROOM-1-N16R8` (240 MHz dual-core, 16 MB Flash, 8 MB Octal PSRAM) |
| **Ethernet (Rev B)** | Davicom `DM9051NP` 10/100 SPI3 MAC/PHY + HanRun `HR911105A` side RJ45 MagJack (2 kV chassis isolation + PHY-side ESD) |
| **USB-C Console & 4G USB** | Self-powered `CP2102N-A02-GQFN24` UART0 + stock `esptool` DevKitC `DTR/RTS` auto-reset (`Q10`/`Q11`); ESP32-S3 native USB (`97.52 mm` matched pair) dedicated exclusively to Mini-PCIe 4G (`GPIO18` & `GPIO47` free) |
| **Display** | 4.0" 480×320 landscape TFT (`ST7796S` SPI2) + capacitive touch, PWM backlight |
| **Metal-Dome Keyboard** | 55-key SSH-first QWERTY: Ø5 mm stainless snap-dome sheet (0.35 mm) + embossed matte PET overlay (0.85 mm, 1.35 mm peak) over paste-free ENIG front contacts; `TCA8418` 6×10 I2C matrix + 55 rear `BAT54WS` diodes |
| **Voice** | Digital I2S MEMS Mic (`Knowles SPH0645LM4H-B`) + side tactile orange PTT key + live 21-bar waveform UI |
| **Storage** | MicroSD (TF) push-push slot + 3.875 MiB internal LittleFS + on-device WPA2 Web Key Upload portal |
| **Power** | Standalone USB-C 5 V (`BQ25895` + `TPS63060`) + removable `Keystone 1042` 18650 bay *(cell BYO)* + physical power slide switch |
| **Cellular** | 52-pin Mini-PCIe USB-mode WWAN slot (dedicated native USB, `LTC3119` 3.8 V + `AP2127K` 3.3 V Pin-24) + Nano-SIM *(modem BYO)* |
| **Enclosure CAD** | Parametric 128 × 149 mm shell (26.95 mm bay / 18.00 mm grip / 1.45 mm dome pocket; 6 watertight STL + 6 STEP solids) |

---

## Repository Contents

- [`docs/`](docs/) — Static pre-launch website ready for GitHub Pages (`https://ghkjgod.github.io/CoTerm-1/`), interactive demo, high-resolution visuals, and [Chinese Operation Manual](docs/USER_MANUAL.md)
- [`hardware_rev_b/`](hardware_rev_b/) — **Complete Rev B Open Hardware & Enclosure CAD Package** (KiCad 10 schematics & 4-layer ENIG PCB, 13-page schematic PDF, 3D PCB STEP, Gerber preview, ERC/DRC reports, BOM with cost delta, `interfaces.md`, `verification.md`, **6 watertight enclosure STLs + 6 STEP solids**, engineering drawing, CERN-OHL-S v2 license)
- [`hardware-preview/`](hardware-preview/) — Rev A baseline verification artifacts (12-page schematic PDF, ERC/DRC reports, BOM, pinout)
- [`campaign/`](campaign/) — Crowd Supply campaign copy, video storyboards, community launch kit, and Rev B metal-dome keyboard & enclosure brief
- [`cloud/gcp-waitlist/`](cloud/gcp-waitlist/) — Optional zero-domain, \$0 Always-Free GCP Cloud Run + Firestore + Firebase Hosting pre-launch waitlist stack

> **Open-Source Release Note**: This public pre-launch repository hosts the complete Rev B open-hardware KiCad design & 3D enclosure CAD package, Rev A baseline verification files, campaign press kit, operation manual, and pre-launch site. The full cross-platform C99/C11 firmware and PC SDL2 simulator will be published openly alongside the Crowd Supply launch.
