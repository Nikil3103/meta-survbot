"""HC-SR04 distance sensor. The kernel timestamps the echo edges."""

import threading
import time
from datetime import timedelta

SPEED_OF_SOUND_CM_PER_NS = 34300 / 1e9
MISSES_BEFORE_OFFLINE = 3

def distance_cm(rise_ns, fall_ns):
    return (fall_ns - rise_ns) * SPEED_OF_SOUND_CM_PER_NS / 2

class Sonar:
    """Measures about 10 times a second. distance is None while there is no echo."""
    def __init__(self, cfg, on_reading=lambda: None):
        self.cfg = cfg
        self.on_reading = on_reading
        self.distance = None
        self.error = "No echo: not connected?"
        self._misses = 0
        self._req = None
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self):
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread.is_alive():
            self._thread.join(timeout=2)

    def _open(self):
        import gpiod
        from gpiod.line import Bias, Direction, Edge, Value
        self._high, self._low = Value.ACTIVE, Value.INACTIVE
        self._rising = gpiod.EdgeEvent.Type.RISING_EDGE
        return gpiod.request_lines(
            self.cfg.gpio_chip, consumer="survbot-sonar",
            config={
                self.cfg.trig_pin: gpiod.LineSettings(
                    direction=Direction.OUTPUT, output_value=Value.INACTIVE),
                self.cfg.echo_pin: gpiod.LineSettings(
                    edge_detection=Edge.BOTH, bias=Bias.PULL_DOWN),
            })

    def measure(self):
        """One reading in cm, or None if the sensor did not answer."""
        while self._req.wait_edge_events(timedelta(0)):
            self._req.read_edge_events()                  # drop stale edges
        self._req.set_value(self.cfg.trig_pin, self._high)
        time.sleep(0.00001)
        self._req.set_value(self.cfg.trig_pin, self._low)
        rise, deadline = None, time.monotonic() + 0.06
        while (left := deadline - time.monotonic()) > 0:
            if not self._req.wait_edge_events(timedelta(seconds=left)):
                break
            for event in self._req.read_edge_events():
                if event.event_type == self._rising:
                    rise = event.timestamp_ns
                elif rise is not None:
                    return distance_cm(rise, event.timestamp_ns)
        return None

    def update(self, reading):
        if reading is None:
            self._misses += 1
            if self._misses >= MISSES_BEFORE_OFFLINE:
                self.distance, self.error = None, "No echo: not connected?"
        else:
            self._misses = 0
            self.distance, self.error = reading, ""
        self.on_reading()

    def _run(self):
        while not self._stop.is_set():
            try:
                if self._req is None:
                    self._req = self._open()
                self.update(self.measure())
                self._stop.wait(0.1)
            except Exception as error:
                if str(error) != self.error:
                    print(f"[SONAR] {error}")
                self.distance, self.error = None, str(error)
                if self._req is not None:
                    self._req.release()
                    self._req = None
                self.on_reading()
                self._stop.wait(5)

    def status(self):
        if self.distance is None:
            return "offline", self.error if self.error.startswith("No echo") else "GPIO not available (see log)"
        return "ok", f"{self.distance:.0f} cm"