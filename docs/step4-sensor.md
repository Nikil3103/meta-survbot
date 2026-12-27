# Step 4: obstacle sensor (HC-SR04)

| HC-SR04 | Connect to |
|---------|------------|
| VCC | 5 V, header pin 2 |
| GND | GND |
| TRIG | GPIO24, header pin 18 |
| ECHO | through a divider to GPIO25, header pin 22 |

**The ECHO pin outputs 5 V and the Pi accepts only 3.3 V.** Wire it like this:

    ECHO ---[ 1 kOhm ]---+--- GPIO25
                         |
                      [ 2 kOhm ]
                         |
                        GND

Then open Settings, tick **Block forward when the sensor is offline** again and
set the stop distance. The hardware row shows the distance. Put your hand in front:
**Obstacle sensor** shows "Blocked" and forward stops. Backward and turning still work.

This is a helper, not a guarantee. The sensor can miss soft, thin or angled objects,
so keep the speed low near people.
