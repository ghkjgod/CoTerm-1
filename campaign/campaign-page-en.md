# CoTerm-1 — Pocket Open-Source SSH Terminal with Hardware-Approved AI Assistant

> **Crowd Supply Campaign Page Draft (English — Ready for Editorial Review)**
> *Note: Replace `[INSERT ...]` placeholders with final EVT photos, verified Rev A BOM numbers, and exact dimensions once hardware bring-up is complete.*

---

## Short Tagline (<= 120 chars)
An open-source ESP32-S3 pocket cyberdeck with native SSH, full 80×24 TUI support, BYOK AI, and hardware-key `[Y/N]` safety approval.

---

## The Pitch: Fix Production Servers Without Pulling Out a Laptop—or Trusting a Black-Box AI

Every sysadmin, DevOps engineer, and homelab builder knows the feeling: an alert fires while you're away from your desk, in a server closet, or on the train. Typing `Ctrl+C`, pipes, and `vim` commands on a smartphone glass keyboard is miserable—and pulling out a full laptop in a cramped rack or on a commute isn't always practical.

At the same time, modern LLMs are genuinely useful for triaging logs and crafting shell diagnostics, yet almost every "AI hardware gadget" on the market locks you into a proprietary cloud, charges a monthly subscription, and gives you zero transparency over what runs on your machines.

**CoTerm-1** is a pocket-sized, open-source cyberdeck built specifically for real Linux administration:

- **Native SSH + Real TUI**: Built on `libssh2` with full VT100/ANSI emulation, 256-color/RGB support, mouse reporting, Ed25519 & RSA keys, host fingerprint verification, and instant toggle between a **36×13 split screen** and an **80×24 full-screen terminal** for `vim`, `htop`, and `tmux`.
- **Side-by-Side AI Assistant with Hardware-Key Safety**: The right pane automatically reads your last 30 lines of terminal output (with sensitive-pattern filtering and an instant `/private` pause mode). When the assistant proposes a shell command or SSH connection, **nothing runs automatically by default**—an orange approval card appears and requires a **physical `Y` / `Enter` key press** on the tactile keyboard. Touchscreens and voice commands cannot override hardware approval.
- **Bring Your Own Key (BYOK) · Zero Monthly Fees · Model-Agnostic**: Ships with **zero bundled API keys or locked-in models**. Connect your own **OpenAI, OpenRouter (paid or `:free` models), Groq, Zhipu, custom HTTPS OpenAI-compatible gateway, or zero-cost private LAN Ollama / vLLM / llama.cpp** server via MicroSD or internal Flash—or run without AI at all. Both LLM and voice STT models are user-configurable on-device. Your API keys and SSH private keys stay local on the device and are never exposed to the model.
- **Modular, Repairable Hardware**: Powered by a pre-certified **ESP32-S3 (16 MB Flash / 8 MB Octal PSRAM)**, a crisp **4.0" 480×320 IPS display**, a **55-key SSH-first QWERTY thumb keyboard**, a **side Push-to-Talk (PTT) button** with digital I2S mic, a **removable 18650 battery bay**, and a **52-pin Mini-PCIe 4G LTE + Nano-SIM expansion bay**.

---

## Key Features & Engineering Highlights

### 1. A Real SSH Client, Not a Serial Toy
CoTerm-1 runs a native non-blocking `libssh2` client directly on the ESP32-S3—no tethered phone app or relay server required.
- **Modern Cryptography**: Supports **Ed25519** and **RSA** private keys (encrypted or unencrypted) as well as password authentication.
- **Strict Host Verification**: Pin `SHA256:` server host fingerprints per profile, or verify unknown hosts manually on the terminal before authentication proceeds.
- **Full-Screen 80×24 TUI Mode**: Press `Fn+8` to switch seamlessly from the split-screen AI layout (`36×13`) to an `80×24` `xterm-256color` PTY with live `window-change` notification, alternate screen buffer, DEC line drawing, function keys `F1–F12`, and touch/mouse reporting.

### 2. Human-in-the-Loop Hardware `[Y/N]` Safety Approval
Letting an AI touch a Linux shell demands strict boundaries. CoTerm-1 enforces security in firmware, not just in prompts:
- **Physical Approval Gate**: Every proposed SSH connection, shell command, or workspace file write triggers an orange approval card tied to the exact active SSH connection ID, terminal revision, and idle prompt state. Confirm with physical **`Y` / `Enter`** or reject with **`N` / `Esc`**. Approvals automatically expire after 90 seconds, on disconnect, on focus switch, or if you start typing manually.
- **Opt-In Per-Host Auto-Approve**: For trusted lab/sandbox machines, you can explicitly enable persistent per-host auto-execution (`auto_ssh`) with clear on-screen badges, an immediate hardware/UI `Stop` button, and a hard cap of 4 chained steps per query.
- **Privacy & Credential Isolation**: Type `/private` anytime to immediately cut terminal context sharing and block command injection. SSH private keys and API credentials are read exclusively by local transport adapters and are never accessible to AI file tools (which are strictly sandboxed to `/sdcard/work/` and `/flash/work/`).

