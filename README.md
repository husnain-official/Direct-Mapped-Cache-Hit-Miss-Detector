# Direct-Mapped Cache Hit/Miss Detector (74-series TTL / Logisim-evolution)

A gate-level model of a **direct-mapped cache tag store and hit/miss detector**, built entirely from classic 74-series logic ICs and simulated in Logisim-evolution. No microcontroller and no programmable logic is used.

You enter an 8-bit address on a bank of switches. The circuit looks up the indexed cache line, compares its stored tag with the tag of the address, and lights a **HIT** or **MISS** LED. Pressing **LOAD** after a miss fills the line with the new tag (evicting the old one). Two counters with seven-segment displays keep a running tally of hits and misses.

Developed as the semester project for **CS221 Digital Logic Design** (Fall 2026), GIK Institute of Engineering Sciences and Technology.

---

## Circuit Overview

![Full Circuit Diagram](circuit.svg)

The diagram shows the complete circuit as simulated in Logisim-evolution v5.0.0. Zoom in on the SVG to read the pin labels.

| Block | ICs | Role |
|-------|-----|------|
| Index decoder | U13 · 74LS138 | Turns the index into one active-low write clock, enabled by LOAD |
| Cache lines | U1–U8 · 74LS175, U9–U12 · 74LS74 | Eight 4-bit tag registers and eight valid bits |
| Read multiplexers | U14–U18 · 74LS151 | Select the indexed line's tag bits (4 chips) and valid bit (1 chip) |
| Comparator | U19 · 74LS85 | Compares the stored tag with the switch tag (only A = B is used) |
| Hit/miss gates | U20 · 74LS08, U21 · 74LS04 | HIT = equal AND valid, MISS = NOT HIT, both gated by TEST |
| Counters | U22, U23 · 74LS192 | One BCD digit each for hits and misses |
| Displays | U24, U25 · 7447, DS1, DS2 | BCD to seven-segment decoding and display |
| Debounce (hardware only) | U26 · 74LS14 | Schmitt-trigger inverters for the push-buttons |

---

## Features

- 8 direct-mapped cache lines, 2-byte blocks (tag directory only)
- 4-bit tag and 1 valid bit per line
- 3-bit index (A3–A1) and shared tag bus (A7–A4)
- Write select with a 3-to-8 decoder; one line is clocked per LOAD
- Read multiplexing of tag and valid bits with five 8-to-1 multiplexers
- 4-bit magnitude comparator (74LS85) used as an equality check
- HIT / MISS LEDs, active only while TEST is held
- **Hit and miss counters (74LS192) with seven-segment displays (0–9, wrap 9 → 0)**
- Manual control with TEST, LOAD and RESET buttons; no clock
- RESET clears all valid bits and both counters
- Hardware build adds debounced buttons and a power-on reset (Schmitt-trigger inverters, 74LS14)

---

## Address Format

```
A7 A6 A5 A4  |  A3 A2 A1  |  A0
─────────────┼────────────┼────
   Tag (4)   | Index (3)  | Offset (unused)
```

| Field | Bits | Role |
|-------|------|------|
| Tag | A7–A4 | Written into the selected 74LS175 and compared with the stored tag |
| Index | A3–A1 | Selects one of the 8 lines (decoder for writes, multiplexers for reads) |
| Offset | A0 | Would select a byte in the 2-byte block. Not connected, as no data array is stored |

---

## How It Works

**Lookup (TEST)**
1. The index drives the five multiplexers, which output the indexed line's tag (TS0–TS3) and valid bit (VS).
2. The 74LS85 compares TS0–TS3 with the switch tag A4–A7.
3. `HIT = (tags equal) AND VS`, `MISS = NOT HIT`.
4. While TEST is held, the matching LED lights, and the rising edge clocks the hit or miss counter by one.

**Fill / eviction (LOAD)**
1. The decoder output for the indexed line goes low while LOAD is held.
2. When LOAD is released, that output rises and clocks the line's 74LS175 (captures the tag) and its 74LS74 valid flip-flop (sets it to 1).
3. Any earlier tag in that line is overwritten. Only that line changes.

LOAD is not gated by MISS. Pressing it after a hit rewrites the identical tag, which is harmless.

**Reset (RESET)**
Clears all eight valid bits (through inverter U21B) and sets both counters to 0.

---

## Controls

| Control | Function |
|---------|----------|
| DIP switches | Address bits A0–A7 (top to bottom: A0, A1–A3 index, A4–A7 tag) |
| **Test** | Evaluates the current address; HIT or MISS LED lights while held and the matching counter increments |
| **Load** | Writes the switch tag into the indexed line and sets its valid bit (on release) |
| **Reset** | Empties the cache and zeroes both counters |

---

## How to Run

