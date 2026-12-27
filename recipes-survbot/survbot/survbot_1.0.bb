SUMMARY = "Survbot surveillance robot application"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"

# The application source lives in app/ at the top of this repository
FILESEXTRAPATHS:prepend := "${THISDIR}/../..:"
SRC_URI = "file://app"

S = "${WORKDIR}/app"

# Where the program goes on the robot. Change it only here.
APP_DIR = "/opt/survbot"
DATA_DIR = "${localstatedir}/lib/survbot"

inherit systemd

SYSTEMD_SERVICE:${PN} = "survbot.service"

do_install() {
    install -d ${D}${APP_DIR}/models
    cp -r ${S}/survbot ${D}${APP_DIR}/
    find ${D}${APP_DIR} -name __pycache__ -prune -exec rm -rf {} +
    find ${D}${APP_DIR} -type d -exec chmod 0755 {} +
    find ${D}${APP_DIR} -type f -exec chmod 0644 {} +
    chown -R root:root ${D}${APP_DIR}

    cascade=${S}/models/haarcascade_frontalface_default.xml
    install -m 0644 $cascade ${D}${APP_DIR}/models/
    install -d -m 0700 ${D}${DATA_DIR} ${D}${DATA_DIR}/known_faces
    for photo in ${S}/known_faces/*.jpg ${S}/known_faces/*.jpeg ${S}/known_faces/*.png; do
        if [ -f "$photo" ]; then
            install -m 0600 "$photo" ${D}${DATA_DIR}/known_faces/
        fi
    done

    install -d ${D}${sysconfdir}/survbot
    install -m 0644 ${S}/survbot.env ${D}${sysconfdir}/survbot/survbot.env

    install -d ${D}${systemd_system_unitdir}
    sed 's|@APP_DIR@|${APP_DIR}|' ${S}/survbot.service > ${D}${systemd_system_unitdir}/survbot.service
}

FILES:${PN} += "${APP_DIR} ${DATA_DIR}"
CONFFILES:${PN} = "${sysconfdir}/survbot/survbot.env"

RDEPENDS:${PN} = " \
    python3-core \
    python3-modules \
    python3-numpy \
    python3-opencv \
    python3-gpiod \
    ca-certificates \
    kernel-module-uvcvideo \
"
