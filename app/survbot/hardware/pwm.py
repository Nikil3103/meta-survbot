"""Hardware PWM through sysfs (needs dtoverlay=pwm-2chan)."""
import time
class Pwm:
    def __init__(self, root, channel, period_ns):
        self.period_ns = period_ns
        self.path = None
        self.error = ""
        try:
            chips = sorted(c for c in root.glob("pwmchip*")
                           if int((c / "npwm").read_text()) > channel)
            if not chips:
                raise OSError("no PWM controller (is the pwm-2chan overlay loaded?)")
            path = chips[0] / f"pwm{channel}"
            if not path.exists():
                (chips[0] / "export").write_text(str(channel))
                for _ in range(20):
                    if (path / "period").exists():
                        break
                    time.sleep(0.05)
            (path / "period").write_text(str(period_ns))
            self.path = path
            self.set(0)
            (path / "enable").write_text("1")
        except (OSError, ValueError) as error:
            self.path, self.error = None, str(error)
            print(f"[PWM] Channel {channel}: {error}")

    @property
    def available(self):
        return self.path is not None

    def set(self, duty_ns):
        if self.path is None:
            return
        try:
            (self.path / "duty_cycle").write_text(str(min(int(duty_ns), self.period_ns)))
        except OSError as error:
            self.path, self.error = None, str(error)
            print(f"[PWM] {error}")