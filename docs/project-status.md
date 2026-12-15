# MorseMouse status · 15 December 2026

**Next milestone — boot a Raspberry Pi 4 and type with the Zebronics PULSE mouse.** QEMU integration passed. The corrected Pi development image passed offline inspection. The microSD write, boot, wireless connection and physical receiver tests have no recorded results yet.

[Working guide](../AGENTS.md) · [Pi session commands](physical-test-session.md) · [Results sheet](final-session-results.md) · [Live project board](https://github.com/users/Rishabh-1803/projects/2/views/1)

## Downloadable milestone

[Version 0.4.0](https://github.com/Rishabh-1803/Morse-Mouse/releases/tag/v0.4.0) includes a QEMU ARM64 bundle and an offline-checked Pi 4 build. These public development images omit personal provisioning and SSH. See the [quick start](release-v0.4.0.md). The owner’s Wi-Fi and SSH session uses the separate local image below. The two Pi image hashes are intentionally different.

## What works so far

| Area | Evidence |
|---|---|
| Software design | The [Linux input handler](architecture.md) converts button events to virtual keyboard input. A bounded worker handles the [explicit-commit grammar](input-grammar.md). The device interface is read-only for diagnostics. |
| Host | On December 15, `make -C tools test` passed 95 printable ASCII mappings, 52 FSM checks, 58 shared vectors and the generated map check. See the [earlier owner review](../evidence/input/2026-11-17-owner-review.md). |
| ARM64 QEMU | [Virtual keyboard](../evidence/input/2026-11-07-qemu-kernel-virtual-keyboard.md), [ABI v1](../evidence/input/2026-11-18-qemu-character-device.md), [daemon/HUD](../evidence/input/2026-11-17-qemu-daemon-hud.md), [matching](../evidence/input/2026-11-17-qemu-device-matching.md), [stress and recovery](../evidence/input/2026-11-17-qemu-integrated-stress.md) and [SSH](../evidence/input/2026-11-17-qemu-ssh-access.md) have recorded results. |
| Physical mouse on Windows | The [owner's checks](../evidence/hardware/2026-11-18-windows-mouse.md) cover buttons, overlap and wheel directions. Windows saw the candidate receiver IDs `3151:1020`. Pi recognition remains untested. |
| Raspberry Pi build | [December 15 rebuild](../evidence/builds/2026-12-15-rpi4-build.md) and [image hashes](../evidence/builds/2026-12-15-rpi-image-verification.json). Use the development image from this build. The November 17 image lacks required Wi-Fi components. |
| Public video | The [2:04 software overview](https://youtu.be/Uue3DDIS1W8) shows recorded WSL/QEMU and source screenshots. The [published outline](https://github.com/Rishabh-1803/Morse-Mouse/wiki/Rishabh-Shah-Final-Project-Video) describes its scope. |

On December 15, `python3 tests/qemu_character_device.py` ran the five diagnostic self-tests again on the existing QEMU development image. All five returned zero. The empty queue caused one read-pointer check to skip. Four queued-event checks subsequently verified EFAULT without consuming an event. The runner confirmed node removal on unload. The other QEMU results above are from their dated reports.

## Remaining work in order

The [repository](https://github.com/Rishabh-1803/Morse-Mouse) was previously named `aeld-final-project`. Use the current name. The tracker and project table show nine completed issues, including #5–#10. Sprint 1 and 2 tags are frozen. There is no Sprint 3 tag or final release yet.

1. [#2 · Receiver](https://github.com/Rishabh-1803/Morse-Mouse/issues/2) — Identify and verify the microSD write, boot the board, inspect USB and HID information, check real button events, selection, reversible grab and hotplug. Compare with QEMU and commit sanitized evidence.
2. [#11 · Integration](https://github.com/Rishabh-1803/Morse-Mouse/issues/11) — Phase A passed. For Phase B verify Wi-Fi and key-only SSH, local `Aa1!` entry, cancellation, recovery, driver lifecycle, diagnostics and HUD. Record actual results, fix failures and repeat affected tests. Capture the [hardware demonstration](final-demo-plan.md) before returning the board.
3. [#12 · Documentation and demo](https://github.com/Rishabh-1803/Morse-Mouse/issues/12) — Publish the hardware evidence and real demo link, update the README, overview, schedule, issue checklists and board. Check public links while signed out. Keep the earlier software demo clearly labeled. The owner handles external video uploads.
4. Follow [the completion checklist](submission-readiness.md) before creating `coursera-sprint-3` and a final GitHub release at the accepted commit. Keep images with private provisioning off GitHub. A course receipt or grade is separate from hardware acceptance.

Power gestures and shutdown execution are deferred. The daemon must stay disabled for power actions. Revisit scope with the owner separately after submission. No gesture has been agreed.
