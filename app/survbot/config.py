"""Fixed settings (paths, pins, tuning), read from the environment (survbot.env).

Settings that the user changes on the web page are in settings.py.
"""

import os
from dataclasses import dataclass
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent.parent  # /opt/survbot on the robot


@dataclass(frozen=True)
class Config:
    data_dir: Path
    model_dir: Path
    web_port: int
    camera_index: str
    face_threshold: float
    unknown_frames: int
    clear_frames: int
    cooldown_s: int
    gpio_chip: str
    pwm_root: Path
    motor_pins: tuple
    speed_pwm_channel: int
    servo_pwm_channel: int
    servo_angles: dict
    trig_pin: int
    echo_pin: int

    @property
    def known_faces_dir(self):
        return self.data_dir / "known_faces"

    @property
    def unknown_faces_dir(self):
        return self.data_dir / "unknown_faces"

    @property
    def log_dir(self):
        return self.data_dir / "logs"

    @property
    def settings_path(self):
        return self.data_dir / "settings.json"

    @property
    def cascade_path(self):
        return self.model_dir / "haarcascade_frontalface_default.xml"


def load(env=None):
    env = os.environ if env is None else env

    def get(key, default):
        return env.get(key, "").strip() or str(default)

    return Config(
        data_dir=Path(get("SURVBOT_DATA_DIR", "/var/lib/survbot")),
        model_dir=Path(get("SURVBOT_MODEL_DIR", APP_DIR / "models")),
        web_port=int(get("WEB_PORT", 8080)),
        camera_index=get("CAMERA_INDEX", "auto").lower(),
        face_threshold=float(get("FACE_CONFIDENCE_THRESHOLD", 70)),
        unknown_frames=int(get("UNKNOWN_FRAMES_REQUIRED", 5)),
        clear_frames=int(get("UNKNOWN_CLEAR_FRAMES_REQUIRED", 15)),
        cooldown_s=int(get("ALERT_COOLDOWN_SECONDS", 30)),
        gpio_chip=get("GPIO_CHIP", "/dev/gpiochip0"),
        pwm_root=Path(get("PWM_ROOT", "/sys/class/pwm")),
        motor_pins=tuple(int(get(f"PIN_IN{n}", d))
                         for n, d in ((1, 17), (2, 27), (3, 22), (4, 23))),
        speed_pwm_channel=int(get("SPEED_PWM_CHANNEL", 0)),   # GPIO18
        servo_pwm_channel=int(get("SERVO_PWM_CHANNEL", 1)),   # GPIO19
        servo_angles={name: int(get(f"SERVO_{name.upper()}", d))
                      for name, d in (("left", 150), ("center", 90), ("right", 30))},
        trig_pin=int(get("PIN_TRIG", 24)),
        echo_pin=int(get("PIN_ECHO", 25)),
    )
