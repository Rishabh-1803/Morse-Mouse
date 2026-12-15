# Raspberry Pi 4 session

**Goal** — Demonstrate real typing and recovery on the borrowed 8 GB Pi 4 with the Zebronics PULSE 2.4 GHz receiver. The QEMU integration gate has passed. Budget the short loan for observations that require the board. Prepare the card and recording setup first if possible.

Use the [results sheet and character card](final-session-results.md) as the log index. The [Windows mouse check](../evidence/hardware/2026-11-18-windows-mouse.md) provides candidate USB IDs `3151:1020`. Confirm the actual Linux device before changing its grab state.

The steps below use the owner's private test build. The [public release](release-v0.4.0.md) has its own checksums and a local console only. It has no configured Wi-Fi profile or SSH server.

## 1. Prepare on the laptop

From the existing WSL project root, with local provisioning already in place, run these one at a time. Stop on any error.

```bash
git status --short --branch
git rev-parse HEAD
make -C tools test
python3 tools/provision_test_access.py --check
python3 tools/verify_pi_image.py
cmp build-rpi/image-verification/verification.json evidence/builds/2026-12-15-rpi-image-verification.json
sha256sum build-rpi/image-verification/morsemouse-dev.wic
```

These checks run on the provisioned development build. A silent `cmp` with exit code 0 confirms the recorded build. Check the raw digest against `image_sha256` in [the report](../evidence/builds/2026-12-15-rpi-image-verification.json). If a later build differs, review it and record a new report before use. Retire the November 17 card image from testing. It lacks the Wi-Fi driver and firmware.

Have the owner identify the card. In Windows PowerShell run this read-only command before and after inserting it.

```powershell
Get-Disk | Select-Object Number,FriendlyName,BusType,Size,IsBoot,IsSystem,IsReadOnly
```

Match the change, reader, media size and model. Recheck immediately before writing. If the target is uncertain or marked boot/system, stop. Never assume a drive number or select the laptop's internal disk. Confirm permission to erase the identified microSD. Use a disk imager's custom raw image option to write the entire verified `.wic` to that card with verification enabled. If the picker needs a `.img` extension, use a private byte-for-byte copy and check its hash. Skip imager OS customization. Decline Windows format prompts for Linux partitions. Record successful read-back verification and safely eject.

## 2. Boot and connect

With the Pi powered off, insert the card. Connect display, separate USB keyboard and USB-C power. Start with the mouse receiver disconnected to make enumeration clear. Keep local console access throughout. Use the development console on HDMI tty1. Once logged in as root, run the following on the **Pi**.

```sh
tr -d '\000' < /proc/device-tree/model
echo
uname -a
grep MemTotal /proc/meminfo
modinfo hid_morse_kbd | grep -E '^(version|vermagic):'
ls -l /dev/morse_hid
morse_hud_client
ip -4 addr show wlan0
wpa_cli -i wlan0 status | grep '^wpa_state='
dropbearkey -y -f /etc/dropbear/dropbear_rsa_host_key | grep -i fingerprint
```

Expected for this build: Pi 4, ARM64, `6.6.63-v8`, driver `0.4`, root-only `/dev/morse_hid`, `power=disabled`. Wi-Fi should show `COMPLETED` and a DHCP address. The address and host fingerprint are for local use. On the **laptop in WSL**, from the project root, run the following.

```bash
ssh -o IdentitiesOnly=yes -o StrictHostKeyChecking=ask \
  -o UserKnownHostsFile="$PWD/build-rpi/pi-known-hosts" \
  -i build-rpi/test-access-key root@morsemouse-pi.local
```

If mDNS fails, use the IPv4 address shown on the Pi. Compare the first connection's server fingerprint with the local console. Stop on mismatch. Never disable host-key checks. Use [local access notes](local-test-access.md) for provisioning.

If `wlan0` is missing, check `lsmod`, `modprobe brcmfmac` and `dmesg | grep -iE 'brcm|firmware|cfg80211'` from the console. If the interface appears late, retry `ifup wlan0` from the local keyboard. Check SSID reachability, router isolation, actual regulatory country and WPA settings with the owner as needed. Keep credentials off camera and out of logs. Continue local diagnostics if SSH is unavailable and mark the failed steps.

## 3. Identify the real receiver

Before clicking, leave `cat` running on the local console and use SSH for commands when possible. On the **Pi**, compare `lsusb` and the following list before and after plugging in the receiver. The ordinary keyboard must stay connected. All of the following commands run on the Pi, either locally or via SSH.

```sh
for dev in /sys/class/input/event*/device; do
    printf '%s  %s:%s  %s\n' "$dev" "$(cat "$dev/id/vendor")" \
        "$(cat "$dev/id/product")" "$(cat "$dev/name")"
done
for p in /sys/module/hid_morse_kbd/parameters/*; do
    printf '%s = %s\n' "$p" "$(cat "$p")"
done
dmesg | grep hid_morse_kbd | tail -20
```

If `3151:1020` is confirmed, inspect its interfaces and available HID report descriptors.

```sh
lsusb -v -d 3151:1020 | grep -E 'idVendor|idProduct|bInterface|bEndpoint|bNumEndpoints|bcdHID|wDescriptorLength'
for f in /sys/bus/hid/devices/0003:3151:1020.*/report_descriptor; do
    [ -r "$f" ] || continue
    echo "$f"
    od -An -tx1 -v "$f"
done
```

