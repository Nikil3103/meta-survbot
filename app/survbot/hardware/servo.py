"""SG90 camera servo on hardware PWM (GPIO19)."""
import threading
from .pwm import Pwm

PERIOD_NS = 20_000_000                    # 50 Hz
MIN_PULSE_NS, MAX_PULSE_NS = 500_000, 2_400_000

def pulse_ns(angle):
    angle = max(0, min(180, angle))
    return MIN_PULSE_NS + (MAX_PULSE_NS - MIN_PULSE_NS) * angle // 180

class Servo:
    def __init__(self, cfg):
        self.angles = cfg.servo_angles
        self.position = "center"
        self.pwm = Pwm(cfg.pwm_root, cfg.servo_pwm_channel, PERIOD_NS)
        self._lock = threading.Lock()
        self.move("center")

    def move(self, position):
        if position not in self.angles:
            raise ValueError(f"unknown position: {position}")
        with self._lock:
            self.position = position
            self.pwm.set(pulse_ns(self.angles[position]))

    def status(self):
        if not self.pwm.available:
            return "error", "PWM unavailable (see log)"
        return "unverified", "PWM ready. Use Test and watch the servo"
