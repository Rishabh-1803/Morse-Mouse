# Working on MorseMouse

Start with [current status](docs/project-status.md), then [the Pi session](docs/physical-test-session.md) and [results sheet](docs/final-session-results.md). Read the open issues in [Rishabh-1803/Morse-Mouse](https://github.com/Rishabh-1803/Morse-Mouse/issues) before changing scope. Older reports describe their own build and test dates. Reconcile any newer evidence with the working tree.

## First checks

Use a Linux shell inside the project root. Keep the existing Yocto checkout and caches on the Linux filesystem. An exported source archive can run the host tests. It lacks Git history, Yocto layers, builds, private test access and images.

```sh
git status --short --branch
git log -3 --oneline
make -C tools test
make -C userspace all morse-input-stress
```

Skip the Git commands in a source archive. Preserve local edits. On an existing checkout, fetch the current branch and compare commits before syncing. Use [the source pins](manifest/source-pins.md) for external layers. Follow [the build notes](docs/build-qemuarm64.md) if an image needs rebuilding. Avoid starting a full rebuild when the tested artifact still matches.

## Implementation map

- Keep [the v1 grammar](docs/input-grammar.md) and [CSV](config/morse_map.csv) authoritative. Left/right/middle mean dot/dash/commit. Release rearms. Overlap cancels and locks until both primaries are up. Wheel, timing and power gestures are outside v1. US QWERTY covers 95 printable ASCII characters, including project-specific codes.
- `driver/hid_morse_kbd_main.c` attaches to Linux input, queues events and emits a virtual keyboard. `tools/morse_fsm_core.h` and `tools/morse_keymap_shared.h` are shared. Regenerate `driver/morse_map_kernel.h` with `make -C tools kernel-map` after an intentional map change. Test the host and affected targets.
- `include/morse_hid_uapi.h` and `driver/morse_hid_chrdev.c` define ABI v1. `morsed` owns the single diagnostic reader. Stop it before a direct self-test or module unload. The HUD reads snapshots. Keep power execution disabled. See [architecture](docs/architecture.md), [ABI](docs/character-device.md) and [service](docs/daemon-hud.md).
- `meta-morse-mouse/` packages the project. Use separate `build-qemu` and `build-rpi` trees. Never install a QEMU kernel module on the Pi. Run `tests/qemu_*.py` one at a time from the root after building the matching development image. Check `build-qemu/test-results/` for skips, failures and kernel diagnostics. Some runners only save transcripts. The SSH runner also needs local provisioning.
- The Pi image uses a narrow receiver selector with grabbing off. Confirm Linux IDs and capabilities before enabling a temporary grab. Keep a separate keyboard available.

## Downloadable milestone

[v0.4.0](docs/release-v0.4.0.md) is a software milestone. Preserve the tag and downloads. Public images come from clean build directories with `config/public-release.conf`. The private provisioned image in `build-rpi/image-verification/` is for the owner's session only. Use the public packaging checks and run `tests/public_qemu_smoke.py` against the extracted QEMU bundle for future releases.

## Evidence and completion

1. Protect ignored build trees, network data, keys, generated archives and provisioned images. Keep raw captures local. Commit reviewed, redacted evidence only. Never infer board behavior from Windows, QEMU or an offline image.
2. Identify the exact removable microSD before any write. Confirm the target and permission to erase it with the owner. Never write an internal drive. The owner must handle physical connections, button presses and visible local text verification.
3. Track receiver acceptance in #2, integration in #11 and demo/documentation in #12. Record actual failures and skips alongside successes. Do not close a task until its acceptance criteria are evidenced. Update status, README, board and results as appropriate.
4. Edit `wiki/` in Git. Keep `docs/Project-Overview.md` and `docs/Project-Schedule.md` identical to the corresponding wiki sources. A push changing `wiki/` on `main` publishes the wiki. Check the workflow and public links.
5. Preserve `coursera-sprint-1` and `coursera-sprint-2`. Wait for verified hardware, demo and documentation before tagging `coursera-sprint-3` or publishing a final release. Never attach a provisioned image. The owner handles course submission and personal posts.
