# CoTerm-1 — Pocket Open-Source SSH, Wired Ethernet & AI Cyberdeck (Rev B)

> **Crowd Supply Campaign Page Draft (English — Aligned to Rev B Metal-Dome Hardware & Tactile 2.0 Firmware)**
> *Note: Replace `[INSERT ...]` placeholders with final EVT photos and uncut verification video before campaign launch.*

---

## Short Tagline (<= 120 chars)
Open-source ESP32-S3 pocket SSH cyberdeck: wired RJ45, 55-key metal-dome keyboard, BYOK AI & physical `[Y/N]` safety.

---

## The Pitch: Fix Production Servers Without Pulling Out a Laptop—or Trusting a Black-Box AI

Every sysadmin, DevOps engineer, and homelab builder knows the feeling: an alert fires while you're away from your desk, standing in a cramped server closet, or on the train. Typing `Ctrl+C`, pipes, and `vim` commands on a smartphone glass keyboard is miserable—and balancing a full laptop in a dark rack isn't always realistic.

At the same time, modern LLMs are genuinely useful for triaging logs and crafting shell diagnostics, yet almost every "AI hardware gadget" locks you into a proprietary cloud, charges a monthly subscription, and hides what executes on your machines.

**CoTerm-1 (Rev B)** is a pocket-sized, open-source cyberdeck engineered specifically for real Linux & rack administration:

- **Native SSH + 80×24 TUI + Wired RJ45 Ethernet**: Built on `libssh2` + Monocypher with full VT100/ANSI emulation, 256-color/RGB support, mouse reporting, Ed25519 & RSA keys, strict SHA256 host pinning, instant toggle between a **36×13 split screen** and an **80×24 full-screen terminal** (`vim`, `htop`, `tmux`), and a **Rev B `DM9051NP` 10/100 wired RJ45 MagJack** for dark server closets.
- **Adaptive Multi-Network Split-Routing (Rack LAN + Cloud AI)**: Plug wired RJ45 Ethernet into an isolated management VLAN for local SSH while **4G LTE or Wi-Fi** simultaneously provides internet uplink to your cloud LLM & STT APIs—or point straight to a zero-cost private-LAN Ollama / vLLM server over Ethernet or Wi-Fi.
- **Side-by-Side AI Assistant with Hardware-Key `[Y/N]` Safety**: The right pane automatically reads your recent terminal context (with sensitive-pattern filtering and an instant `/private` kill switch) and scales to multi-step incident triage with MicroSD overflow logs. When the assistant proposes an SSH connection or shell command, **nothing runs automatically by default**—an orange approval card requires a **physical `Y` / `Enter` key press**. Touchscreens and voice commands cannot override hardware approval.
- **Bring Your Own Key (BYOK) · Zero Monthly Fees · Model-Agnostic**: Ships with **zero bundled API keys or locked-in models**. Connect OpenAI, OpenRouter (paid or `:free` models), Groq, Zhipu, custom HTTPS OpenAI-compatible gateways, or **zero-cost private-LAN Ollama / vLLM / llama.cpp**—or turn AI off completely. Both LLM and voice STT models, reasoning depth, token limits, and system prompts are configurable on-device.
- **55-Key Stainless Metal-Dome Membrane + Always-On USB-C UART + Modular 18650 / 4G**: Powered by a pre-certified **ESP32-S3-WROOM-1-N16R8**, a **4.0" 480×320 IPS display**, a sleek **1.35 mm embossed PET + Ø5 mm stainless metal-dome keyboard** (`TCA8418` matrix), an onboard **`CP2102N` always-on USB-C UART with DevKitC auto-flash** (leaving ESP32-S3 native USB dedicated exclusively to the 4G slot!), a **removable 18650 bay**, and a **52-pin Mini-PCIe 4G LTE + Nano-SIM bay**.

---

## Key Features & Engineering Highlights