### 3. BYOK AI Assistant + Customizable Voice Push-to-Talk
- **Zero Lock-In · Cloud or Private LAN**: No pre-packaged AI subscription and no bundled cloud model commitment. Choose OpenAI, OpenRouter (including `:free` models), Groq, Zhipu, any custom HTTPS OpenAI-compatible gateway, or a **zero-cost private-LAN local LLM (`Local (Ollama)` / vLLM / llama.cpp over `http://` on RFC1918 / `.local` networks with no API key required)**—configured directly from on-device Settings, the first-boot wizard, or plain-text `models.json` / `hosts.toml`. Public endpoints remain strictly HTTPS.
- **Hands-Free Voice Triage (User-Selectable STT Model)**: Hold the tactile orange side **PTT button**, speak your question (e.g., *"Connect to prod-web and check why nginx failed"*), and release. Audio is captured via the digital I2S MEMS microphone and transcribed via your chosen provider & STT model (**OpenAI**, **Cloudflare Workers AI**, or **Groq**—all user-selectable and editable on-device, with auto language detection), or disabled completely.
- **Natural-Language SSH Even Before Connecting**: When no SSH session is open, ask AI Assistant in plain English (or by voice) to connect to any saved host in Flash/TF, reconnect to your last-used server, or even open a temporary ad-hoc connection by stating an unsaved `host`, `port`, `username`, and `password`. Ad-hoc connections always enforce physical `[Y/N]` approval and host fingerprint verification, wipe the temporary password right after login, and scrub it from saved session logs.
- **Zero-Card Fallback & On-Demand Wi-Fi Key Upload**: Works with or without a MicroSD card thanks to internal LittleFS storage with dynamic wear leveling. Need to load an Ed25519 private key or long API key without pulling the TF card? Launch the on-device **`CoTerm-1-Setup` temporary WPA2 hotspot** (protected by a fresh on-screen 8-character password, single-client, 5-minute timeout) anytime from Settings and upload keys write-only from your phone or laptop browser.

### 4. Tactile 55-Key Keyboard Designed for Linux & Vim
Unlike generic thumb keyboards that omit essential terminal keys, CoTerm-1 Rev A integrates a dedicated **`TCA8418` I2C matrix controller** with a **55-key SSH-first QWERTY layout**:
- Dedicated **`Esc`**, **`Tab`**, **`Ctrl`**, **`Fn`**, **`Alt`**, **`Shift`**, centered **`Space`**, **`Backspace`**, single **`Enter`**, and a full **4-way arrow cluster**.
- Hardware debouncing and FIFO buffering prevent dropped characters during fast typing.
- Full bilingual support (**English default**, plus built-in offline Simplified Chinese Pinyin IME with a 24 px bottom candidate bar when needed).

### 5. Modular Power & Cellular Expansion (BYO 18650 & Mini-PCIe 4G)
CoTerm-1 is engineered to be easy to ship worldwide, easy to service, and free of glued-in pouch batteries:
- **Removable 18650 Battery Bay**: Snap in any standard unprotected/protected flat-top 18650 Li-Ion cell (3000–3500 mAh) for hours of field runtime—or run CoTerm-1 **directly from USB-C 5 V with no battery installed** thanks to dedicated power-path management.
- **Mini-PCIe 52-Pin 4G LTE Bay + Nano-SIM**: Pop in a compatible USB-mode Mini-PCIe 4G modem (PPP over CDC/ACM, auto-port discovery with NVS fast-reconnect caching, Wi-Fi/4G failover, and built-in 4G diagnostics) when you need true out-of-band cellular access away from Wi-Fi.
- **Dedicated USB 2.0 Mux**: Switches ESP32-S3 native USB cleanly between USB-C flashing/serial console and the internal Mini-PCIe 4G slot, backed by an accessible UART0 debug header.

---

## Technical Specifications (CoTerm-1 Rev A)

