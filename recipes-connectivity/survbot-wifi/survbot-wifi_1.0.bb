SUMMARY = "Wi-Fi on wlan0 (wpa_supplicant + systemd-networkd)"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"

SRC_URI = "file://25-wlan.network"
S = "${WORKDIR}"

# Set these in local.conf
#   WIFI_SSID    = "MyWiFi"
#   WIFI_PSK     = "<64 characters printed by: wpa_passphrase MyWiFi password>"
#   WIFI_COUNTRY = "IN"
WIFI_SSID ?= ""
WIFI_PSK ?= ""
WIFI_COUNTRY ?= ""

RDEPENDS:${PN} = "wpa-supplicant iw wireless-regdb-static linux-firmware-rpidistro-bcm43455"

do_install() {
    [ -n "${WIFI_SSID}" ]    || bbfatal "survbot-wifi: WIFI_SSID is not set in local.conf"
    [ -n "${WIFI_PSK}" ]     || bbfatal "survbot-wifi: WIFI_PSK is not set in local.conf"
    [ -n "${WIFI_COUNTRY}" ] || bbfatal "survbot-wifi: WIFI_COUNTRY is not set in local.conf"

    install -d ${D}${sysconfdir}/systemd/network ${D}${sysconfdir}/wpa_supplicant
    install -m 0644 ${WORKDIR}/25-wlan.network ${D}${sysconfdir}/systemd/network/

    conf=${D}${sysconfdir}/wpa_supplicant/wpa_supplicant-wlan0.conf
    {
        echo "ctrl_interface=/run/wpa_supplicant"
        echo "country=${WIFI_COUNTRY}"
        echo "network={"
        echo "    ssid=\"${WIFI_SSID}\""
        echo "    psk=${WIFI_PSK}"
        echo "}"
    } > $conf
    chmod 0600 $conf

    # Connect at boot, so that SSH works from the first lesson
    install -d ${D}${sysconfdir}/systemd/system/multi-user.target.wants
    ln -sf ${systemd_system_unitdir}/wpa_supplicant@.service \
        ${D}${sysconfdir}/systemd/system/multi-user.target.wants/wpa_supplicant@wlan0.service
}

FILES:${PN} += "${sysconfdir}"
