"""Driving rules: speed, emergency stop, obstacle stop and lost-connection stop."""

import threading
import time

from .hardware.motors import MOVES

WATCHDOG_TIMEOUT_S = 3.0


class Robot:
    def __init__(self, motors, sonar, settings):
        self.motors, self.sonar, self.settings = motors, sonar, settings
        self.command = "stop"
        self.speed = 100
        self.emergency = False
        self._last = time.monotonic()
        self._lock = threading.RLock()

    def obstacle(self):
        """(state, text). Any state except ok and unguarded blocks forward."""
        distance = self.sonar.distance
        if distance is None:
            if self.settings.get("require_sensor"):
                return "offline", "Sensor offline: forward blocked"
            return "unguarded", "Sensor offline: not protected"
        if distance <= self.settings.get("stop_distance_cm"):
            return "blocked", f"Blocked at {distance:.0f} cm"
        return "ok", "Clear"

    def forward_blocked(self):
        return self.obstacle()[0] in ("blocked", "offline")

    def move(self, command):
        if command not in MOVES:
            raise ValueError(f"unknown command: {command}")
        with self._lock:
            self._last = time.monotonic()
            if self.emergency:
                command = "stop"
            elif command == "forward" and self.forward_blocked():
                command = "stop"
            self._apply(command)
            return self.command

    def set_speed(self, speed):
        with self._lock:
            self.speed = max(0, min(100, int(speed)))
            self._apply(self.command)

    def set_emergency(self, active):
        with self._lock:
            self.emergency = bool(active)
            self._apply("stop")

    def check(self):
        """Called often: stop if an obstacle appeared or the browser went away."""
        with self._lock:
            if self.command == "stop":
                return
            if self.command == "forward" and self.forward_blocked():
                self._apply("stop")
            elif time.monotonic() - self._last > WATCHDOG_TIMEOUT_S:
                print("[ROBOT] No command received, stopping.")
                self._apply("stop")

    def _apply(self, command):
        self.command = command
        self.motors.drive(command, 0 if command == "stop" else self.speed)
