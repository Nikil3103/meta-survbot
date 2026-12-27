"""Haar cascade face detection + LBPH face recognition."""

import re
import threading

import cv2
import numpy as np

FACE_SIZE = (200, 200)
DETECTION_SCALE = 0.5
IMAGE_TYPES = {".jpg", ".jpeg", ".png", ".bmp"}


def person_name(stem):
    """john_1 -> John, mary_jane_2 -> Mary Jane, mary_jane -> Mary Jane."""
    return re.sub(r"_\d+$", "", stem).replace("_", " ").strip().title()


def _prepare(face):
    return cv2.equalizeHist(cv2.resize(face, FACE_SIZE))


class FaceRecognizer:
    def __init__(self, cascade_path, known_dir, threshold):
        if not cascade_path.is_file():
            raise RuntimeError(f"Haar cascade file is missing: {cascade_path}")
        self.detector = cv2.CascadeClassifier(str(cascade_path))
        self._lock = threading.Lock()   # the detector is not thread safe
        if self.detector.empty():
            raise RuntimeError(f"Cannot load Haar cascade: {cascade_path}")
        if not hasattr(cv2, "face"):
            raise RuntimeError("cv2.face missing: OpenCV needs the contrib modules.")
        self.known_dir = known_dir
        self.threshold = threshold
        self._model = None
        self._names = []
        self._signature = None

    def detect(self, gray, scale_factor=1.1):
        """Face boxes. Used by both the camera thread and web uploads."""
        with self._lock:
            return self.detector.detectMultiScale(
                gray, scaleFactor=scale_factor, minNeighbors=5, minSize=(30, 30))

    def has_face(self, gray):
        return len(self.detect(gray)) > 0

    def _images(self):
        return sorted(p for p in self.known_dir.iterdir()
                      if p.is_file() and p.suffix.lower() in IMAGE_TYPES)

    def reload_if_changed(self):
        """Retrain when photos are added, replaced or removed."""
        files = self._images()
        signature = [(p.name, p.stat().st_mtime_ns, p.stat().st_size) for p in files]
        if signature != self._signature:
            self._signature = signature
            self._train(files)

    def _train(self, files):
        faces, labels, names = [], [], []
        for path in files:
            gray = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
            found = () if gray is None else self.detect(gray)
            name = person_name(path.stem)
            if len(found) == 0 or not name:
                print(f"[TRAINING] Skipped {path.name}: no usable face.")
                continue
            x, y, w, h = max(found, key=lambda f: f[2] * f[3])
            if name not in names:
                names.append(name)
            faces.append(_prepare(gray[y:y + h, x:x + w]))
            labels.append(names.index(name))

        self._names = names
        if faces:
            self._model = cv2.face.LBPHFaceRecognizer_create(1, 8, 8, 8)
            self._model.train(faces, np.array(labels, dtype=np.int32))
            print(f"[TRAINING] {len(faces)} photos, people: {', '.join(names)}")
        else:
            self._model = None
            print("[TRAINING] No known faces. Everyone is treated as unknown.")

    def analyse(self, frame):
        """Return a list of (name or None, distance or None, face image, box)."""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        small = cv2.resize(gray, None, fx=DETECTION_SCALE, fy=DETECTION_SCALE)
        results = []
        for box in self.detect(small, 1.2):
            x, y, w, h = (int(v / DETECTION_SCALE) for v in box)
            face = gray[y:y + h, x:x + w]
            name, distance = None, None
            if self._model is not None:
                label, distance = self._model.predict(_prepare(face))
                # LBPH returns a distance: lower means a closer match
                if distance <= self.threshold:
                    name = self._names[label]
            results.append((name, distance, face.copy(), (x, y, w, h)))
        return results