### 1. A Real SSH Client + Rack Ethernet, Not a Serial Toy
CoTerm-1 runs a native non-blocking `libssh2` client directly on the ESP32-S3—no tethered phone app or relay server required.
- **Modern Cryptography**: OpenSSH **Ed25519** and **RSA** private keys (encrypted or unencrypted), password auth, and strict `SHA256:` host fingerprint verification.
- **Full-Screen 80×24 TUI Mode**: Press `Fn+8` (or `F8`) to switch seamlessly from the split-screen layout to an `80×24` `xterm-256color` PTY with live `window-change`, alternate screen buffer, DEC line drawing, `F1–F12`, and mouse reporting.
- **Rev B 10/100 Wired RJ45 + Multi-Network Adaptive Routing**: `DM9051NP` SPI3 MAC/PHY + `HR911105A` shielded MagJack (2 kV chassis isolation + PHY-side ESD) paired with local `net_info`, `net_dns`, `net_ping`, and `net_port_check` tools. Designed for mixed-link rack operations where RJ45 reaches an air-gapped management LAN while 4G/Wi-Fi carries AI model access.

### 2. Human-in-the-Loop Hardware `[Y/N]` Safety Approval
Letting an AI touch a Linux shell demands strict boundaries enforced in firmware, not just in prompts:
- **Physical Approval Gate**: Every proposed SSH connection, shell command, or workspace file write triggers an orange approval card bound to the exact active SSH connection ID, terminal revision, and idle prompt state. Confirm with physical **`Y` / `Enter`** or reject with **`N` / `Esc`**. Approvals expire after 90 seconds, on disconnect, focus switch, or manual typing.
- **Opt-In Per-Host & Live Session `CTX ↔ AUTO`**: For trusted lab/sandbox machines, toggle per-host or live session `CTX ↔ AUTO` via the top status bar, Quick Actions `A`, or `/auto` / `/ask`, with clear badges and an instant `Stop` abort button.
- **Privacy & Credential Isolation**: Type `/private` anytime to immediately cut terminal context sharing and block command injection. SSH private keys and API credentials are read exclusively by local transport adapters and are never exposed to the model or file tools.

### 3. BYOK AI Assistant, 12-Step Incident Triage & Voice Push-to-Talk
- **Zero Lock-In · Cloud or Private LAN**: Configure OpenAI, OpenRouter (`:free` or paid), Groq, Zhipu, any custom HTTPS OpenAI-compatible endpoint (Chat Completions or Responses API), or **zero-cost private-LAN Ollama / vLLM / llama.cpp** directly from Settings or slash commands (`/model`, `/think`, `/tokens`, `/temp`, `/prompt`).
- **Multi-Step Log Overflow on MicroSD**: Long diagnostic outputs spill automatically into `/sdcard/incident/` slots with built-in `grep` and paginated `read` tools so the assistant can inspect multi-kilobyte server logs without exhausting ESP32 RAM.
- **Hands-Free Voice Triage (Live 21-Bar Waveform)**: Hold the tactile orange side **PTT button**, watch the inline 21-bar PCM voice waveform right inside the AI input box while keeping your SSH terminal visible, and transcribe via your chosen provider & STT model (**OpenAI**, **Cloudflare Workers AI**, **Groq**, or **Off**).
- **Zero-Card Fallback & On-Demand Wi-Fi Key Upload**: Works with or without a MicroSD card via internal LittleFS wear-leveled storage, plus an on-device temporary WPA2 **`CoTerm-1-Setup`** hotspot (random 8-character password, 5-minute timeout) to upload SSH/API keys write-only from any browser.

