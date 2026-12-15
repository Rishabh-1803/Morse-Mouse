# MorseMouse

**A Yocto-based Embedded Linux project that turns a three-button mouse into a Morse-code keyboard.**

[![Build System](https://img.shields.io/badge/Build%20System-Yocto%20%2F%20Poky-blue)](https://www.yoctoproject.org/) [![Development Target](https://img.shields.io/badge/Development-QEMU%20ARM64-green)](https://www.qemu.org/) [![Sprint 1](https://img.shields.io/badge/Coursera-Sprint%201%20submitted-success)](https://github.com/Rishabh-1803/Morse-Mouse/tree/coursera-sprint-1) [![Project Issues](https://img.shields.io/badge/Tracking-GitHub%20Issues-purple)](https://github.com/Rishabh-1803/Morse-Mouse/issues)

**Student:** Rishabh Shah · **Course:** Advanced Embedded Linux Development · **Project type:** Individual

| Documentation | Link |
|---|---|
| Download v0.4.0 | [QEMU ARM64 and Raspberry Pi 4 images](https://github.com/Rishabh-1803/Morse-Mouse/releases/tag/v0.4.0) · [Quick start and verification](docs/release-v0.4.0.md) |
| Continue development | [Working guide](AGENTS.md) · [Current status](docs/project-status.md) · [Pi session](docs/physical-test-session.md) |
| Project Overview (course wiki) | [Open Project Overview](https://github.com/Rishabh-1803/Morse-Mouse/wiki/Project-Overview) |
| Project Schedule (course wiki) | [Open Project Schedule](https://github.com/Rishabh-1803/Morse-Mouse/wiki/Project-Schedule) |
| GitHub Issues | [Open issue tracker](https://github.com/Rishabh-1803/Morse-Mouse/issues) |
| Architecture and project status | [`docs/architecture.md`](docs/architecture.md) · [`docs/project-status.md`](docs/project-status.md) |
| Build instructions | [`docs/build-qemuarm64.md`](docs/build-qemuarm64.md) |
| Source pins | [`manifest/source-pins.md`](manifest/source-pins.md) |

---

## 1. Project Overview

MorseMouse uses a three-button mouse as a discrete Morse input device:

| Mouse input | Morse action |
|---|---|
| Left button press | DOT (`.`) |
| Right button press | DASH (`-`) |
| Middle button press | COMMIT current character |
| Button release | Rearm; does not append a symbol |
| Left + right held together | Cancel current sequence and lock out until both are released |
| Scroll wheel | Disabled in v1 |

The authoritative Morse map covers all **95 printable ASCII characters** (decimal 32–126), with a declared US-QWERTY output mapping.

## 2. Architecture at a Glance

```mermaid
flowchart LR
    M["Three-button mouse"] -->|"2.4 GHz radio"| R["USB receiver"]
    R -->|"USB HID"| P["Raspberry Pi 4<br/>(planned physical target)"]
    Q["QEMU USB Tablet<br/>(development input)"] --> L["Linux input subsystem"]
    P --> L
    L --> D["MorseMouse input handler<br/>+ FSM + bounded event worker"]
    D --> V["Kernel virtual keyboard<br/>input_dev"]
    V --> O["Linux input consumers<br/>evtest / applications"]
    H["WSL2 Ubuntu + Yocto/BitBake"] -->|"builds QEMU image"| QEMU["QEMU ARM64<br/>qemuarm64"]
    QEMU --> Q
```

QEMU integration passed. The next milestone is physical validation on a Raspberry Pi 4 with the Zebronics receiver.

## 3. Target Build System and Hardware

- **Build system:** Yocto Project / Poky, Scarthgap 5.0.21.
- **QEMU development target:** `MACHINE = "qemuarm64"`.
- **Planned physical target:** Raspberry Pi 4 64-bit, `MACHINE = "raspberrypi4-64"`, supported through the [`meta-raspberrypi` BSP layer](https://github.com/agherzan/meta-raspberrypi).
- **Physical input peripheral:** Zebronics PULSE mouse with 2.4 GHz USB receiver.
- **Current status:** QEMU image/build and input-handler/FSM validation have evidence. Raspberry Pi images are built; physical boot and receiver validation remain pending.

## 4. Current Progress

| Workstream | Status |
|---|---|
| Yocto QEMU baseline and development image | Complete |
| Approved v1 grammar and 95-character map | Complete |
| Userspace reference decoder and `uinput` proof of concept | Complete |
| QEMU kernel input handler and reversible grab lifecycle | Complete |
| Kernel Morse FSM, bounded queue and teardown stress testing | Complete |
| Kernel virtual keyboard (`input_dev`) | Complete; QEMU evidence recorded |
| `/dev/morse_hid` UAPI | Complete; QEMU acceptance recorded |
| `morsed` diagnostic daemon | QEMU validated; power deferred |
| Read-only telemetry/HUD | QEMU validated |
| QEMU integration | Passed; November 17 evidence |
| Raspberry Pi production/development images | Built; offline image checks passed |
| Physical Pi/receiver validation | Pending; card writing deferred |

Frozen snapshots include [Sprint 1](https://github.com/Rishabh-1803/Morse-Mouse/tree/coursera-sprint-1) and [Sprint 2](https://github.com/Rishabh-1803/Morse-Mouse/tree/coursera-sprint-2). Use `main` for current work.

## 5. Repository Layout

```text
meta-morse-mouse/   Project Yocto layer, recipes and image configuration
driver/             Kernel input handler and generated kernel Morse map
tools/              Reference decoder, shared FSM, keymap and host tests
config/             Authoritative Morse mapping
userspace/          Diagnostic daemon, HUD and stress utility
include/            Character-device ABI
tests/              Shared FSM vectors, validators and QEMU tests
docs/               Architecture, grammar, build and project status
manifest/           Pinned upstream layer/source revisions
evidence/           Build, boot, QEMU and hardware reports
wiki/               Sources for the published wiki
```

## 6. Build and Test

The reproducible QEMU build instructions are in [`docs/build-qemuarm64.md`](docs/build-qemuarm64.md).

Typical host regression command:

```bash
make -C tools clean all test
```

Yocto image build (from the repository root, after sourcing the build environment):

```bash
bitbake core-image-morse-dev
```

## 7. Scope and Validation Boundaries

- The current Morse grammar is explicit-commit and button-identity based; it is not a timed Morse-gap decoder.
- QEMU validation is not evidence of physical receiver compatibility.
- The Raspberry Pi 4 and Zebronics stage needs a verified microSD write, a physical boot and on-board tests.
- Daemon/HUD have QEMU acceptance evidence. Physical text entry and the final demonstration remain pending; power execution is deferred.

## 8. Course Submission Links

- [Project Overview Wiki Page](https://github.com/Rishabh-1803/Morse-Mouse/wiki/Project-Overview)
- [Project Schedule Wiki Page](https://github.com/Rishabh-1803/Morse-Mouse/wiki/Project-Schedule)
- [Sprint 1 submission tag](https://github.com/Rishabh-1803/Morse-Mouse/tree/coursera-sprint-1)
- [Sprint 2 issues](https://github.com/Rishabh-1803/Morse-Mouse/issues?q=is%3Aissue+label%3Asprint-2)
- [All project issues](https://github.com/Rishabh-1803/Morse-Mouse/issues)


## Download and run

[**MorseMouse v0.4.0**](https://github.com/Rishabh-1803/Morse-Mouse/releases/tag/v0.4.0) provides a QEMU ARM64 bundle with a terminal launcher and a separate Raspberry Pi 4 disk image. See the [quick start](docs/release-v0.4.0.md) for checksums, login and the six monitor commands that produce A. The Pi build has offline checks only. Both downloads are for local development, with a passwordless root console, no SSH server and no personal network settings.

## Hardware handoff

Use the [current Pi session plan](docs/physical-test-session.md) and [results sheet](docs/final-session-results.md). The November 17 image lacks the Pi Wi-Fi modules and firmware. Use the corrected build listed in [project status](docs/project-status.md). Keep locally provisioned images private.

## Software demonstration video

[Watch the 2:04 silent software overview](https://youtu.be/Uue3DDIS1W8) · [Video outline, challenges and lessons](https://github.com/Rishabh-1803/Morse-Mouse/wiki/Rishabh-Shah-Final-Project-Video). The video uses actual recorded WSL/QEMU output and repository screenshots. Physical Pi/receiver validation and a later hardware demonstration remain pending.
