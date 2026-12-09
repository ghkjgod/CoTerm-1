# CoTerm-1 — Pre-Launch Community & Media Outreach Kit

> **Golden Rule for Reddit / Hacker News / Hackaday**: Never sound like a marketing agency. Write as the hardware/firmware engineer sharing a real technical build, link directly to **[https://github.com/ghkjgod/CoTerm-1](https://github.com/ghkjgod/CoTerm-1)** and real KiCad/firmware details, ask for technical feedback (especially on keyboard layout & 4G modem support), and place the Crowd Supply Pre-launch link cleanly at the bottom.

---

## 1. Reddit — `r/cyberDeck`

**Title**:
`I built CoTerm-1: an open-source ESP32-S3 pocket SSH cyberdeck with a 55-key thumb keyboard, 80x24 TUI mode, hardware [Y/N] AI approval, and a modular 18650 + Mini-PCIe 4G bay`

**Body**:
Hey r/cyberDeck — I've been building a dedicated pocket Linux admin deck called **CoTerm-1**, and just published the firmware, PC simulator, and Rev A KiCad 10 hardware files while preparing for a Crowd Supply launch.

**Why ESP32-S3 instead of a Pi?**
I wanted something that cold-boots in ~2 seconds straight into SSH without carrying a power-hungry SBC, and with a small, auditable firmware footprint.

**What it actually runs today:**
- **Native SSH (`libssh2`)** on ESP32-S3 (16 MB Flash / 8 MB Octal PSRAM) with **Ed25519 + RSA keys**, SHA256 host fingerprint pinning, and an instant toggle between a **36×13 split screen** (SSH + AI side pane) and an **80×24 full-screen TUI** (`vim`, `htop`, 256-color, mouse reporting).
- **Hardware-Key `[Y/N]` Safety Gate**: The right pane reads the last 30 terminal lines (with a `/private` kill switch) and can propose diagnostic commands via any OpenAI-compatible HTTPS API (OpenAI / OpenRouter / Groq / custom) or zero-cost private-LAN Ollama / vLLM (100% BYOK, zero bundled keys, zero subscription). Nothing executes unless you press the physical **`Y` / `Enter`** key.
- **Modular BYO Hardware (Rev A)**: 4.0" 480×320 IPS, 55-key SSH-first QWERTY matrix (`TCA8418`) with real `Esc`, `Tab`, `Ctrl`, `Fn`, `Space`, `Backspace`, and arrows, side PTT mic key, **removable 18650 bay** (runs straight off USB-C with no battery too), and a **52-pin Mini-PCIe 4G LTE + Nano-SIM bay**.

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
- **Repairable Hardware**: Removable 18650 cell (not glued in; also runs purely on USB-C) + Mini-PCIe 4G + Nano-SIM slot for out-of-band troubleshooting when home fiber/Wi-Fi is down.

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
- **Modular hardware (KiCad 10)**: Standard edition ships without 18650 or 4G card (works directly off USB-C, or drop in your own 18650 + Mini-PCIe USB-mode 4G modem + Nano-SIM).

You can inspect the C code, KiCad 10 design, or compile the PC simulator directly in the repo. We're preparing a Crowd Supply campaign (`[INSERT_URL]`) — would love feedback on the security model, keyboard matrix, and hardware design!

---

## 4. Hackaday.io Project Summary

**Title**: `CoTerm-1: Open-Source ESP32-S3 Pocket SSH + AI Cyberdeck`
**Tags**: `esp32-s3`, `cyberdeck`, `ssh`, `lvgl`, `kicad`, `open-hardware`, `4g-lte`, `ai-assistant`, `tca8418`, `18650`
**Summary**:
CoTerm-1 is an open-source pocket SSH terminal powered by ESP32-S3 (16 MB Flash / 8 MB PSRAM) featuring a 4.0" 480×320 IPS screen, 55-key TCA8418 SSH keyboard, removable 18650 battery bay, Mini-PCIe 4G LTE + Nano-SIM expansion, and a BYOK AI Assistant gated by physical `[Y/N]` key approval. Includes full KiCad 10 schematics/4-layer PCB, C99/C11 cross-platform firmware, and an SDL2 desktop simulator.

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
- **Modular hardware**: 4.0" IPS, 55-key SSH keyboard (`Esc`/`Tab`/`Ctrl`/arrows), side PTT voice button, removable **18650 battery bay** (also runs purely off USB-C), and a **52-pin Mini-PCIe 4G LTE + Nano-SIM bay**

Everything — firmware, desktop SDL2 simulator, and KiCad 10 schematics/PCB — is open source here: https://github.com/ghkjgod/CoTerm-1
Here's a 90-second uncut demo video of the hardware running live: `[INSERT_UNLISTED_YOUTUBE_DEMO_URL]`

We're shipping EVT review units in `[Month/Week]`. Would you be interested in testing a unit (no strings attached, completely independent review)? Happy to send one over along with a pre-tested Mini-PCIe 4G card if you'd like to test cellular failover too.

Best regards,
[Your Name]
Creator of CoTerm-1
`hello@[your-domain]` | https://github.com/ghkjgod/CoTerm-1