| Category | Specification |
| --- | --- |
| **Board & Mechanics** | 122 × 143 × 1.6 mm 4-layer FR-4 PCB (237 components; KiCad 10.0.6 verified: 0 ERC errors/warnings, 0 DRC violations, CERN-OHL-S v2) |
| **MCU** | Pre-certified `ESP32-S3-WROOM-1-N16R8` (Dual-core Xtensa LX7 @ 240 MHz, 16 MB Flash, 8 MB Octal PSRAM) |
| **Display** | 4.0" 480×320 landscape TFT (`ST7796S` 14-pin 0.5 mm FFC SPI) + optional capacitive touch (`FT6336U`), inverted PWM backlight |
| **Keyboard** | 55-key tactile SSH-first QWERTY (5 physical rows wired as a 6×10 `TCA8418` I2C matrix w/ steering diodes, hardware debounce & interrupt) |
| **Audio Input** | Digital I2S MEMS Microphone (`Knowles SPH0645LM4H-B`) + side physical orange PTT key |
| **Storage** | Push-push MicroSD (TF) card slot (SDMMC 1-bit, FAT32) + 3.875 MiB internal LittleFS user storage |
| **Wireless** | 2.4 GHz Wi-Fi 802.11 b/g/n + BLE 5.0 (via `ESP32-S3-WROOM-1` with copper-free PCB antenna keepout) |
| **Cellular Expansion** | Internal 52-pin Mini-PCIe USB-mode WWAN slot (switched `LTC3119` 3.79 V main power + regulated 3.3 V Pin-24 I/O rail, `FSUSB42` USB 2.0 mux, UART0 debug header) + ESD-protected Nano-SIM slot *(4G modem & matching LTE antenna not included in Standard Edition; Rev A default population targets 3.8 V Mini-PCIe cards such as Telit LE910Cx series, with 3.3 V resistor-divider option documented for 3.3 V cards)* |
| **Power** | USB-C 5 V (`BQ25895` power-path + `TPS63060` 3.3 V buck-boost — standalone boot with no battery installed) + removable `Keystone 1042` 18650 holder w/ reverse-insertion MOSFET & `DW01` protection + NTC thermal probe + physical slide power switch *(18650 cell not included in Standard Edition)* |
| **Enclosure** | Translucent smoked dark polycarbonate/ABS shell, serviceable screw-fastened rear bay *(~27 mm nominal target with thin display stack)* |
| **Firmware Stack** | ESP-IDF 6.0.1, LVGL 9.3, `libssh2` + Monocypher 4.0.3 (Ed25519 + X25519 + RSA), 100% cross-platform C99/C11 core + PC SDL2 simulator |
| **Setup & Updates** | On-device Wi-Fi Web Key Upload & Setup Portal (LAN PIN or temporary AP) + USB-C flashing & serial debug console |

---

## How CoTerm-1 Compares

| Feature | **CoTerm-1** | ClockworkPi uConsole | LilyGO T-Deck | Smartphone + SSH App |
| --- | --- | --- | --- | --- |
| **Instant-On Boot** | **~2 seconds (ESP32-S3)** | 20–40 s (Linux SBC) | ~2 s (ESP32-S3) | Instant (unlocked) |
| **Native SSH + 80×24 TUI** | **Yes (`libssh2`, Ed25519/RSA)** | Yes (full Linux) | Community/DIY | Yes |
| **Built-in AI Side-Pane w/ Hardware `[Y/N]` Approval** | **Yes (Core Design)** | DIY | No | No hardware gate |
| **BYOK Zero-Subscription AI + Voice PTT** | **Yes** | DIY | No | Separate apps |
| **Tactile SSH Keyboard (`Esc`/`Tab`/`Ctrl`)** | **Yes (55-key)** | Yes (larger) | Small BB-style | Glass screen only |
| **Removable 18650 + Mini-PCIe 4G Bay** | **Yes (Modular BYO)** | Yes (18650 + 4G opt) | LiPo pouch / LoRa | Sealed battery |
| **Price & Portability** | **Pocket-sized, low cost** | Larger, higher cost | Pocket-sized | Expensive phone |

---

## What's in the Box

