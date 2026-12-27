"""L298N motor driver: IN1..IN4 set the direction, PWM on ENA+ENB sets the speed."""
from .pwm import Pwm
MOVES = {
    "forward": (1, 1),
    "backward": (-1, -1),
    "left": (-1, 1),
    "right": (1, -1),
    "stop": (0, 0),
}
SPEED_PERIOD_NS = 1_000_000   # 1 kHz

class Motors:
    def __init__(self, cfg):
        self.pins = cfg.motor_pins
        self.error = ""
        self._req = None
        try:
            import gpiod
            from gpiod.line import Direction, Value
            self._on, self._off = Value.ACTIVE, Value.INACTIVE
            self._req = gpiod.request_lines(
                cfg.gpio_chip, consumer="survbot-motors",
                config={self.pins: gpiod.LineSettings(
                    direction=Direction.OUTPUT, output_value=Value.INACTIVE)})
        except Exception as error:
            self.error = str(error)
            print(f"[MOTORS] Unavailable: {error}")
        self.speed_pwm = Pwm(cfg.pwm_root, cfg.speed_pwm_channel, SPEED_PERIOD_NS)

    def drive(self, command, speed):
        self.speed_pwm.set(SPEED_PERIOD_NS * speed // 100)
        if self._req is None:
            return
        left, right = MOVES[command]
        values = (left > 0, left < 0, right > 0, right < 0)
        try:
            self._req.set_values(
                {pin: self._on if v else self._off for pin, v in zip(self.pins, values)})
        except Exception as error:
            self.error, self._req = str(error), None
            print(f"[MOTORS] {error}")

    def status(self):
        if self._req is None:
            return "error", "GPIO not available (see log)"
        # The L298N sends nothing back, so software cannot see whether it is wired
        return "unverified", "GPIO ready. Use Test and watch the wheels"

    def speed_status(self):
        if not self.speed_pwm.available:
            return "error", "PWM unavailable: speed is fixed"
        return "unverified", "PWM ready on GPIO18"

    def close(self):
        self.drive("stop", 0)
        if self._req is not None:
            self._req.release()
            self._req = None