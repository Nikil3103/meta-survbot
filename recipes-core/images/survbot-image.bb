SUMMARY = "Survbot image"
LICENSE = "MIT"

inherit core-image extrausers

IMAGE_FEATURES += "ssh-server-openssh allow-root-login"

# Set SURVBOT_ROOT_HASH in kas-local.yml (see README). "*" means no password login.
SURVBOT_ROOT_HASH ?= "*"
EXTRA_USERS_PARAMS = "usermod -p '${SURVBOT_ROOT_HASH}' root;"

# Add one line per lesson
# Lesson 1: Wi-Fi
IMAGE_INSTALL:append = " survbot-wifi kernel-modules nano"

# Room for uploaded faces and saved photos (KiB)
IMAGE_ROOTFS_EXTRA_SPACE = "524288"
