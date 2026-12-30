SUMMARY = "Survbot image"
LICENSE = "MIT"
inherit core-image

IMAGE_FEATURES += "ssh-server-openssh allow-root-login"
IMAGE_INSTALL:append = " survbot-wifi kernel-modules nano"
IMAGE_ROOTFS_EXTRA_SPACE = "524288"