Record unavailable descriptors explicitly. If the ID differs, investigate the actual receiver, capabilities and Pi selector before continuing. Never widen the selector to grab every mouse. `evtest` without arguments lists nodes and prompts for a number. Choose the confirmed mouse interface. Record left/right/middle press and release, motion and wheel directions. Stop with Ctrl+C. Compare capabilities with [QEMU](../evidence/input/2026-11-02-qemu-evdev-runtime-events.md). Wheel input must not append symbols.

## 4. Show actual typing and diagnostics

1. On HDMI tty1 keep `cat` running with no arguments. Leave it in the foreground so generated keys go to a text consumer, away from a shell prompt. Use a US layout and turn Caps Lock off. A remote SSH session cannot show local keyboard entry by itself.
2. In SSH run `evtest` and choose `MorseMouse Virtual Keyboard` by name. Optionally run `morse_hud_client --watch` in another SSH session. The HUD is a periodic snapshot and can miss rapid intermediate events.
3. Ask the owner to press and release each button separately. Follow the [character card](final-session-results.md) to type `Aa1!`. Verify visible text and key-down/key-up events including balanced Shift. For `.-` then middle, expect uppercase A and ASCII 65. A second middle click or the unmapped `..--` then middle should emit nothing. Test left/right overlap, release one, then both, and enter a fresh A. Confirm no stuck modifiers.
4. Stop the daemon before opening the exclusive stream. With `cat` still active, enter a fresh A after the stop to queue records, then run the self-test.

```sh
/etc/init.d/morsed stop
# Enter .- and middle on the mouse now.
morse-hid-test --self-test
echo "self-test exit $?"
/etc/init.d/morsed start
sleep 2
morse_hud_client
```

Record each PASS, FAIL and SKIP. A read-pointer check needs a queued event. Repeat with input if it skips. Expected success includes exit 0 and no FAIL lines.

## 5. Exercise recovery while the board is available

- Unplug with a partial sequence and replug. Re-discover nodes each time. Confirm disconnect and reconnect, no stale partial character, unrelated keyboard still usable and a fresh A works.
- Verify `/etc/init.d/morsed restart`. Stop the service and wait four seconds to check stale telemetry. For missing data, while stopped, temporarily rename `/run/morsemouse/status` to a free name in the same directory, run the client and restore the file. Restart the service and check for fresh data.
- For a missing driver, stop the service, unload with `rmmod hid_morse_kbd`, start the service and check the HUD after two seconds. Load with `modprobe hid_morse_kbd` and check recovery. Stop on any unexpected command failure. Do not force an unload.
- Test grab only after confirming the exact mouse selector and spare keyboard. Run the block below interactively, stopping between commands to observe results. The config file supplies the paired IDs. Check the live parameter and kernel log before relying on the grab.

```sh
/etc/init.d/morsed stop
rmmod hid_morse_kbd
modprobe hid_morse_kbd grab_on_bind=1
cat /sys/module/hid_morse_kbd/parameters/grab_on_bind
dmesg | grep hid_morse_kbd | tail -10
# Check mouse evtest suppression, working virtual text and unaffected keyboard.
rmmod hid_morse_kbd
# Check that mouse events return in evtest before reloading.
modprobe hid_morse_kbd
cat /sys/module/hid_morse_kbd/parameters/grab_on_bind
/etc/init.d/morsed start
sleep 2
morse_hud_client
```

Confirm the default grab state is off again. If removing the module fails, check for an open diagnostic reader. Stop the local `cat` with Ctrl+C when done.

## 6. Before returning the board

Record the [hardware demo](final-demo-plan.md) while the board is present. Save raw observations privately on the laptop. Check the recording, logs, boot information, module version and four characters before disconnecting. Document any failures with the exact image and reproduction steps. Copy only reviewed, redacted text into `evidence/hardware/`. Remove credentials, network names and addresses, serial numbers, host keys and unrelated device details.

Stop `morsed`, run `sync` and perform a normal OS `poweroff` on the Pi. Wait for shutdown before disconnecting power. Retrieve the personal microSD and receiver. OS shutdown is separate from the deferred Morse power feature.

## Rebuild only if needed

Use [pinned layers](../manifest/source-pins.md), the existing Pi configuration and [local access setup](local-test-access.md). From the WSL root use a subshell so the verification step runs in the right directory.

```bash
( source poky/oe-init-build-env build-rpi && bitbake core-image-morse-dev core-image-morse )
python3 tools/verify_pi_image.py
```

The Pi build uses `MACHINE = "raspberrypi4-64"`, `ENABLE_UART = "1"`, Poky, `meta-morse-mouse`, `meta-openembedded/meta-oe` and `meta-raspberrypi`. Keep the QEMU build separate. On a fresh host, initialize the respective build directories, add the layers once and use [the build notes](build-qemuarm64.md). The laptop uses `BB_GIT_SHALLOW:pn-linux-raspberrypi = "1"` and `BB_GIT_SHALLOW_DEPTH:pn-linux-raspberrypi = "1"`. `python3 tools/cache_pi_kernel.py` can prepare the exact pinned kernel revision if missing. Recheck image identity and publish only a sanitized report for a new build.
