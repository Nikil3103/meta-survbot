# Step 1: camera, faces and email

Connect a USB camera and boot.

1. Dashboard: **Camera** and **Face recognition** turn green.
2. Settings: enter the sender Gmail, its app password and the receiver. Save.
3. Settings: upload one or more clear photos of each known person.
4. Show an unknown face. **Unknown person** shows "Detected" and an email arrives.

Motor, servo and sensor rows do not matter yet. Forward shows as blocked because
there is no sensor.

Logs: `journalctl -u survbot -f`. Camera list: `v4l2-ctl --list-devices`.
