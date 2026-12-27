"""Entry point: python3 -m survbot"""

import signal
import threading

from . import config
from .camera import Camera
from .hardware.motors import Motors
from .hardware.servo import Servo
from .hardware.sonar import Sonar
from .notifier import EmailNotifier
from .robot import Robot
from .settings import Settings
from .vision import Vision
from .web.server import make_server


class App:
    def __init__(self, cfg):
        for folder in (cfg.known_faces_dir, cfg.unknown_faces_dir, cfg.log_dir):
            folder.mkdir(parents=True, exist_ok=True)
        self.cfg = cfg
        self.settings = Settings(cfg.settings_path)
        self.camera = Camera(cfg.camera_index)
        self.notifier = EmailNotifier(self.settings, cfg.cooldown_s)
        self.vision = Vision(cfg, self.camera, self.notifier)
        self.motors = Motors(cfg)
        self.servo = Servo(cfg)
        self.sonar = Sonar(cfg)
        self.robot = Robot(self.motors, self.sonar, self.settings)
        self.sonar.on_reading = self.robot.check
        self.stop = threading.Event()

    def start(self):
        self.camera.start()
        self.vision.start()
        self.sonar.start()
        threading.Thread(target=self._watchdog, daemon=True).start()

    def _watchdog(self):
        while not self.stop.wait(0.1):
            self.robot.check()

    def close(self):
        self.stop.set()
        self.robot.move("stop")
        self.sonar.stop()
        self.vision.stop()
        self.camera.stop()
        self.notifier.wait()
        self.motors.close()


def main():
    app = App(config.load())
    server = make_server(app, "0.0.0.0", app.cfg.web_port)

    def shutdown(signum, frame):
        app.stop.set()
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, shutdown)
    signal.signal(signal.SIGINT, shutdown)
    app.start()
    print(f"[WEB] Dashboard on port {app.cfg.web_port}")
    try:
        server.serve_forever()
    finally:
        app.close()
        server.server_close()


if __name__ == "__main__":
    main()
