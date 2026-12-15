SUMMARY = "Optional locally provisioned MorseMouse test access"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"
FILESEXTRAPATHS:prepend := "${MORSE_PRIVATE_FILES}:"
SRC_URI = "${@bb.utils.contains('MORSE_ENABLE_TEST_ACCESS', '1', 'file://authorized_keys', '', d)}"
SRC_URI:append:raspberrypi4-64 = "${@bb.utils.contains('MORSE_ENABLE_TEST_ACCESS', '1', ' file://wpa_supplicant.conf', '', d)}"
S = "${WORKDIR}"
PACKAGE_ARCH = "${MACHINE_ARCH}"
RDEPENDS:${PN} = "dropbear"
# The minimal image omits the BSP's optional kernel/firmware recommendations.
# On this kernel the BCM43455 SDIO ID requests brcmfmac-wcc at probe time.
RDEPENDS:${PN}:append:raspberrypi4-64 = " \
    wpa-supplicant wpa-supplicant-cli iw wireless-regdb-static usbutils avahi-daemon \
    kernel-module-brcmfmac kernel-module-brcmfmac-wcc kernel-module-ipv6 \
    linux-firmware-bcm43455 linux-firmware-cypress-license \
"
do_install() {
    install -d -m 0700 ${D}${ROOT_HOME}/.ssh
    install -m 0600 ${WORKDIR}/authorized_keys ${D}${ROOT_HOME}/.ssh/authorized_keys
}
do_install:append:raspberrypi4-64() {
    install -d -m 0700 ${D}${sysconfdir}/wpa_supplicant
    install -m 0600 ${WORKDIR}/wpa_supplicant.conf ${D}${sysconfdir}/wpa_supplicant/wpa_supplicant-wlan0.conf
}
FILES:${PN} += "${ROOT_HOME}/.ssh"

python __anonymous() {
    if d.getVar('MORSE_ENABLE_TEST_ACCESS') != '1':
        raise bb.parse.SkipRecipe('local test access provisioning is disabled')
}
