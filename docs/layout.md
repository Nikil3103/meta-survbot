# Where things are

## On the robot

| Location | Contents | Changes at run time? |
|----------|----------|----------------------|
| `/opt/survbot/` | the Python program, web pages, Haar cascade | no |
| `/etc/survbot/survbot.env` | pins and tuning | only if you edit it |
| `/var/lib/survbot/` | `settings.json`, `known_faces/`, `unknown_faces/`, `logs/` | yes |
| `/usr/lib/systemd/system/survbot.service` | starts the program at boot | no |

The usual Linux convention (FHS):

- `/opt/<name>`: a self-contained add-on application, kept in one folder. Used here.
- `/usr/bin`, `/usr/lib/<name>`: programs that are part of the distribution.
- `/usr/share/<name>`: read-only data that does not depend on the CPU type.
- `/etc/<name>`: configuration.
- `/var/lib/<name>`: data the program creates or changes. Uploads and settings go here.

To move the program, change `APP_DIR` in `recipes-survbot/survbot/survbot_1.0.bb`.

## In the repository (`app/survbot/`)

| File | Job |
|------|-----|
| `__main__.py` | creates the parts and starts them |
| `config.py`, `settings.py` | fixed configuration; web settings and login |
| `camera.py` | the only code that reads the camera |
| `recognizer.py`, `vision.py`, `notifier.py` | faces, unknown events, email |
| `robot.py` | driving and safety rules |
| `hardware/` | `motors.py`, `servo.py`, `sonar.py`, `pwm.py` |
| `web/` | server, face uploads, pages |

## Status colours

- **Green**: working, confirmed by the hardware (camera, sensor).
- **Blue**: software is ready but the part cannot report back (motors, speed, servo).
  Press **Test** and watch it.
- **Amber**: not detected.
- **Red**: error or blocked.
