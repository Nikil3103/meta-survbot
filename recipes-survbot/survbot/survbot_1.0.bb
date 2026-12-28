SUMMARY = "Survbot application (web dashboard and face recognition)"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"

SRC_URI = " \
    file://web.py \
    file://face.py \
    file://hardware.py \
    file://index.html \
    file://models \
"
S = "${WORKDIR}"

do_install() {
    install -d ${D}/opt/survbot/models
    install -m 0644 ${WORKDIR}/*.py ${WORKDIR}/index.html ${D}/opt/survbot/

    if [ -f ${WORKDIR}/models/haarcascade_frontalface_default.xml ]; then
        install -m 0644 ${WORKDIR}/models/haarcascade_frontalface_default.xml ${D}/opt/survbot/models/
    else
        bbwarn "survbot: no Haar cascade in files/models; face recognition will be offline"
    fi
}

FILES:${PN} = "/opt/survbot"

RDEPENDS:${PN} = " \
    python3-core \
    python3-modules \
    python3-numpy \
    python3-opencv \
    python3-gpiod \
    ca-certificates \
    kernel-module-uvcvideo \
"