### 4. Flush 55-Key Stainless Metal-Dome Membrane Keyboard (Linux & Vim First)
Rev B upgrades the keyboard from bulky discrete switches and molded keycaps to an industrial **55-key embossed matte PET membrane laminated over Ø5 mm stainless-steel snap domes** (the same rugged, crisp tactile construction used in industrial handhelds and field instruments):
- **Dedicated SSH & Vim Keys**: Real **`Esc`**, **`Tab`**, **`Ctrl`**, **`Fn`**, **`Alt`**, **`Shift`**, centered **18 mm `Space`**, **`Backspace`**, single **`Enter`**, `F1–F10` sub-legends, and a **4-way arrow cluster**.
- **Hardware Matrix & Flat ENIG DFM**: Driven by a **`TCA8418` I2C matrix controller** (6×10 electrical scan, hardware debouncing, 10-event FIFO, `KEY_IRQ` interrupt). All 55 gold-plated concentric contacts are **paste-free ENIG on `F.Cu`** while all 55 `BAT54WS` anti-ghosting diodes sit cleanly on `B.Cu`, giving a 100% flat front dome zone, a slim **1.35 mm keyboard stack**, a **18.0 mm ergonomic lower grip**, IP-friendly dust/splash resistance, and ~\$10/unit BOM savings.
- **Bilingual Ready**: English default with built-in offline Simplified Chinese Pinyin IME (24 px bottom candidate bar via `Fn+Space`).

### 5. Always-On USB-C UART + Dedicated Native USB 4G + Modular 18650 Bay
Rev B eliminates USB sharing compromises and glued-in pouch batteries:
- **Always-On `CP2102N` USB-C UART & Auto-Flash**: USB-C connects to a self-powered `CP2102N-A02-GQFN24` bridge with standard Espressif DevKitC `DTR/RTS` auto-download circuitry—so you can charge, flash with stock `esptool`, and watch UART0 serial logs **even while the 4G LTE modem is actively running**. Turning off the physical slide power switch gives nominal 0 µA bridge draw with no back-powering path.
- **Dedicated Native USB for Mini-PCIe 4G**: ESP32-S3 native USB (`GPIO19/20`) runs directly to the 52-pin Mini-PCIe slot (`pins 36/38`, length-matched **97.521 / 97.521 mm**) with zero USB mux overhead—supporting PPP over CDC/ACM, dynamic multi-modem port discovery (H7690C, SIMCom A76xx/SIM7670, Quectel, generic), and NVS fast-reconnect caching.
- **Removable 18650 Battery Bay**: Snap in any standard flat-top 18650 Li-Ion cell—or run CoTerm-1 **directly from USB-C 5 V with no battery installed** via `BQ25895` power-path management.

---

## Technical Specifications (CoTerm-1 Rev B)

