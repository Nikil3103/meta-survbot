# Step 2: camera servo (SG90)

| Servo wire | Connect to |
|------------|------------|
| Signal (orange) | GPIO19, header pin 35 |
| Power (red) | separate 5 V supply |
| Ground (brown) | supply ground **and** a Pi ground |

Power off before wiring. Then press **Test servo**: it turns left, right and back
to centre. If left and right are swapped, swap `SERVO_LEFT` and `SERVO_RIGHT` in
`/etc/survbot/survbot.env`.
