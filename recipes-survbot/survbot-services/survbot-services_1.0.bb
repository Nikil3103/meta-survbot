SUMMARY = "Start Survbot automatically at boot"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"

SRC_URI = "file://survbot.service"
S = "${WORKDIR}"

inherit systemd

SYSTEMD_SERVICE:${PN} = "survbot.service"

do_install() {
    install -d ${D}${systemd_system_unitdir}
    install -m 0644 ${WORKDIR}/survbot.service ${D}${systemd_system_unitdir}/
}

RDEPENDS:${PN} = "survbot"
