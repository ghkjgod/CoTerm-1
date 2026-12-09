# CoTerm-1 — Pocket Open-Source SSH, Wired Ethernet & AI Cyberdeck

> **Coming Soon on Crowd Supply** · Live Preview Page: [https://ghkjgod.github.io/CoTerm-1/](https://ghkjgod.github.io/CoTerm-1/)

![CoTerm-1 Rev B Wired Ethernet Hero](docs/assets/06_revb_ethernet_hero.png)

**CoTerm-1** is a pocket-sized, ESP32-S3 Linux administration cyberdeck combining a **native `libssh2` terminal (Ed25519 + RSA + 80×24 full-screen TUI)**, **Rev B 10/100 wired RJ45 Ethernet (`DM9051NP`)**, and a side-by-side **BYOK AI Assistant** gated by **physical `[Y/N]` hardware-key approval** — zero monthly subscriptions, zero locked-in models, zero glued pouch batteries, and modular **BYO 18650 & Mini-PCIe 4G LTE** expansion.

---

## Product Views, Rev B Hardware & Tactile 2.0 Firmware UI

| Rev B Wired Ethernet Hero (Tactile 2.0 UI) | Authentic LVGL 9.3 480×320 Interface |
| :---: | :---: |
| ![Rev B Hero](docs/assets/06_revb_ethernet_hero.png) | ![Live UI Grid](docs/assets/04_ui_showcase_grid.png) |

| Rev B 4-Layer PCB (DM9051NP + HR911105A RJ45) | Orthographic Three-View |
| :---: | :---: |
| ![Rev B 3D PCB](docs/assets/07_revb_pcb_3d.png) | ![Three-View](docs/assets/01_three_view_final.png) |

| Modular Rear Bay (BYO 18650 & Mini-PCIe 4G) | KiCad 10 Open Hardware Overview |
| :---: | :---: |
| ![Modular Rear Bay](docs/assets/03_rear_modular_bay_annotated.png) | ![KiCad 10 PCB](docs/assets/05_kicad_hardware_overview.png) |

---

## Key Highlights

- **Real Native SSH + 80×24 TUI + Rev B Wired RJ45**: Runs `libssh2` + Monocypher (**Ed25519 / X25519 / RSA**), strict `SHA256:` host key pinning, 256-color VT100/ANSI, mouse reporting, one-tap 80×24 full-screen toggle (`vim`, `htop`, `tmux`), **Rev B 10/100 wired Ethernet (`DM9051NP` SPI3 + `HR911105A` MagJack)**, and read-only local network diagnostic tools (`net_info`, `net_dns`, `net_ping`, `net_port_check`).
- **Hardware-Enforced `[Y/N]` Safety Gate + Instant `CTX / AUTO` Control**: AI-suggested SSH connections, shell commands, and workspace file edits pop up in an orange approval card bound to the exact session and idle prompt — **nothing executes until you press physical `Y` or `Enter`**. For trusted lab machines, toggle `CTX ↔ AUTO` per host or live in-session via the top bar pill, Quick Actions `A`, or `/auto` / `/ask` (offline pause/resume supported; ad-hoc SSH, file writes, and `/private` always enforce approval).
- **Single-Key Tactile UX + Live 21-Bar Voice Waveform**: Single-key focus (`Tab`), single-key Quick Actions (`Esc` + `1–9`/`0`/`-`/`=` + persistent bottom bar), and an inline 21-bar real-time PCM audio waveform right inside the AI input box while holding PTT so the left SSH terminal stays visible.
- **100% BYOK · Zero Monthly Fees · Model-Agnostic**: Ships with **zero bundled API keys or locked-in models**. Bring any OpenAI-compatible HTTPS endpoint (**OpenAI**, **OpenRouter** paid or `:free` models, **Groq**, **Zhipu**, or custom gateway), point to a **zero-cost private-LAN Ollama / vLLM / llama.cpp** server (no API key needed), or turn AI off completely. Both LLM and voice STT models are user-configurable on-device.
- **On-Demand Wi-Fi Key Upload**: Launch a temporary 8-character random-password WPA2 `CoTerm-1-Setup` hotspot anytime from Settings to push SSH private keys and API keys write-only from your phone or laptop browser.
- **55-Key SSH-First QWERTY Matrix + Modular BYO Power/4G**: 5 physical rows (`TCA8418` 6×10 matrix w/ diodes, [keyboard layout](docs/assets/keyboard.svg)). Standard Edition ships **without** an 18650 cell or Mini-PCIe 4G card (runs directly from **USB-C 5 V**) to avoid lithium-ion shipping bottlenecks and regional cellular band lock-in.

---

## Rev B Technical Specifications

| Category | Specification |
| --- | --- |
| **Board** | 122 × 143 × 1.60 mm 4-layer FR-4 PCB (KiCad 10: **0 ERC errors/warnings**, **0 DRC violations**, CERN-OHL-S v2) |
| **MCU** | Pre-certified `ESP32-S3-WROOM-1-N16R8` (240 MHz dual-core, 16 MB Flash, 8 MB Octal PSRAM) |
| **Ethernet (Rev B)** | Davicom `DM9051NP` 10/100 SPI3 MAC/PHY + HanRun `HR911105A` side RJ45 MagJack (2 kV chassis isolation + ESD diodes) |
| **Display** | 4.0" 480×320 landscape TFT (`ST7796S` SPI2) + capacitive touch, PWM backlight |
| **Keyboard** | 55-key SSH-first QWERTY (`TCA8418` 6×10 I2C matrix + steering diodes) |
| **Voice** | Digital I2S MEMS Mic (`Knowles SPH0645LM4H-B`) + side tactile orange PTT key + live 21-bar waveform UI |
| **Storage** | MicroSD (TF) push-push slot + 3.875 MiB internal LittleFS |
| **Power** | Standalone USB-C 5 V (`BQ25895` + `TPS63060`) + removable `Keystone 1042` 18650 bay *(cell BYO)* |
| **Cellular** | 52-pin Mini-PCIe USB-mode WWAN slot (`LTC3119` 3.8 V + 3.3 V Pin-24, `FSUSB42` USB mux, UART0 debug header) + Nano-SIM *(modem BYO)* |

---

## Repository Contents

- [`docs/`](docs/) — Static pre-launch website ready for GitHub Pages (`https://ghkjgod.github.io/CoTerm-1/`), high-resolution visuals, and [Chinese Operation Manual](docs/USER_MANUAL.md)
- [`hardware_rev_b/`](hardware_rev_b/) — **Complete Rev B Open Hardware Package** (KiCad 10 schematics & 4-layer PCB, 13-page schematic PDF, 3D STEP, Gerber preview, ERC/DRC reports, BOM with cost delta, `interfaces.md`, `verification.md`, CERN-OHL-S v2 license)
- [`hardware-preview/`](hardware-preview/) — Rev A baseline verification artifacts (12-page schematic PDF, ERC/DRC reports, BOM, pinout)
- [`campaign/`](campaign/) — Crowd Supply campaign copy, video storyboards, community launch kit, and keyboard/industrial brief
- [`cloud/gcp-waitlist/`](cloud/gcp-waitlist/) — Optional zero-domain, \$0 Always-Free GCP Cloud Run + Firestore + Firebase Hosting pre-launch waitlist stack

> **Open-Source Release Note**: This public pre-launch repository hosts the complete Rev B open-hardware KiCad design package, Rev A baseline verification files, campaign press kit, operation manual, and pre-launch site. The full cross-platform C99/C11 firmware and PC SDL2 simulator will be published openly alongside the Crowd Supply launch.