| Category | Specification |
| --- | --- |
| **Board & Open Hardware** | 122 × 143 × 1.60 mm 4-layer ENIG FR-4 PCB (KiCad 10.0.6 verified: **0 ERC errors/warnings**, **0 DRC violations**, **0 schematic parity mismatches**, CERN-OHL-S v2) |
| **MCU** | Pre-certified `ESP32-S3-WROOM-1-N16R8` (Dual-core Xtensa LX7 @ 240 MHz, 16 MB Flash, 8 MB Octal PSRAM) |
| **Wired Ethernet** | Davicom `DM9051NP` 10/100 SPI3 MAC/PHY + HanRun `HR911105A` side RJ45 MagJack w/ 2 kV chassis isolation & PHY-side ESD protection |
| **USB-C Console & Flashing** | Self-powered `CP2102N-A02-GQFN24` USB-to-UART bridge + stock `esptool` DevKitC `DTR/RTS` auto-reset (`Q10`/`Q11`) + 470 Ω isolated `J2` 3.3 V UART0 header |
| **Display** | 4.0" 480×320 landscape TFT (`ST7796S` 14-pin 0.5 mm FFC SPI2) + optional capacitive touch (`FT6336U`), inverted PWM backlight |
| **Metal-Dome Keyboard** | 55-key SSH-first QWERTY: 0.35 mm PSA Ø5 mm stainless snap-dome array + 0.85 mm embossed matte PET overlay (1.35 mm peak stack) over paste-free ENIG front contacts; `TCA8418` 6×10 I2C matrix + 55 rear `BAT54WS` diodes |
| **Audio Input** | Digital I2S MEMS Microphone (`Knowles SPH0645LM4H-B`) + side tactile orange PTT key + live 21-bar waveform UI |
| **Storage** | Push-push MicroSD (TF) card slot (SDMMC 1-bit, FAT32) + 3.875 MiB internal LittleFS user storage |
| **Wireless & Cellular** | 2.4 GHz Wi-Fi 802.11 b/g/n + BLE 5.0 (`ESP32-S3-WROOM-1`) + 52-pin Mini-PCIe USB-mode WWAN slot (**dedicated ESP32-S3 native USB**, 97.52 mm matched pair; switched `LTC3119` 3.79 V main + `AP2127K` 3.3 V Pin-24) + ESD-protected Nano-SIM *(modem & LTE antenna BYO)* |
| **Power (Modular)** | USB-C 5 V (`BQ25895` power-path + `TPS63060` 3.3 V buck-boost — standalone boot with no battery) + removable `Keystone 1042` 18650 holder w/ reverse-insertion MOSFET & `DW01` protection + NTC probe + physical slide power switch *(18650 cell BYO)* |
| **Enclosure & 3D CAD** | Parametric **128 × 149 mm** smoked translucent PC/ABS shell (**26.95 mm** battery bay / **18.00 mm** ergonomic lower grip / **1.45 mm** flush keyboard pocket), removable 4-screw rear service door; **6 watertight STL + 6 OpenCASCADE STEP solids** |
| **Firmware Stack** | ESP-IDF 6.0.1, LVGL 9.3 Tactile 2.0, `libssh2` + Monocypher 4.0.3 (Ed25519 + X25519 + RSA), 100% cross-platform C99/C11 core + PC SDL2 simulator |

---

## How CoTerm-1 Compares

| Feature | **CoTerm-1 (Rev B)** | ClockworkPi uConsole | LilyGO T-Deck | Smartphone + SSH App |
| --- | --- | --- | --- | --- |
| **Instant-On Boot** | **~2 seconds (ESP32-S3)** | 20–40 s (Linux SBC) | ~2 s (ESP32-S3) | Instant (unlocked) |
| **Native SSH + 80×24 TUI + Wired RJ45** | **Yes (`libssh2`, Ed25519/RSA, RJ45)** | Yes (no RJ45) | Community/DIY | Adapter needed |
| **Built-in AI Side-Pane w/ Hardware `[Y/N]` Gate** | **Yes (Core Design)** | DIY | No | No hardware gate |
| **BYOK Zero-Subscription AI + Voice PTT** | **Yes (Cloud or LAN Ollama)** | DIY | No | Separate apps |
| **Tactile 55-Key SSH Keyboard** | **Yes (Flush Metal-Dome Membrane)** | Yes (larger) | Small BB-style | Glass screen only |
| **Always-On USB-C UART + Dedicated 4G Bay** | **Yes (CP2102N + Direct 4G USB)** | Shared USB | No 4G bay | Sealed phone |
| **Removable 18650 Battery** | **Yes (Modular BYO + USB-C boot)** | Yes | Glued LiPo | Sealed battery |

---

## What's in the Box