1. Clone or download this repository.
2. Install [Logisim-evolution](https://github.com/logisim-evolution/logisim-evolution) v5.0.0 or later (the TTL library is included).
3. Open `Circuit.circ`.
4. With the Poke tool, set the DIP switches, then **click and hold Reset once** to clear the cache.
5. Click and hold **Test** to look up the address. After a miss, click **Load**, then **Test** again.

### Demo sequence

Addresses A (`0x3A`) and B (`0xCA`) share index `101` (line 5) but have different tags, so they conflict. Switches are shown as `A7–A4 | A3–A1 | A0`.

| Step | Action | Switches | Result | Hits | Misses |
|------|--------|----------|--------|------|--------|
| 0 | Reset | n/a | Cache empty | 0 | 0 |
| 1 | Set A, Test | `0011 \| 101 \| 0` | MISS (line 5 empty) | 0 | 1 |
| 2 | Load | `0011 \| 101 \| 0` | Line 5 holds `0011` | 0 | 1 |
| 3 | Test | `0011 \| 101 \| 0` | HIT | 1 | 1 |
| 4 | Set B, Test | `1100 \| 101 \| 0` | MISS (`1100` ≠ `0011`) | 1 | 2 |
| 5 | Load | `1100 \| 101 \| 0` | Line 5 holds `1100`; A evicted | 1 | 2 |
| 6 | Test | `1100 \| 101 \| 0` | HIT | 2 | 2 |
| 7 | Set A, Test | `0011 \| 101 \| 0` | MISS (conflict miss) | 2 | 3 |

Expected end state: **2 hits, 3 misses**.

---

## Chip List

26 ICs of 10 types.

| Ref. | Chip | Qty | Function |
|------|------|-----|----------|
| U1–U8 | 74LS175 | 8 | 4-bit tag registers |
| U9–U12 | 74LS74 | 4 | Valid-bit flip-flops (8 total) |
| U13 | 74LS138 | 1 | 3-to-8 decoder (write select) |
| U14–U18 | 74LS151 | 5 | 8-to-1 multiplexers (4 tag + 1 valid) |
| U19 | 74LS85 | 1 | 4-bit magnitude comparator |
| U20 | 74LS08 | 1 | AND gates: EQ·VS, HIT·TEST, MISS·TEST (1 spare) |
| U21 | 74LS04 | 1 | Inverters: MISS = NOT HIT, /RESET = NOT RESET |
| U22, U23 | 74LS192 | 2 | Hit and miss counters (BCD) |
| U24, U25 | 7447 / 74LS47 | 2 | BCD to seven-segment decoders |
| U26 | 74LS14 | 1 | Button debounce (hardware build only) |

Other parts for a physical build: 8-way DIP switch, 3 push-buttons, 2 LEDs (HIT green, MISS red), 2 common-anode seven-segment displays, 330 Ω / 1 kΩ / 10 kΩ resistors, 0.1 µF decoupling capacitors (one per IC), 1 µF and 10 µF debounce capacitors, breadboards and a regulated 5 V supply. See the project proposal for the full list.

---

## Repository Files

| File | Description |
|------|-------------|
| `Circuit.circ` | Logisim-evolution project (saved with v5.0.0) containing the complete circuit |
| `circuit.svg` | Vector export of the complete circuit |
| `logic.py` | Python file containing the logic of the design |
| `README.md` | This file |

---

## Verification Objectives

| ID | Objective |
|----|-----------|
| O1 | HIT only when the line is valid and the stored tag equals the switch tag |
| O2 | A LOAD with a different tag at the same index replaces the old tag |
| O3 | Loading one line leaves the other seven unchanged |
| O4 | Each TEST press adds exactly one to the hit or miss counter |
| O5 | RESET returns the circuit to an empty cache with both counters at 0 |
| O6 | Stable operation on the breadboard (decoupling, debounced buttons) |

---

## Limitations

- Only the tag directory is built. No data is stored, so offset bit A0 is unused.
- LOAD is pressed manually; there is no main memory or automatic fill.
- Direct-mapped, so no replacement policy is needed or implemented.
- Each counter is a single digit and wraps from 9 to 0.
- No system clock; the circuit is driven entirely by button presses.
- In Logisim the buttons are ideal, so the debounce circuit (U26) is part of the hardware design only.

---

## Possible Extensions

- Automatic miss-penalty controller (small state machine) that fills the line after a fixed delay
- Address sequencer (counter or ROM) that replays a fixed access pattern
- Small data array so the cache returns data on a hit (uses the offset bit)
- FPGA implementation of the same architecture

---

## Author & Course

- **Author**: Husnain Afzal (Reg. No. 2025546)
- **Course**: CS221 Digital Logic Design, Fall 2026
- **Instructor**: Ahsan Shah, Lecturer, FCSE
- **Institute**: GIK Institute of Engineering Sciences and Technology, Faculty of Computer Science and Engineering

---

## License

This project is released for educational use. You are free to fork, study, and modify it.
