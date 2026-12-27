"""Add, list and delete photos of known people."""

import re

import cv2
import numpy as np

from ..recognizer import IMAGE_TYPES, person_name


def list_faces(folder):
    return [{"file": p.name, "name": person_name(p.stem)}
            for p in sorted(folder.iterdir()) if p.suffix.lower() in IMAGE_TYPES]


def add_face(folder, recognizer, name, data):
    name = " ".join(name.split())
    if not re.fullmatch(r"[A-Za-z][A-Za-z ]{0,39}", name):
        raise ValueError("Name: letters and spaces only, up to 40 characters.")
    image = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR) if data else None
    if image is None:
        raise ValueError("The file is not a readable JPG, PNG or BMP image.")
    # shrink large phone photos so that training stays fast
    scale = 800 / max(image.shape[:2])
    if scale < 1:
        image = cv2.resize(image, None, fx=scale, fy=scale)
    if recognizer and not recognizer.has_face(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)):
        raise ValueError("No face found in this photo.")
    stem = name.lower().replace(" ", "_")
    number = 1
    while (folder / f"{stem}_{number}.jpg").exists():
        number += 1
    path = folder / f"{stem}_{number}.jpg"
    if not cv2.imwrite(str(path), image):
        raise ValueError("Could not save the photo.")
    return path.name


def delete_face(folder, filename):
    for p in folder.iterdir():      # only names that really are in the folder
        if p.name == filename and p.suffix.lower() in IMAGE_TYPES:
            p.unlink()
            return
    raise ValueError("No such photo.")
