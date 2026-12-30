SUMMARY = "Survbot image"
LICENSE = "MIT"

inherit core-image extrausers

IMAGE_FEATURES += "ssh-server-openssh allow-root-login"

IMAGE_INSTALL:append = " survbot-wifi kernel-modules nano survbot-services survbot v4l-utils"
IMAGE_ROOTFS_EXTRA_SPACE = "524288"
