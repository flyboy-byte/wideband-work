# First power without a bench supply (round 8 OR4)

Written 2026-12-24. Not yet run: no board exists. The current limit is a resistor in the supply lead, so it needs no
bench supply, and the voltage across it reads the current without breaking the circuit.

## Parts

| Part | Note |
| --- | --- |
| Regulated 12 V DC adapter, 1 A or more | Meter it unloaded first: 11.5-13.0 V, and check which lead is positive |
| 2 x 100 ohm resistor, 5 W or more | One in series, then both in parallel for 50 ohm |
| 1 x 10 ohm resistor, 3 W or more | First flash of the bare module only |

Not a car battery and not an adapter with only a fuse: neither limits the current to a chosen value.

## Why these values

With a resistor R from a 12 V source, a dead short draws 12 / R, and the most power any fault behind it can take is
12 x 12 / (4 x R).

| R | Dead-short current | Most power into a fault | Most heat in each 100 ohm |
| --- | --- | --- | --- |
| 100 ohm | 0.12 A | 0.36 W | 1.44 W |
| 50 ohm (two in parallel) | 0.24 A | 0.72 W | 1.44 W |

The current draws below are estimates from the netlist and part behaviour from memory (INFERRED). They are not
measured. The stop values are the limits to act on; a reading outside "expect" but under "stop" means find out why
before going on. If the two boards of a pair differ clearly, treat the odd one as faulty.

## Rules for every step

- LSU sensor, receiver and CAN bus unplugged. The heater cannot run through these resistors; don't try.
- Power off before plugging or unplugging the module.
- Adapter + -> resistor -> J3-6 (12V). Adapter - -> J3-1 (GND). Meter black lead on J3-7.
- Watch the resistor voltage for the first seconds. Over the stop value, or anything hot or smelling: power off.

## Step 0: unpowered resistance, each board

Module socket pin 1 (+5V) is the socket pin nearest J3, in the row on the J3-12 end (from the board file).

| Where to ground | Expect | Stop |
| --- | --- | --- |
| +5V (module socket pin 1), module unplugged | about 500-700 ohm: R1 220 + R2 470 sit across +5V | under 100 ohm |
| J3-6 (12V input) | climbs as capacitors charge, ends high | under 1 kohm once settled |
| J3-4 (after the input diode) | climbs, ends high | under 1 kohm once settled |
| VREF3 (U5 pin 2) | over 1 kohm | under 100 ohm |
| Module alone: +5V (its header pin 1) to pin 2 | record it; compare the two modules | under 100 ohm |

## Step 1: bare module, first flash (before its pins are fitted)

The module has to be powered to be flashed, and the clone's 3.3 V must not be wired to J2 pad 1 in this step.

1. ST-Link 5 V pin -> 10 ohm -> module header hole 1 (+5V). ST-Link GND -> header hole 2. Tack the two wires with the
   iron. (The clone having a 5 V pin is FROM MEMORY: check its label and meter it.)
2. Volts across the 10 ohm: expect 0.1-0.5 V; stop above 0.8 V (80 mA).
3. 3.3 V at J2 pad 1: 3.23-3.37 V.
4. Flash and verify (`wiring.md`, "SWD"). Remove the tacked wires, then fit the pins.

## Step 2: carrier alone, 100 ohm

| Read | Expect | Stop |
| --- | --- | --- |
| Across the resistor | 1.5-3.5 V (15-35 mA) | above 5 V |
| +5V (module socket pin 1) | 4.8-5.2 V | above 5.3 V |
| VREF3 (U5 pin 2) | 2.97-3.03 V | above 3.1 V |
| Op-amp supply (R9, the end that joins D5) | within 1 V of J3-4 | above 18.9 V |
| J3-5 (output) | under 0.1 V | |

J3-4 reads the adapter voltage minus the resistor drop minus about 0.4 V.

## Step 3: module plugged in, 50 ohm

| Read | Expect | Stop |
| --- | --- | --- |
| Across the resistors | 2-4 V (40-80 mA) | above 5 V (100 mA) |
| +5V (module socket pin 1) | 4.8-5.2 V | under 4.8 V: power off and find out why |

Then run A5 and A1 (`carrier.md`) on the same supply. The output's 5.0 V needs no more than this.

## After this

H6 (sensor connected) needs a supply that can feed the heater, up to about 2 A cold (FROM MEMORY): a 12 V adapter of
3 A or more, or the car, through the 5 A fuse in `wiring.md`. Do it only after steps 0-3 and A1 pass.
