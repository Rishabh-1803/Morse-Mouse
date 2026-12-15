#!/usr/bin/env python3
"""Package v0.4.0 from two dedicated, unprovisioned Yocto development builds."""
import argparse
import bz2
import hashlib
from pathlib import Path
import re
import shutil
import struct
import subprocess
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
VERSION = "v0.4.0"


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_hashes(path, files):
    path.write_text("".join(f"{digest(f)}  {f.name}\n" for f in sorted(files)))


def pi_rootfs(image, dest, build):
    with image.open("rb") as src:
        mbr = src.read(512)
        require(mbr[-2:] == b"\x55\xaa", "Missing MBR")
        require(mbr[450] in (0xB, 0xC, 0xE) and mbr[466] == 0x83, "Unexpected partition layout")
        offset = struct.unpack_from("<I", mbr, 454)[0] * 512
        mtype = next(build.glob(
            "tmp/work/*/core-image-morse-dev/*/recipe-sysroot-native/usr/bin/mtype"
        ), None)
        require(mtype, "Missing Yocto mtype for FAT boot checks")

        def boot(name):
            return subprocess.check_output([str(mtype), "-i", f"{image}@@{offset}", "::" + name])

        require(boot("kernel8.img")[56:60] == b"ARM\x64", "Missing ARM64 kernel")
        require(boot("bcm2711-rpi-4-b.dtb") and boot("start4.elf"), "Missing Pi boot files")
        require(b"arm_64bit=0" not in boot("config.txt"), "32-bit boot override")
        cmdline = boot("cmdline.txt")
        partuuid = re.search(rb"root=PARTUUID=([0-9a-fA-F]+)-02", cmdline)
        require(b"root=/dev/mmcblk0p2" in cmdline or
                (partuuid and int(partuuid.group(1), 16) == struct.unpack_from("<I", mbr, 440)[0]),
                "Wrong Pi root partition")
        start, blocks = struct.unpack_from("<II", mbr, 470)
        src.seek(start * 512)
        with dest.open("wb") as out:
            left = blocks * 512
            while left:
                buf = src.read(min(left, 1024 * 1024))
                require(buf, "Truncated root partition")
                out.write(buf)
                left -= len(buf)
    return dest


def check_rootfs(path, manifest, pi):
    def read(command):
        return subprocess.run(["debugfs", "-R", command, str(path)], check=True,
                              capture_output=True).stdout

    packages = {line.split()[0] for line in manifest.read_text().splitlines() if line}
    require(not any(p.startswith(("morse-test-access", "dropbear", "openssh-sshd"))
                    for p in packages), "Refusing remote access packages")
    required = {"morsed", "morse-hid-test", "hid-morse-kbd", "evtest"}
    if pi:
        required.update({"linux-firmware-bcm43455", "wireless-regdb-static", "usbutils",
                         "kernel-module-brcmfmac-wcc-6.6.63-v8", "kernel-module-uinput-6.6.63-v8"})
    require(required <= packages, f"Missing packages: {required - packages}")
    require(b"Type: directory" in read("stat /etc"), "Unreadable filesystem")
    passwd = read("cat /etc/passwd")
    # Minimal builds may keep the console account in passwd without a shadow file.
    local_root = passwd.startswith(b"root::") or (passwd.startswith(b"root:x:") and
                                                  read("cat /etc/shadow").startswith(b"root::"))
    require(local_root, "Unexpected development console account")
    for name in ("/home/root/.ssh", "/root/.ssh", "/etc/dropbear", "/usr/sbin/sshd",
                 "/usr/sbin/dropbear", "/etc/wpa_supplicant/wpa_supplicant-wlan0.conf"):
        require(not read("stat " + name), f"Private or remote access path present: {name}")
    # Poky's default Pi interfaces file names a generic, inactive WPA example.
    # Match both files byte-for-byte against the pinned upstream layer.
    recipes = ROOT / "poky/meta"
    init = recipes / "recipes-core/init-ifupdown/init-ifupdown-1.0"
    interfaces = read("cat /etc/network/interfaces")
    stock = init / ("interfaces" if pi else "qemuall/interfaces")
    require(interfaces == stock.read_bytes(), "Non-stock network configuration")
    require(b"auto wlan0" not in interfaces, "Automatic WLAN startup")
    if pi:
        example = recipes / "recipes-connectivity/wpa-supplicant/wpa-supplicant/wpa_supplicant.conf-sane"
        require(read("cat /etc/wpa_supplicant.conf") == example.read_bytes(), "Non-stock WLAN file")
    require(b"power_mode=disabled" in read("cat /etc/morsemouse/morsed.conf"), "Power policy")
    require(b"Type: directory" in read("stat /usr/share/common-licenses"), "License files missing")
    require(b"hid_morse_kbd" in read("cat /etc/modules-load.d/hid_morse_kbd.conf"), "Autoload")
    if pi:
        selector = read("cat /etc/modprobe.d/morse-mouse.conf")
        for arg in (b"target_vendor=0x3151", b"target_product=0x1020", b"grab_on_bind=0"):
            require(arg in selector, "Unexpected Pi selector")
        index = read("cat /lib/modules/6.6.63-v8/modules.dep")
        for mod in (b"brcmfmac", b"brcmfmac-wcc", b"cfg80211", b"hid_morse_kbd", b"uinput"):
            require(b"/" + mod + b".ko" in index, f"Missing module {mod!r}")
        for name in ("cypress/cyfmac43455-sdio.bin", "cypress/cyfmac43455-sdio.clm_blob",
                     "brcm/brcmfmac43455-sdio.raspberrypi,4-model-b.txt", "regulatory.db"):
            require(read("cat /lib/firmware/" + name), f"Missing firmware {name}")


