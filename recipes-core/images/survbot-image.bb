SUMMARY = "Survbot image"
LICENSE = "MIT"

inherit core-image extrausers

IMAGE_FEATURES += "ssh-server-openssh allow-root-login"

# Set SURVBOT_ROOT_HASH in kas-local.yml. "*" means no password login.
SURVBOT_ROOT_HASH ?= "*"
EXTRA_USERS_PARAMS = "usermod -p '${SURVBOT_ROOT_HASH}' root;"
IMAGE_INSTALL:append = " survbot survbot-wifi kernel-modules v4l-utils usbutils nano"
IMAGE_ROOTFS_EXTRA_SPACE = "524288"
