"""Settings changed from the web page, stored in settings.json."""

import hashlib
import hmac
import json
import os
import secrets
import threading

DEFAULTS = {
    "username": "admin",
    "password_salt": "",
    "password_hash": "",
    "sender_email": "",
    "email_password": "",
    "receiver_email": "",
    "require_sensor": True,
    "stop_distance_cm": 25,
}


def _hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 100_000).hex()


class Settings:
    def __init__(self, path):
        self.path = path
        self._lock = threading.Lock()
        self._data = dict(DEFAULTS)
        try:
            self._data.update(json.loads(path.read_text()))
        except FileNotFoundError:
            pass
        except (OSError, ValueError, TypeError) as error:
            print(f"[SETTINGS] Cannot read {path}, using defaults: {error}")
        if not self._data["password_hash"]:
            self._set_password("admin")

    def get(self, key):
        with self._lock:
            return self._data[key]

    def update(self, **values):
        with self._lock:
            self._data.update(values)
            self._save()

    def _set_password(self, password):
        self._data["password_salt"] = secrets.token_hex(16)
        self._data["password_hash"] = _hash(password, self._data["password_salt"])

    def change_login(self, username, password):
        with self._lock:
            self._data["username"] = username
            self._set_password(password)
            self._save()

    def check_login(self, username, password):
        with self._lock:
            user_ok = hmac.compare_digest(username.encode(), self._data["username"].encode())
            hash_ok = hmac.compare_digest(
                _hash(password, self._data["password_salt"]), self._data["password_hash"])
        return user_ok and hash_ok

    def is_default_login(self):
        return self.check_login("admin", "admin")

    def _save(self):
        temp = self.path.with_suffix(".tmp")
        fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            json.dump(self._data, f, indent=2)
        os.replace(temp, self.path)