### CoTerm-1 Standard Edition (Modular BYO)
- 1× Assembled **CoTerm-1** Handheld Terminal (4.0" IPS, 55-key keyboard, translucent smoked shell, internal 4G FPC antenna pre-routed)
- 1× USB-C Data & Power Cable
- 1× Quick Start Card (Setup wizard, SSH key setup, and keyboard cheat sheet)

> **Why no 18650 battery or 4G modem in the Standard Edition?**
> Shipping loose lithium-ion cells internationally adds heavy dangerous-goods surcharges and customs delays, while cellular frequency bands vary sharply across North America, Europe, and APAC. Leaving the 18650 holder and Mini-PCIe bay modular lets you plug in a local high-grade 18650 cell (or run purely over USB-C) and choose the exact 4G card for your carrier—keeping the base unit affordable, repairable, and easy to ship worldwide.

*(Optional regional Pre-Certified Mini-PCIe 4G Add-on kits may be offered during checkout once carrier testing is finalized.)*

---

## Open Source & Transparency

CoTerm-1 is built in the open so you can audit every line of code that handles your SSH sessions and API keys:
- **Firmware & PC Simulator**: Full C99/C11 codebase, LVGL UI, VT100 parser, `libssh2` integration, and Windows/Linux SDL2 desktop simulator (Apache-2.0 / MIT).
- **Hardware Design**: Complete **KiCad 10** schematics, 4-layer PCB layout, BOM, and Gerbers (CERN-OHL-S v2).
- **Enclosure CAD**: Printable STEP/STL enclosure files so you can customize grips, mounts, or color shells.
- **Try It Today**: Even before hardware ships, you can compile and run the exact same UI, SSH client, and AI Assistant flow on your PC using the open-source SDL2 simulator at **[https://github.com/ghkjgod/CoTerm-1](https://github.com/ghkjgod/CoTerm-1)**.

---

## Manufacturing, Verification & Fulfillment

1. **Pre-Certified Wireless Core**: Using the `ESP32-S3-WROOM-1-N16R8` module simplifies EMC/regulatory testing (FCC Part 15B / CE / RoHS) ahead of mass production.
2. **Automated Factory Testing**: Every board undergoes automated USB flashing, partition & CRC verification, display/touch inspection, 55-key matrix sweep, I2S mic capture check, MicroSD mount verification, and Wi-Fi RF verification using our open-source diagnostic tooling.
3. **Global Fulfillment**: All orders will be fulfilled via Crowd Supply and Mouser Electronics for reliable international shipping, customs handling, and tracking.

---

## Risks & Challenges

- **Cellular Modem & Carrier Variance**: Mini-PCIe 4G cards differ in USB interface layouts and AT command quirks. CoTerm-1 includes dynamic 16-port CDC/ACM probing, NVS fast-reconnect caching, and an on-screen 4G diagnostics page, and we will publish a tested compatibility matrix of US/EU/Global PPP-capable modules before shipping.
- **Enclosure Tooling & Translucent Finish**: Achieving clean optical clarity and crisp tactile key travel in a smoked translucent shell requires iterative mold/DVT tuning. We have budgeted buffer time between EVT, DVT, and PVT runs and will share unedited physical mold samples in campaign updates.
- **Component Lead Times**: All primary ICs (`ESP32-S3-WROOM-1`, `TCA8418`, standard power/ESD parts) are high-availability components sourced through multiple distributors to minimize supply disruption.

---

## Frequently Asked Questions (FAQ)

**Q: Why ESP32-S3 instead of a Raspberry Pi / Linux SBC?**
A: Instant ~2-second boot, far lower standby/active power draw, simpler 4-layer hardware cost, and a tiny, auditable attack surface dedicated purely to SSH + AI triage.

**Q: Does CoTerm-1 require a cloud account, bundled AI model, or monthly subscription?**
A: Never. CoTerm-1 ships with **zero bundled API keys** and is 100% BYOK & model-agnostic. Point it at any OpenAI-compatible HTTPS provider (OpenAI, OpenRouter free/paid models, Groq, Zhipu, or your own gateway), run **zero-cost local models over private LAN** (Ollama / vLLM / llama.cpp), or turn AI off entirely and use it purely as a pocket SSH terminal.

**Q: Can I use it without an 18650 battery?**
A: Yes. The onboard power-path circuit powers CoTerm-1 cleanly directly from any standard USB-C 5 V source with no battery installed.

**Q: Does it support Ed25519 SSH keys and passphrases?**
A: Yes. CoTerm-1 supports OpenSSH Ed25519 and RSA private keys (both unencrypted and passphrase-protected) as well as password authentication and strict `SHA256:` host fingerprint pinning.

**Q: Can the AI Assistant run destructive commands without asking me?**
A: No—by default, every SSH connection and command requires pressing the physical `Y` or `Enter` key on the keyboard. Per-host auto-approve is strictly opt-in, visibly marked in the UI, and can be halted instantly.

**Q: Can I change the speech-to-text (STT) model or disable cloud voice?**
A: Yes. Both the transcription provider (**OpenAI**, **Groq**, **Cloudflare Workers AI**, or **Off**) and the exact **STT model ID** are user-configurable on-device. If you already use OpenAI for chat, you can reuse the same API key for OpenAI transcription, or turn cloud voice off completely.
