# CoTerm-1 — Crowd Supply Video Storyboard & Prototype Demo Scripts

Crowd Supply campaigns perform best with **two distinct videos**:
1. **Campaign Hero Video (75 seconds)** — crisp storytelling, problem/solution, real hardware in hand, real UI captures.
2. **Uncut Working Prototype Demo (2 minutes)** — single continuous shot (zero jump cuts during boot/SSH/AI approval) required to prove real engineering to Crowd Supply reviewers and skeptical Linux/hardware backers.

---

## Video 1: 75-Second Campaign Hero Video

**Tone**: Calm, technical, authentic engineer-to-engineer voiceover (no overly hyped Kickstarter music). Dark desk lighting matching the translucent smoked cyberdeck aesthetic.

| Time | Visual / Camera Shot | On-Screen UI / Overlay | Voiceover (English) |
| --- | --- | --- | --- |
| **0:00 – 0:10** | Close-up: Phone buzzes with PagerDuty / uptime alert at night. Frustrated thumbs trying to type `Ctrl+C` and `systemctl status` on a glass phone screen. Cut to pulling **CoTerm-1** out of a jacket pocket. | Text: *"SSH on a phone hurts. Carrying a laptop everywhere isn't realistic."* | "When a server goes down away from your desk, typing SSH commands on a phone screen is miserable—and pulling out a full laptop isn't always an option." |
| **0:10 – 0:22** | Flip power slide switch on CoTerm-1 Rev B. Boot logo appears in ~2 seconds straight into the Tactile 2.0 split-screen interface. Camera pans across the translucent smoked shell, side RJ45 + USB-C UART ports, and sleek flush **55-key stainless metal-dome membrane keyboard**. | Real 480×320 capture: `CoTerm-1` split screen (left SSH terminal, right AI Assistant). | "Meet **CoTerm-1 Rev B**—an open-source, ESP32-S3 pocket SSH terminal with wired RJ45 Ethernet, a flush 55-key stainless metal-dome keyboard, and a hardware-gated AI assistant." |
| **0:22 – 0:38** | Finger holds the vivid **orange side PTT button**. User speaks naturally: *"Connect to prod-web and check why nginx failed."* Release button. Right pane streams concise diagnosis and pops up the **orange `[Y/N]` approval card**. | Overlay callout: *"Hardware `[Y/N]` Approval — Touch & Voice Cannot Override"* | "Hold the side push-to-talk key and ask what's wrong. CoTerm-1 reads your recent terminal context, proposes the exact diagnostic command, and stops cold—nothing runs until you press the physical **Y** or **Enter** key." |
| **0:38 – 0:48** | Tight macro shot: thumb presses physical **`Y`** key. Left pane immediately executes `systemctl status nginx` and prints error output. User presses `Fn+8`: screen snaps to crisp **80×24 full-screen `vim` / `htop`**. | Real 480×320 capture: 80×24 full-screen TUI with live scrolling & color. | "Press Y to execute. Need to edit a config or watch live processes? Hit Fn+8 for a full 80-by-24 native SSH terminal with Ed25519 keys, Vim, and htop." |
| **0:48 – 0:60** | Turn CoTerm-1 Rev B over to show the **translucent rear modular bay**: slide out an 18650 battery (and show it still running via USB-C!), plug a Cat6 patch cable into the side **RJ45 Ethernet** for an isolated rack LAN while **Mini-PCIe 4G (dedicated native USB)** carries cloud AI uplink, and show always-on `CP2102N` USB-C serial debug. | Labels: *"RJ45 LAN + 4G AI Split-Route"*, *"BYO 18650 & Dedicated 4G"*, *"Always-On USB-C UART · BYOK"* | "No glued pouch batteries, no locked-in subscriptions. Plug RJ45 into an offline server rack while 4G or Wi-Fi reaches your own BYOK AI model, snap in any standard 18650 cell, and flash or debug over USB-C without ever disconnecting 4G." |
| **0:60 – 0:75** | Split shot: KiCad 10 PCB & schematic alongside real GitHub repo (`github.com/ghkjgod/CoTerm-1`) + physical CoTerm-1 running beside a server rack. End slate with Crowd Supply CTA. | End card: **CoTerm-1** · Open Hardware & Firmware · `github.com/ghkjgod/CoTerm-1` · Back us on Crowd Supply | "Fully open firmware, open KiCad hardware, and zero monthly fees. Back CoTerm-1 on Crowd Supply and keep real Linux troubleshooting in your pocket." |

---

## Video 2: 2-Minute Uncut Prototype Verification Demo (Crowd Supply Review + Backer Proof)

**Rules for filming**:
- **Single continuous camera take** (overhead tripod + slight angle to avoid screen glare).
- Show real wall clock or live terminal timestamp (`date`) to prove zero speed-up or faking.
- Do **not** expose real API keys, passwords, or private host IPs on screen (use a clean disposable lab VM, e.g., `lab-01` / `demo@192.168.x.x`).

### Step-by-Step Recording Script
1. **0:00 – 0:20 · Cold Boot & Hardware Tour**:
   - Show the physical unit powered off, flip power switch (or plug USB-C with no 18650 installed to prove USB-C standalone boot!).
   - Show clean boot into English `CoTerm-1` UI, point out Wi-Fi online status and storage badge (`TF` or `Flash`).
2. **0:20 – 0:45 · Native Ed25519 SSH Login & Fingerprint**:
   - Press `Fn+3` / `Fn+4` (or ask AI *"Connect to lab"* and approve connection card with physical `Y`).
   - Show real Linux shell prompt appearing (`whoami && uname -a`), run a quick command like `ls -la` and trigger a deliberate file-not-found or stopped-service error.
3. **0:45 – 1:25 · Real Voice PTT + Live BYOK AI Streaming + Physical `[Y/N]` Gate**:
   - Hold side **PTT** key and speak clearly in English: *"Check disk space and memory on this server."*
   - Release PTT → show live transcription appearing → your configured BYOK LLM streams response and pops up orange **`[Y/N]`** approval card (`df -h && free -h`).
   - Briefly demonstrate safety: tap the touchscreen on the approval card to show touch does NOT auto-approve (or press `N` once to reject, then re-ask and press physical `Y` to run!).
   - Left pane runs the command, right pane streams the concise English summary.
4. **1:25 – 1:50 · Full-Screen 80×24 TUI & `/private` Mode**:
   - Press `Fn+8` → launch `htop` or `vim` → show smooth 80×24 rendering and `Ctrl+C` (`Fn+C`) clean exit.
   - Switch to AI pane (`Fn+Tab`), type `/private` and show `SSH context off` privacy indicator.
5. **1:50 – 2:00 · Wrap-Up**:
   - Show the PC simulator (`CoTerm-1.exe`) running side-by-side on a monitor or mention `github.com/ghkjgod/CoTerm-1`, proving anyone can audit and run the exact same core today.
