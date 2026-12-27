"""Face recognition loop, unknown-visitor events and the live stream pictures."""

import csv
import threading
import time
import uuid
from datetime import datetime

import cv2

from .recognizer import FaceRecognizer

RELOAD_EVERY_S = 5
MAX_PHOTOS = 500
BOX_LIFETIME_S = 1.0


class VisitTracker:
    """Turn many frames of one stranger into a single event."""

    def __init__(self, frames_required, clear_required):
        self.frames_required = frames_required
        self.clear_required = clear_required
        self.reset()

    def reset(self):
        self._seen = self._clear = 0
        self.active = False

    def update(self, unknown_present):
        """Return True once, when a new visit starts."""
        if unknown_present:
            self._seen += 1
            self._clear = 0
            if not self.active and self._seen >= self.frames_required:
                self.active = True
                return True
        else:
            self._seen = 0
            if self.active:
                self._clear += 1
                if self._clear >= self.clear_required:
                    self.reset()
        return False


class Vision:
    def __init__(self, cfg, camera, notifier):
        self.cfg, self.camera, self.notifier = cfg, camera, notifier
        self.tracker = VisitTracker(cfg.unknown_frames, cfg.clear_frames)
        self.recognizer = None
        self.error = "Starting"
        self._boxes, self._boxes_at = [], 0.0
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self):
        self._thread.start()

    def stop(self):
        self._stop.set()
        self._thread.join(timeout=5)

    def status(self):
        if self.error:
            return "error", self.error
        return "ok", "Ready"

    def person_status(self):
        if self.error or not self.camera.connected:
            return "off", "Not monitoring"
        if self.tracker.active:
            return "error", "Detected"
        return "ok", "Monitoring"

    def jpeg(self, frame):
        """Encode a frame for the live stream, with the latest face boxes."""
        if time.monotonic() - self._boxes_at < BOX_LIFETIME_S:
            for name, (x, y, w, h) in self._boxes:
                color = (0, 255, 0) if name else (0, 0, 255)
                cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
                cv2.putText(frame, name or "Unknown", (x, max(20, y - 8)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        ok, data = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 75])
        return data.tobytes() if ok else None

    def _run(self):
        seq, next_reload = 0, 0.0
        while not self._stop.is_set():
            try:
                if self.recognizer is None:
                    self.recognizer = FaceRecognizer(
                        self.cfg.cascade_path, self.cfg.known_faces_dir,
                        self.cfg.face_threshold)
                if time.monotonic() >= next_reload:
                    self.recognizer.reload_if_changed()
                    next_reload = time.monotonic() + RELOAD_EVERY_S
                self.error = ""
                seq, frame = self.camera.wait_frame(seq)
                if frame is None:
                    self.tracker.reset()
                    continue
                self.process(frame)
            except Exception as error:  # keep the robot drivable whatever happens here
                if str(error) != self.error:
                    print(f"[VISION] {error}")
                self.error = str(error)
                self._stop.wait(RELOAD_EVERY_S)

    def process(self, frame):
        results = self.recognizer.analyse(frame)
        self._boxes = [(name, box) for name, _, _, box in results]
        self._boxes_at = time.monotonic()
        unknown = [(distance, face) for name, distance, face, _ in results if not name]
        if self.tracker.update(bool(unknown)):
            distance, face = min(
                unknown, key=lambda u: float("inf") if u[0] is None else u[0])
            self._record(face, distance)

    def _record(self, face, distance):
        now = datetime.now()
        event_id = f"UNKNOWN-{now:%Y%m%d-%H%M%S}-{uuid.uuid4().hex[:8].upper()}"
        photo = self.cfg.unknown_faces_dir / f"{event_id}.jpg"
        if not cv2.imwrite(str(photo), face):
            print("[EVENT] Could not save the photograph.")
            return
        log = self.cfg.log_dir / "unknown_events.csv"
        new = not log.exists()
        with open(log, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if new:
                writer.writerow(["Event ID", "Date", "Time", "Photograph", "Distance"])
            writer.writerow([event_id, f"{now:%Y-%m-%d}", f"{now:%H:%M:%S}", photo.name,
                             "n/a" if distance is None else f"{distance:.2f}"])
        print(f"[EVENT] {event_id} recorded.")
        for old in sorted(self.cfg.unknown_faces_dir.glob("UNKNOWN-*.jpg"))[:-MAX_PHOTOS]:
            old.unlink(missing_ok=True)
        self.notifier.alert(event_id, photo)
