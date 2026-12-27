"""One owner for the USB camera.

Only one program can read a camera, so a background thread reads it and keeps
the newest frame. Face recognition and the web live stream both use it.
"""

import threading
import time

import cv2

FAILURE_LIMIT = 10
RETRY_DELAY_S = 5


class Camera:
    def __init__(self, setting="auto"):
        self._indices = self._parse(setting)
        self._cond = threading.Condition()
        self._frame = None
        self._seq = 0
        self.connected = False
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    @staticmethod
    def _parse(setting):
        if setting != "auto":
            try:
                return [int(v) for v in setting.split(",")]
            except ValueError:
                print(f"[CAMERA] Invalid CAMERA_INDEX '{setting}', using auto.")
        return [0, 1]

    def start(self):
        self._thread.start()

    def stop(self):
        self._stop.set()
        self._thread.join(timeout=5)

    def wait_frame(self, last_seq, timeout=1.0):
        """Return (seq, frame) newer than last_seq, or (last_seq, None)."""
        with self._cond:
            if not self._cond.wait_for(lambda: self._seq != last_seq, timeout):
                return last_seq, None
            return self._seq, self._frame.copy()

    def _open(self):
        for index in self._indices:
            device = cv2.VideoCapture(index, cv2.CAP_V4L2)
            if device.isOpened():
                device.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                device.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                ok, _ = device.read()
                if ok:
                    print(f"[CAMERA] Camera {index} connected.")
                    return device
            device.release()
        return None

    def status(self):
        if self.connected:
            return "ok", "Streaming"
        return "offline", "Not detected"

    def _run(self):
        device, failures, warned = None, 0, False
        while not self._stop.is_set():
            if device is None:
                device = self._open()
                if device is None:
                    if not warned:
                        print("[CAMERA] Not found. Will keep trying.")
                        warned = True
                    self._stop.wait(RETRY_DELAY_S)
                    continue
            warned = False
            ok, frame = device.read()
            if not ok or frame is None:
                failures += 1
                if failures >= FAILURE_LIMIT:
                    print("[CAMERA] Lost. Reconnecting.")
                    device.release()
                    device, failures, warned = None, 0, False
                    self.connected = False
                time.sleep(0.1)
                continue
            failures = 0
            self.connected = True
            with self._cond:
                self._frame = frame
                self._seq += 1
                self._cond.notify_all()
        if device is not None:
            device.release()
