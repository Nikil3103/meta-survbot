# meta-survbot

A Yocto (scarthgap) layer and application for a Raspberry Pi 4 surveillance robot.
The software is complete; you add one piece of hardware at a time and the
dashboard shows which parts are working. Missing hardware does not stop the app.

| Step | Add | Guide |
|------|-----|-------|
| 1 | Pi 4 and USB camera: face recognition, live stream, email | [docs/step1-camera.md](docs/step1-camera.md) |
| 2 | Camera servo | [docs/step2-servo.md](docs/step2-servo.md) |
| 3 | L298N, motors and PWM speed | [docs/step3-motors.md](docs/step3-motors.md) |
| 4 | HC-SR04 obstacle stop | [docs/step4-sensor.md](docs/step4-sensor.md) |

Where files go on the robot and how the code is split: [docs/layout.md](docs/layout.md).

## Build

1. Put `haarcascade_frontalface_default.xml` in `app/models/`.
2. `cp kas-local.yml.example kas-local.yml` and fill in Wi-Fi and the root password hash.
3. `kas build kas-survbot.yml:kas-local.yml`
4. Flash `build/tmp/deploy/images/raspberrypi4-64/survbot-image-raspberrypi4-64.rootfs.wic.bz2`.
5. Open `http://<PI_IP>:8080`, log in with `admin` / `admin`, and change it in Settings.

## Security

The dashboard uses plain HTTP, so use it only on a trusted network. The login keeps
others out, but it does not encrypt traffic. The email app password is stored in
`/var/lib/survbot/settings.json`, readable by root only. If you forget the login,
delete that file and restart; all settings return to their defaults.
