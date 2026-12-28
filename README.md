# meta-survbot

Yocto (scarthgap) layer for a Raspberry Pi 4 surveillance robot. It holds everything
needed to build the image, including the application in `recipes-survbot/survbot/files/`.

## Build

Settings for `local.conf`:

    WIFI_SSID = "MyWiFi"
    WIFI_PSK = "64-characters-from-wpa_passphrase"
    WIFI_COUNTRY = "IN"
    # openssl passwd -6   (put a backslash before every $)
    SURVBOT_ROOT_HASH = "\$6\$salt\$hash"

**With kas:** kas rewrites `build/conf/local.conf` on every build, so put the lines
above in `kas-local.yml` (not committed), which kas copies into `local.conf`:

    header:
      version: 14
    local_conf_header:
      local: |
        WIFI_SSID = "MyWiFi"
        ...

Then run `kas build kas-survbot.yml:kas-local.yml`.

**With bitbake directly:** add the lines above to `build/conf/local.conf`, together
with the settings under `local_conf_header` in `kas-survbot.yml` and
`MACHINE = "raspberrypi4-64"`. Then run `bitbake survbot-image`.

Before building, put `haarcascade_frontalface_default.xml` in
`recipes-survbot/survbot/files/models/`. Flash the resulting `.wic.bz2` image.

## Lessons

For each lesson, keep only the image lines up to that lesson in
`recipes-core/images/survbot-image.bb`. Until lesson 5, start the app by hand:

    ssh root@<PI_IP>
    python3 /opt/survbot/web.py

Then open `http://<PI_IP>:8080`, log in with `admin` / `admin` and change it in Settings.

### 1. Wi-Fi
Recipe: `recipes-connectivity/survbot-wifi/`. Credentials come from `local.conf`. Check: `ip addr show wlan0`, then SSH in.

### 2. Web app and face recognition
Recipe: `recipes-survbot/survbot/`. Connect a USB camera. **Camera** and
**Face recognition** turn green. In Settings, enter the email details and upload
known faces. An unknown face sends an alert.

### 3. Camera servo (SG90)
Signal to GPIO19 (pin 35), power from a separate 5 V supply, grounds joined.
Press **Test servo**.

### 4. Motors, speed and obstacle sensor
| Part | Pi (BCM GPIO / header pin) |
|------|----------------------------|
| L298N IN1, IN2, IN3, IN4 | 17/11, 27/13, 22/15, 23/16 |
| L298N ENA and ENB (jumpers removed, one wire to both) | 18/12 |
| HC-SR04 TRIG | 24/18 |
| HC-SR04 ECHO, **through a divider** | 25/22 |

ECHO is 5 V and would damage the Pi: connect ECHO to GPIO25 through 1 kOhm, and
GPIO25 to ground through 2 kOhm. Join all grounds. Power motors from their own battery.

Lift the wheels and press **Test motors**. Forward is blocked while the sensor is
offline; to drive without it, clear that option in Settings.

### 5. Start automatically with systemd
Recipe: `recipes-survbot/survbot-services/`. After flashing:

    systemctl status survbot
    journalctl -u survbot -f