### CoTerm-1 Rev B Standard Edition (Modular BYO)
- 1× Assembled **CoTerm-1 Rev B** Handheld Terminal (4.0" IPS, 55-key stainless metal-dome embossed membrane keyboard, wired RJ45 Ethernet, translucent smoked shell, internal 4G FPC antenna pre-routed)
- 1× USB-C Data, UART & Power Cable
- 1× Quick Start Card (Setup wizard, SSH key upload, and keyboard cheat sheet)

> **Why no 18650 battery or 4G modem in the Standard Edition?**
> Shipping loose lithium-ion cells internationally adds heavy dangerous-goods surcharges and customs delays, while cellular frequency bands vary sharply across North America, Europe, and APAC. Leaving the 18650 holder and Mini-PCIe bay modular lets you plug in a local high-grade 18650 cell (or run purely over USB-C) and choose the exact 4G card for your carrier—keeping the base unit affordable, repairable, and easy to ship worldwide.

---

## Open Source & Transparency

CoTerm-1 is built in the open so you can audit every line of code and every copper trace:
- **Firmware & PC Simulator**: Full C99/C11 codebase, LVGL 9.3 Tactile 2.0 UI, VT100 parser, `libssh2` integration, and Windows/Linux SDL2 desktop simulator.
- **Rev B Hardware Design**: Complete **KiCad 10** 13-page schematics, 4-layer ENIG PCB layout (0 ERC / 0 DRC), Gerber preview, BOM with Rev A cost delta, and verification logs (CERN-OHL-S v2).
- **Parametric 3D Enclosure CAD**: Open Python CAD scripts plus **6 watertight STL and 6 STEP solids** (`Front_Shell`, `Dome_Keyboard_Overlay`, `Rear_Chassis`, `Service_Door`, `PTT_Actuator`, and `Full_Enclosure_Assembly`) so you can customize grips, mounts, or color shells.
- **Browse Now**: **[https://github.com/ghkjgod/CoTerm-1](https://github.com/ghkjgod/CoTerm-1)** · Live Interactive Demo: **[https://ghkjgod.github.io/CoTerm-1/demo.html](https://ghkjgod.github.io/CoTerm-1/demo.html)**

---

## Manufacturing, Verification & Fulfillment

1. **Pre-Certified Wireless Core**: Using `ESP32-S3-WROOM-1-N16R8` simplifies FCC Part 15B / CE / RoHS testing ahead of mass production.
2. **Streamlined Metal-Dome Assembly**: Replacing 55 individual SMD tact switches and molded keycaps with ENIG PCB contacts + a single laminated stainless snap-dome & embossed PET sheet removes 55 pick-and-place mechanical parts, cuts estimated 100-unit base BOM by **\$10.00/unit (\$91.42)**, and improves tactile uniformity and dust sealing.
3. **Global Fulfillment**: All orders will be fulfilled via Crowd Supply and Mouser Electronics for reliable international shipping and customs handling.

---

## Frequently Asked Questions (FAQ)

**Q: Can I use wired RJ45 for an offline server rack while still using AI?**
A: Yes—CoTerm-1 Rev B is designed for adaptive multi-network operation: connect wired RJ45 Ethernet to an isolated management LAN for SSH while 4G LTE or Wi-Fi simultaneously provides internet uplink for your cloud LLM/STT APIs (or run a zero-cost private-LAN Ollama / vLLM server right inside the LAN).

**Q: Can I flash or debug over USB-C while the 4G modem is active?**
A: Yes. Rev B adds a dedicated self-powered `CP2102N` USB-to-UART bridge with stock `esptool` auto-reset on the USB-C port, while ESP32-S3 native USB (`GPIO19/20`) connects exclusively to the Mini-PCIe 4G bay—zero USB mux conflicts.

**Q: Does CoTerm-1 require a cloud account, bundled AI model, or monthly subscription?**
A: Never. CoTerm-1 ships with **zero bundled API keys** and is 100% BYOK & model-agnostic. Point it at any OpenAI-compatible HTTPS provider, run zero-cost local models over private LAN, or turn AI off completely.

**Q: Can I use it without an 18650 battery?**
A: Yes. The onboard `BQ25895` power-path circuit powers CoTerm-1 cleanly directly from any standard USB-C 5 V source with no battery installed.

**Q: Can the AI Assistant run destructive commands without asking me?**
A: No—by default, every SSH connection and command requires pressing the physical `Y` or `Enter` key on the keyboard. Per-host auto-approve is strictly opt-in, visibly marked in the UI, and can be halted instantly.
