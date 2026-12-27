"""Email alerts through Gmail, sent in the background with a cooldown."""

import smtplib
import threading
import time
from email.message import EmailMessage


class EmailNotifier:
    def __init__(self, settings, cooldown_s):
        self.settings = settings
        self.cooldown_s = cooldown_s
        self.state, self.detail = "idle", "Idle"
        self._last = None
        self._thread = None

    def _account(self):
        sender, password, receiver = (self.settings.get(k) for k in
                                      ("sender_email", "email_password", "receiver_email"))
        if "@" in sender and "@" in receiver and password:
            return sender, password, receiver
        return None

    def status(self):
        if self._account() is None:
            return "off", "Not configured"
        return self.state, self.detail

    def alert(self, event_id, photo):
        """Start sending an alert. Return False if it was skipped."""
        account = self._account()
        if account is None:
            return False
        now = time.monotonic()
        if self._last is not None and now - self._last < self.cooldown_s:
            print("[EMAIL] Skipped: cooldown.")
            return False
        if self._thread is not None and self._thread.is_alive():
            print("[EMAIL] Skipped: previous email still sending.")
            return False
        self._last = now
        self.state, self.detail = "busy", "Sending"
        self._thread = threading.Thread(
            target=self._send, args=(account, event_id, photo), daemon=True)
        self._thread.start()
        return True

    def wait(self, timeout=5):
        if self._thread is not None:
            self._thread.join(timeout)

    def _send(self, account, event_id, photo):
        sender, password, receiver = account
        try:
            msg = EmailMessage()
            msg["Subject"] = "Unknown Person Detected"
            msg["From"] = sender
            msg["To"] = receiver
            msg.set_content(f"An unknown person was detected.\n\nEvent ID: {event_id}\n")
            msg.add_attachment(photo.read_bytes(), maintype="image",
                               subtype="jpeg", filename=photo.name)
            with smtplib.SMTP("smtp.gmail.com", 587, timeout=15) as smtp:
                smtp.starttls()
                smtp.login(sender, password)
                smtp.send_message(msg)
            self.state, self.detail = "ok", "Sent"
            print(f"[EMAIL] Sent {event_id}.")
        except Exception as error:  # an email problem must not stop the robot
            self.state, self.detail = "error", "Failed (see log)"
            print(f"[EMAIL] Failed for {event_id}: {error}")
