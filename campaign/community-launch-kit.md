# CoTerm-1 — Pre-Launch Community & Media Outreach Kit

> **Golden Rule for Reddit / Hacker News / Hackaday**: Never sound like a marketing agency. Write as the hardware/firmware engineer sharing a real technical build, link directly to **[https://github.com/ghkjgod/CoTerm-1](https://github.com/ghkjgod/CoTerm-1)** and real KiCad/firmware details, ask for technical feedback (especially on keyboard layout & 4G modem support), and place the Crowd Supply Pre-launch link cleanly at the bottom.

---

## 1. Reddit — `r/cyberDeck`

**Title**:
`I built CoTerm-1 Rev B: an open-source ESP32-S3 pocket SSH cyberdeck with a 55-key stainless metal-dome keyboard, wired RJ45 Ethernet, 80x24 TUI, hardware [Y/N] AI approval, always-on USB-C UART, and a dedicated 4G + 18650 bay`

**Body**:
Hey r/cyberDeck — I've been building a dedicated pocket Linux admin deck called **CoTerm-1**, and just published the **Rev B** KiCad 10 hardware (0 ERC / 0 DRC) plus parametric 3D enclosure STEP/STL CAD while preparing for a Crowd Supply launch.

**Why ESP32-S3 instead of a Pi?**
I wanted something that cold-boots in ~2 seconds straight into SSH without carrying a power-hungry SBC, and with a small, auditable firmware footprint.

**What Rev B actually runs & ships:**
- **Native SSH (`libssh2`) + Wired RJ45 + Multi-Link Rack Ops**: Ed25519 + RSA keys, SHA256 host pinning, instant toggle between 36×13 split screen and **80×24 full-screen TUI** (`vim`, `htop`, 256-color), plus `DM9051NP` 10/100 wired RJ45 Ethernet designed for adaptive split-routing (isolated rack LAN SSH over RJ45 + cloud AI over 4G/Wi-Fi).
- **Hardware-Key `[Y/N]` Safety Gate**: The right pane reads recent terminal context (with `/private` kill switch + MicroSD overflow log triage) and connects to any OpenAI-compatible HTTPS API or zero-cost private-LAN Ollama / vLLM (100% BYOK, zero bundled keys, zero subscription). Nothing executes unless you press physical **`Y` / `Enter`**.
- **55-Key Flush Metal-Dome Membrane + Always-On USB-C UART**: 4.0" 480×320 IPS, 55-key embossed matte PET membrane over Ø5 mm stainless snap domes (`TCA8418` matrix, paste-free ENIG front contacts, 55 rear diodes, 18.0 mm lower grip), onboard `CP2102N` auto-flash USB-C UART while ESP32-S3 native USB (`97.52 mm` matched pair) is dedicated exclusively to the **52-pin Mini-PCIe 4G + Nano-SIM bay**, plus a **removable 18650 bay** (runs off USB-C alone too).

I'd love brutally honest feedback from r/cyberDeck on two things before I finalize DVT tooling:
1. Looking at the **55-key SSH layout**, are there any must-have symbol shortcuts you'd put on the primary layer vs `Fn` layer for Vim/tmux?
2. Which **Mini-PCIe 4G modems** (US/EU) do you actually keep in your parts bin so I can prioritize them in our PPP test matrix?

- Repo (firmware + PC SDL2 simulator + KiCad 10 hardware): https://github.com/ghkjgod/CoTerm-1
- Crowd Supply Pre-launch page: `[INSERT_CROWD_SUPPLY_PRELAUNCH_URL]`

---

## 2. Reddit — `r/homelab` & `r/selfhosted`

**Title**:
`Built a pocket BYOK SSH terminal for homelab triage — native Ed25519 SSH, 80x24 htop/vim, zero-subscription AI sidecar with physical [Y/N] approval (open source)`

**Body**:
Tired of trying to hit `Ctrl+C` or read `journalctl` on a phone keyboard whenever something breaks in my homelab, so I built **CoTerm-1** — a pocket ESP32-S3 terminal designed around privacy and zero subscriptions.

A few things I specifically built for self-hosters:
- **100% BYOK & Model-Agnostic, Zero Cloud Lock-in**: Ships with zero bundled keys or model commitments. Bring your own OpenAI, OpenRouter (paid or free models), Groq, custom HTTPS OpenAI-compatible endpoint, or zero-cost private-LAN Ollama / vLLM / llama.cpp (via TF card or internal Flash). Both LLM and STT voice models are user-configurable, or use it purely as an offline-configured SSH client with AI disabled.
- **Local Credential Isolation**: SSH private keys (Ed25519 / RSA) and API keys stay strictly on local storage and are never exposed to the LLM or file tools. `/private` instantly cuts terminal context sharing.
- **Physical `[Y/N]` Approval**: AI proposals show up in an orange approval card bound to the exact SSH session and idle prompt — you have to press physical `Y` / `Enter` on the keyboard to run anything.
- **Repairable Rev B Hardware**: Flush 55-key stainless metal-dome membrane keyboard, `DM9051NP` wired RJ45 Ethernet (connect to isolated rack LAN for SSH while 4G/Wi-Fi carries AI uplink!), always-on `CP2102N` USB-C UART with dedicated native USB for 4G, and a removable 18650 cell (also runs purely on USB-C).

Everything (firmware, Windows/Linux SDL2 simulator so you can test the UI without hardware, and KiCad 10 schematics/PCB) is open source here: https://github.com/ghkjgod/CoTerm-1

Pre-launch page (Crowd Supply): `[INSERT_CROWD_SUPPLY_PRELAUNCH_URL]` — happy to answer any security/architecture questions!

---

## 3. Hacker News — `Show HN`

**Title**:
`Show HN: CoTerm-1 – Open-source ESP32-S3 pocket SSH terminal with hardware [Y/N] AI approval`

**URL**: `https://github.com/ghkjgod/CoTerm-1`

**Top Comment (Author Post immediately after submission)**:
Hi HN, I'm the creator of CoTerm-1.

The core idea started from two annoyances: (1) troubleshooting Linux boxes over SSH on a smartphone touchscreen is awful, and (2) modern "AI hardware" gadgets almost always force proprietary clouds, monthly fees, and opaque execution.

CoTerm-1 puts a native `libssh2` client (Ed25519 + RSA, SHA256 host pinning, VT100/ANSI + 80×24 full-screen `vim`/`htop`) on an ESP32-S3 alongside a narrow AI assistant pane. The architectural choices HN might find interesting:
- **Zero-platform C99/C11 core**: 100% of UI (LVGL 9.3), VT100 parser, SSH client, and agent logic compiles identically on ESP-IDF and a PC SDL2 simulator (`CoTerm-1.exe`), with fixed-size ring buffers and explicit `claw_malloc` PSRAM routing.
- **Firmware-enforced human-in-the-loop safety**: Proposed commands are bound to `(connection_id, terminal_revision, !alternate_screen, !partial_input)` and require a physical `Y`/`Enter` keystroke (touch and voice are rejected by the approval gate). Credentials live in local key files read only by transport adapters, never exposed to tools.
- **Ed25519 on ESP32-S3**: We patched our symbol-isolated `libssh2` + mbedTLS 3.6.8 component to support `ssh-ed25519` host verification and OpenSSH Ed25519 client keys without colliding with ESP-IDF 6's internal mbedTLS 4.
- **Modular Rev B hardware (KiCad 10 + 3D Enclosure CAD)**: 122×143 mm 4-layer ENIG PCB (0 ERC / 0 DRC) with 55 paste-free gold metal-dome contacts (diodes on rear for a 100% flat dome deck), `DM9051NP` SPI3 RJ45 Ethernet, self-powered `CP2102N` USB-C UART so native USB (`GPIO19/20`) stays dedicated exclusively to the Mini-PCIe 4G slot, and 6 watertight parametric STL/STEP enclosure solids. Standard edition ships without 18650 or 4G card (works directly off USB-C).

You can inspect the C code, KiCad 10 design, or compile the PC simulator directly in the repo. We're preparing a Crowd Supply campaign (`[INSERT_URL]`) — would love feedback on the security model, keyboard matrix, and hardware design!

---

## 4. Hackaday.io Project Summary

**Title**: `CoTerm-1: Open-Source ESP32-S3 Pocket SSH + AI Cyberdeck`
**Tags**: `esp32-s3`, `cyberdeck`, `ssh`, `lvgl`, `kicad`, `open-hardware`, `4g-lte`, `ai-assistant`, `tca8418`, `18650`
**Summary**:
CoTerm-1 Rev B is an open-source pocket SSH terminal powered by ESP32-S3 (16 MB Flash / 8 MB PSRAM) featuring a 4.0" 480×320 IPS screen, flush 55-key stainless metal-dome membrane keyboard (`TCA8418`), `DM9051NP` wired RJ45 Ethernet, always-on `CP2102N` USB-C UART, removable 18650 bay, dedicated native-USB Mini-PCIe 4G LTE + Nano-SIM bay, and a BYOK AI Assistant gated by physical `[Y/N]` approval. Includes full KiCad 10 schematics/4-layer PCB (0 ERC / 0 DRC) and parametric 3D enclosure STEP/STL CAD.

---

## 5. YouTuber & Tech Press EVT Sample Outreach Email

**Target Shortlist**:
- **Hardware / Linux / SBC**: Jeff Geerling, CNX Software, Liliputing, Hackster.io, Tom's Hardware (Les Pounder)
- **Homelab / Networking / Sysadmin**: NetworkChuck, Techno Tim, Christian Lempa, ServeTheHome
- **Cyberdeck / Handhelds / Makers**: ETA PRIME, GreatScott!, Andreas Spiess, Low Level

**Subject**: `Review unit? CoTerm-1 — Open-source ESP32-S3 pocket SSH cyberdeck w/ hardware [Y/N] AI approval (Crowd Supply)`

**Body**:
Hi [Name],

I've been following your coverage of [specific recent video/article on homelab / ESP32 / cyberdecks] and thought CoTerm-1 might be right up your alley.

It's a pocket-sized, **open-source ESP32-S3 SSH terminal** we're preparing to launch on Crowd Supply:
- **Real native SSH (`libssh2`)** with Ed25519/RSA keys and an instant **80×24 full-screen TUI mode** (`vim`, `htop`, 256-color)
- **Side-by-side BYOK AI Assistant** (100% model-agnostic: OpenAI, OpenRouter, Groq, custom HTTPS endpoint, or zero-cost private-LAN Ollama/vLLM — zero bundled keys, zero monthly fee) with a **physical `[Y/N]` key safety gate** so the AI can never run a shell command without a real keypress
- **Modular Rev B hardware**: 4.0" IPS, flush 55-key stainless metal-dome SSH keyboard (`Esc`/`Tab`/`Ctrl`/arrows), `DM9051NP` wired RJ45 Ethernet, always-on `CP2102N` USB-C UART, side PTT voice button, removable **18650 battery bay** (also runs purely off USB-C), and a **dedicated native-USB 52-pin Mini-PCIe 4G LTE + Nano-SIM bay**

Everything — firmware, desktop SDL2 simulator, and KiCad 10 schematics/PCB — is open source here: https://github.com/ghkjgod/CoTerm-1
Here's a 90-second uncut demo video of the hardware running live: `[INSERT_UNLISTED_YOUTUBE_DEMO_URL]`

We're shipping EVT review units in `[Month/Week]`. Would you be interested in testing a unit (no strings attached, completely independent review)? Happy to send one over along with a pre-tested Mini-PCIe 4G card if you'd like to test cellular failover too.

Best regards,
[Your Name]
Creator of CoTerm-1
`hello@[your-domain]` | https://github.com/ghkjgod/CoTerm-1
