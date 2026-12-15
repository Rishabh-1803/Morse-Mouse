#!/usr/bin/env python3
"""Boot an extracted MorseMouse QEMU release, exercise actual USB events and exit."""
import argparse
import hashlib
from pathlib import Path
import sys
import time

import pexpect


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def check(ok, label):
    if not ok:
        raise RuntimeError(label)
    print("PASS", label, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Extracted QEMU folder containing run-qemu.sh")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()
    disk = args.folder / "rootfs.ext4"
    before = digest(disk)
    guest = pexpect.spawn("sh", ["run-qemu.sh"], cwd=str(args.folder), encoding="utf-8",
                          codec_errors="replace", timeout=100)
    if args.verbose:
        guest.logfile_read = sys.stdout
    prompt = "root@qemuarm64:~#"

    def shell(cmd):
        guest.sendline(cmd)
        guest.expect_exact(prompt)
        return guest.before

    def send_a():
        guest.send("\x01c")
        guest.expect_exact("(qemu)")
        # Guest input can arrive while the monitor owns the same terminal.
        chunks = []
        for mask in [1, 0, 2, 0, 4, 0]:
            guest.sendline(f"mouse_button {mask}")
            guest.expect_exact("(qemu)")
            chunks.append(guest.before)
            time.sleep(0.12)
        guest.send("\x01c")
        time.sleep(0.3)
        return "".join(chunks)

    try:
        guest.expect_exact("login:")
        guest.sendline("root")
        guest.expect_exact(prompt)
        check("aarch64" in shell("uname -m"), "ARM64 console login")
        shell("stty -echo")
        status = shell("sleep 2; morse_hud_client")
        check(all(x in status for x in ("daemon=running", "driver=ready", "power=disabled",
                                        "connected=1")), "daemon, driver, disabled power and tablet")
        guest.sendline("evtest")
        guest.expect(r"(/dev/input/event\d+):\s+MorseMouse Virtual Keyboard")
        node = guest.match.group(1)
        guest.expect_exact("Select the device event number")
        guest.sendline(node.split("event")[-1])
        guest.expect_exact("Testing ...")
        events = send_a()
        time.sleep(0.5)
        guest.sendcontrol("c")
        guest.expect_exact(prompt)
        events += guest.before
        position = -1
        for key, value in (("LEFTSHIFT", 1), ("A", 1), ("A", 0), ("LEFTSHIFT", 0)):
            position = events.find(f"(KEY_{key}), value {value}", position + 1)
            if position < 0:
                raise RuntimeError(f"Missing or out-of-order KEY_{key} value {value}")
        check(True, "balanced Shift+A from dot, dash and commit")
        status = shell("sleep 2; morse_hud_client")
        check("ascii=65" in status and "sequence=.-" in status, "HUD decoded A")
        shell("/etc/init.d/morsed stop")
        send_a()
        result = shell("morse-hid-test --self-test; echo TEST_RC=$?")
        check("TEST_RC=0" in result and "RESULT: ALL EXECUTED TESTS PASSED" in result
              and "[FAIL]" not in result and "[SKIP]" not in result, "diagnostic self-test without skips")
        status = shell("/etc/init.d/morsed start; sleep 2; morse_hud_client")
        check("daemon=running" in status and "driver=ready" in status, "service recovery")
        guest.sendline("poweroff")
        guest.expect(pexpect.EOF)
    finally:
        guest.close(force=True)
    check(guest.exitstatus == 0 and digest(disk) == before, "clean exit and unchanged root filesystem")


if __name__ == "__main__":
    main()
