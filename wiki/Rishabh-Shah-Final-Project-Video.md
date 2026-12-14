# Rishabh Shah Final Project Video

## Software demonstration video

[Watch MorseMouse Software Demo on YouTube](https://youtu.be/Uue3DDIS1W8)

Published link added 29 November 2026. Duration: approximately 2 minutes 4 seconds.
Silent 1080p overview recorded with OBS, using actual captured WSL/QEMU validation
screenshots and a repository source screenshot. This presents recorded software
evidence, not a new continuous live test or physical Raspberry Pi demonstration.
The output screenshots were captured on 18 November 2026.

## Contribution and video outline

Individual project scope: Yocto layer/image integration, Morse map/shared FSM,
kernel input handler and virtual keyboard, diagnostic ABI, daemon/HUD, tests and
documentation. Physical Pi/receiver validation remains pending.

| Approximate time | Content shown |
|---|---|
| 0:00–0:12 | Goal, three-button grammar, architecture and validation boundary |
| 0:12–0:34 | Actual WSL host test screenshot: 95 mappings, 52 FSM checks, 58 shared vectors |
| 0:34–0:56 | Captured QEMU HUD: .- decoded as ASCII 65 (A), running daemon and counters |
| 0:56–1:21 | Captured character-device tests: read/poll/ioctl, errors and passing results |
| 1:21–1:36 | Repository screenshot of kernel virtual-keyboard implementation |
| 1:36–2:04 | Source link, technical challenges, lessons and remaining hardware work |

## Current limitations and continuation

The Pi image is built and offline-verified. Real Pi boot, Wi-Fi/SSH, Linux
receiver identification, physical text entry and recovery still require the
borrowed-board session. The Windows mouse checks are preparation evidence only.
Power gestures/execution are deferred. This video does not close hardware issues
#2/#11 or establish final project completion. A physical demonstration will be
added after those checks pass. No course submission or grade is claimed here.

## Technical challenges and lessons supported by current evidence

- A non-prefix-free 95-character map needs explicit COMMIT to delimit characters.
- Linux input callbacks require bounded deferred processing; overflow must be
  observable and decoder state recovered rather than silently reused.
- Held-button state at binding and reconnect requires explicit synchronization.
- Diagnostic stream ownership and atomic HUD snapshots separate the daemon from
  read-only clients; restarting the daemon must recover cleanly.
- Snapshot-based QEMU tests preserve the base disk. QEMU cannot establish real
  radio, receiver or Pi compatibility; those results must be captured separately.

The current video is silent and covers the software lessons above. Physical-session lessons will be added after actual testing. Power gestures/execution remain deferred.

## Evidence and source

- [Source repository](https://github.com/Rishabh-1803/Morse-Mouse)
- [Project Overview](Project-Overview)
- [Owner laptop review](https://github.com/Rishabh-1803/Morse-Mouse/blob/main/evidence/input/2026-11-17-owner-review.md)
- [Recording plan](https://github.com/Rishabh-1803/Morse-Mouse/blob/main/docs/final-demo-plan.md)
