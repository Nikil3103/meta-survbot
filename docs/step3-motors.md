# Step 3: motors and speed (L298N)

| L298N | GPIO (BCM) | Header pin |
|-------|------------|------------|
| IN1 | 17 | 11 |
| IN2 | 27 | 13 |
| IN3 | 22 | 15 |
| IN4 | 23 | 16 |
| ENA and ENB (jumpers removed) | 18 (one wire to both) | 12 |
| GND | GND | 6 |

Left motors on OUT1/OUT2, right motors on OUT3/OUT4. Power the motors from their
own battery and share its ground with the Pi.

1. Until the sensor is fitted, open Settings and clear **Block forward when the
   sensor is offline**. Without this the robot will not go forward.
2. Lift the wheels and press **Test motors**: left turn, right turn, forward, back.
3. If one side runs backwards, swap that motor's two output wires.

The speed slider sets the PWM duty cycle. Motors often do not start below about
30 to 40 percent.