def package(build, out, pi):
    machine = "raspberrypi4-64" if pi else "qemuarm64"
    target = "raspberry-pi-4-arm64" if pi else "qemu-arm64"
    name = f"MorseMouse-{VERSION}-{target}"
    deploy = build / "tmp/deploy/images" / machine
    image = f"core-image-morse-dev-{machine}.rootfs"
    licenses = build / "tmp/deploy/licenses" / machine.replace("-", "_")
    conf = (build / "conf/local.conf").read_text()
    require((ROOT / "config/public-release.conf").read_text() in conf, "Missing public config")
    require('MORSE_ENABLE_TEST_ACCESS = "1"' not in conf and "MORSE_PRIVATE_FILES" not in conf,
            "Use a fresh, unprovisioned build directory")
    with tempfile.TemporaryDirectory(dir=out) as work:
        tmp = Path(work)
        folder = tmp / name
        folder.mkdir()
        if pi:
            disk = folder / (name + ".img")
            with bz2.open(deploy / (image + ".wic.bz2"), "rb") as src, disk.open("wb") as dst:
                shutil.copyfileobj(src, dst)
            rootfs = pi_rootfs(disk, tmp / "root.ext4", build)
            shutil.copyfile(licenses / "rpi-bootfiles/LICENCE.broadcom", folder / "LICENCE.broadcom")
        else:
            rootfs = folder / "rootfs.ext4"
            shutil.copyfile(deploy / (image + ".ext4"), rootfs)
            shutil.copyfile(deploy / "Image", folder / "Image")
            shutil.copyfile(ROOT / "tools/run-public-qemu.sh", folder / "run-qemu.sh")
        manifest = deploy / (image + ".manifest")
        check_rootfs(rootfs, manifest, pi)
        shutil.copyfile(manifest, folder / "packages.manifest")
        shutil.copyfile(licenses / image / "license.manifest", folder / "license.manifest")
        kernel = "linux-raspberrypi" if pi else "linux-yocto"
        shutil.copyfile(licenses / kernel / "generic_GPL-2.0-only", folder / "GPL-2.0.txt")
        shutil.copyfile(ROOT / "manifest/source-pins.md", folder / "source-pins.md")
        shutil.copyfile(ROOT / f"docs/release-{VERSION}.md", folder / "README.md")
        write_hashes(folder / "FILES.sha256", list(folder.iterdir()))
        archive = out / (name + ".zip")
        with ZipFile(tmp / archive.name, "w", ZIP_DEFLATED, compresslevel=6) as z:
            for f in sorted(folder.iterdir()):
                z.write(f, f.relative_to(tmp))
        (tmp / archive.name).replace(archive)
        print(f"Checked and packaged {archive.name}", flush=True)
        return archive


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qemu", type=Path, required=True)
    parser.add_argument("--pi", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    archives = [package(args.qemu, args.out, False), package(args.pi, args.out, True)]
    write_hashes(args.out / "SHA256SUMS", archives)


if __name__ == "__main__":
    main()
