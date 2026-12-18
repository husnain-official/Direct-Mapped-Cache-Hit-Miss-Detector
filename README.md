# Direct-Mapped Cache Hit/Miss Detector (74-series TTL / Logisim-evolution)

A gate-level model and physical implementation of a **direct-mapped cache tag store and hit/miss detector**, built entirely from classic 74LS-series logic ICs and verified in Logisim-evolution v5.0.0. No microcontroller and no programmable logic is used.

An 8-bit address entered on DIP switches is split into a 4-bit tag (`A7–A4`), a 3-bit index (`A3–A1`), and an unused offset bit (`A0`). Momentary push-buttons drive **TEST** (lookup), **LOAD** (fill/eviction), and **RESET**, with **HIT** and **MISS** counts displayed on two single-digit seven-segment displays and internal state exposed on 14 indicator LEDs.

Developed as the semester project for **CS221 Digital Logic Design** (Fall 2026), GIK Institute of Engineering Sciences and Technology.

---

## Documentation & Deliverables

For full design details, datasheets, and deliverables, see `docs/`:

- **Final Report :** [`docs/CS221_DLD_Project_Report.pdf`](docs/CS221_DLD_Project_Report.pdf) 
- **Project Proposal:** [`docs/CS221_DLD_Project_Proposal_Direct_Mapped_Cache.pdf`](docs/CS221_DLD_Project_Proposal_Direct_Mapped_Cache.pdf)
- **Shopping List:** [`docs/CS221_Project_Shopping_List.pdf`](docs/CS221_Project_Shopping_List.pdf)
- **Course Guidelines & Template:** [`docs/Guidelines/`](docs/Guidelines/)

---

## Circuit Overview

![Full Circuit Diagram](assets/circuit.svg)

<details>
<summary>Internal / hierarchy schematic export (<code>assets/circuit_internal.svg</code>)</summary>

![Internal Circuit Diagram](assets/circuit_internal.svg)

</details>

The diagram shows the complete circuit as simulated in Logisim-evolution v5.0.0. Zoom in on the SVG to read pin labels.

| Block | ICs | Role |
|-------|-----|------|
| Index decoder | U13 · 74LS138 | Turns the index into one active-low write clock, enabled by LOAD |
| Cache lines | U1–U8 · 74LS175, U9–U12 · 74LS74 | Eight 4-bit tag registers and eight valid bits |
| Read multiplexers | U14–U18 · 74LS151 | Select the indexed line's tag bits (4 chips) and valid bit (1 chip) |
| Comparator | U19 · 74LS85 | Compares the stored tag with the switch tag (only A = B is used) |
| Hit/miss gates | U20 · 74LS08, U21 · 74LS04 | HIT = equal AND valid, MISS = NOT HIT, both gated by TEST |
| Counters | U22, U23 · 74LS192 | One BCD digit each for hits and misses (0–9, wrap 9 → 0) |
| Displays | U24, U25 · 7448 (hardware) / 7447 (sim), DS1, DS2 | BCD to seven-segment decoding for common-cathode displays |
| Debounce (hardware only) | U26 · 74LS14 | Schmitt-trigger inverters for LOAD and RESET buttons |

---

## Hardware Implementation

The physical prototype was built across **seven breadboards** mounted on a clipboard using 26 ICs (10 types), 14 indicator LEDs, and two common-cathode seven-segment displays powered from a 5 V supply.

![Hardware prototype on seven breadboards](Assets\Physical-Implementation-Images\overview.jpg)

![Counter board with HIT and MISS seven-segment displays](Assets\Physical-Implementation-Images\counter-board.jpg)

> Replace `overview.jpg` and `counter-board.jpg` with your exact compressed filenames in `assets/physical-implementation/` (11 images total).

### Indicator LEDs (Hardware)

| Indicator | Qty | Signal Shown |
|-----------|-----|--------------|
| Valid-bit LEDs | 8 | `V0–V7`: lit when the corresponding cache line is valid |
| `EQ` LED | 1 | Comparator `A = B` (stored tag matches switch tag) |
| `VS` LED | 1 | Selected line's valid bit from the multiplexer |
| Selected-tag LEDs | 4 | `TS0–TS3`: 4 tag bits stored in the indexed line |

---

## Features

- 8 direct-mapped cache lines, 2-byte blocks (tag directory only)
- 4-bit tag and 1 valid bit per line
- 3-bit index (`A3–A1`) and shared tag bus (`A7–A4`)
- Write select with a 3-to-8 decoder; one line is clocked per LOAD
- Read multiplexing of tag and valid bits with five 8-to-1 multiplexers
- 4-bit magnitude comparator (`74LS85`) used as an equality check
- **Hit and miss counters (`74LS192`) with seven-segment displays (`0–9`, wrap `9 → 0`)**
- Manual control with TEST, LOAD, and RESET buttons; no system clock
- RESET clears all valid bits and both counters
- Hardware build adds debounced LOAD/RESET buttons and power-on reset (`74LS14`)

---

## Address Format

```text
A7 A6 A5 A4  |  A3 A2 A1  |  A0
─────────────┼────────────┼────
   Tag (4)   | Index (3)  | Offset (unused)
```

| Field  | Bits    | Role |
| ------ | ------- | ---- |
| Tag    | `A7–A4` | Written into the selected 74LS175 and compared with the stored tag |
| Index  | `A3–A1` | Selects one of the 8 lines (decoder for writes, multiplexers for reads) |
| Offset | `A0`    | Byte offset in a 2-byte block; not connected because no data array is stored |

## How It Works

### Lookup (TEST)

1. The index drives the five multiplexers, which output the indexed line's tag (`TS0–TS3`) and valid bit (`VS`).
2. The 74LS85 compares `TS0–TS3` with the switch tag `A4–A7`.
3. `HIT = (tags equal) AND VS`, `MISS = NOT HIT`.
4. While TEST is held, the result gates the counter clock inputs so the matching counter increments by one.

### Fill / eviction (LOAD)

1. The decoder output for the indexed line goes low while LOAD is held.
2. When LOAD is released, that output rises and clocks the line's 74LS175 (captures the tag) and its 74LS74 valid flip-flop (sets it to 1).
3. Any earlier tag in that line is overwritten; the other seven lines are unchanged.

### Reset (RESET)

Clears all eight valid bits (through an inverter) and sets both counters to 0; the RC network also provides power-on reset in hardware.

## Controls

| Control      | Function |
| ------------ | -------- |
| DIP switches | Address bits `A7–A0` (`A7–A4` tag, `A3–A1` index, `A0` unused) |
| Test         | Evaluates the current address and increments HIT or MISS |
| Load         | Writes the switch tag into the indexed line and sets its valid bit (on release) |
| Reset        | Empties the cache and zeroes both counters |

## How to Run

### Logisim-evolution Simulation

1. Clone or download this repository.
2. Install Logisim-evolution v5.0.0 or later.
3. Open `Circuit.circ`.
4. Use the Poke tool to set switches, trigger Reset, then run Test / Load sequences.

### Python Behavioral Model

```shell
python logic.py
```

Use the interactive menu to run TEST, LOAD, RESET, STATE, or DEMO (replays the report sequence below).

## Demo Sequence

Addresses A (`0x3A`) and B (`0xCA`) share index `101` (line 5) but have different tags, producing a conflict miss. Switches are shown as `A7–A4 | A3–A1 | A0`.

| Step | Action      | Switches           | Result                         | Hits | Misses |
| ---- | ----------- | ------------------ | ------------------------------ | ---- | ------ |
| 0    | Reset       | n/a                | Cache empty                    | 0    | 0      |
| 1    | Set A, Test | `0011 \| 101 \| 0` | MISS (line 5 empty)            | 0    | 1      |
| 2    | Load        | `0011 \| 101 \| 0` | Line 5 holds `0011`            | 0    | 1      |
| 3    | Test        | `0011 \| 101 \| 0` | HIT                            | 1    | 1      |
| 4    | Set B, Test | `1100 \| 101 \| 0` | MISS (`1100 ≠ 0011`)           | 1    | 2      |
| 5    | Load        | `1100 \| 101 \| 0` | Line 5 holds `1100`; A evicted | 1    | 2      |
| 6    | Test        | `1100 \| 101 \| 0` | HIT                            | 2    | 2      |
| 7    | Set A, Test | `0011 \| 101 \| 0` | MISS (conflict miss)           | 2    | 3      |

Expected end state: 2 hits, 3 misses.

## Chip List

26 ICs of 10 types.

| Ref.     | Chip    | Qty | Function |
| -------- | ------- | --- | -------- |
| U1–U8    | 74LS175 | 8   | 4-bit tag registers |
| U9–U12  | 74LS74  | 4   | Valid-bit flip-flops (8 total) |
| U13      | 74LS138 | 1   | 3-to-8 decoder (write select) |
| U14–U18  | 74LS151 | 5   | 8-to-1 multiplexers (4 tag + 1 valid) |
| U19      | 74LS85  | 1   | 4-bit magnitude comparator |
| U20      | 74LS08  | 1   | AND gates: `EQ·VS`, `HIT·TEST`, `MISS·TEST` (1 spare) |
| U21      | 74LS04  | 1   | Inverters: `MISS = NOT HIT`, reset inversion |
| U22, U23 | 74LS192 | 2   | Hit and miss decade counters (0–9) |
| U24, U25 | 7448    | 2   | BCD to seven-segment decoders (common-cathode hardware) |
| U26      | 74LS14  | 1   | Schmitt-trigger debounce for LOAD and RESET |

Hardware build deviations from initial proposal: common-cathode displays with 7448 decoders (no 330 Ω common-anode resistors) and no 0.1 µF decoupling capacitors fitted on the 26 ICs. See `docs/CS221_Project_Shopping_List.pdf` for parts.

## Repository Files

| File / Folder                     | Description |
| --------------------------------- | ----------- |
| `Circuit.circ`                    | Logisim-evolution v5.0.0 project containing the complete circuit |
| `logic.py`                        | Behavioral Python reference model for cache lookups, loads, and demo replay |
| `assets/circuit.svg`              | Vector export of the complete Logisim circuit |
| `assets/circuit_internal.svg`     | Internal / hierarchy SVG export |
| `assets/physical-implementation/` | Compressed breadboard and display photos (11 images) |
| `docs/`                           | Reports (PDF & DOCX), proposal, shopping list, and Guidelines/ |
| `README.md`                       | Project overview and quick reference |

## Verification Objectives

| ID | Objective | Status |
| -- | --------- | ------ |
| O1 | HIT only when the line is valid and the stored tag equals the switch tag | Met |
| O2 | A LOAD with a different tag at the same index replaces the old tag | Met |
| O3 | Loading one line leaves the other seven unchanged | Met |
| O4 | Each TEST press adds exactly one to the hit or miss counter | Met |
| O5 | RESET returns the circuit to an empty cache with both counters at 0 | Met |
| O6 | Stable, repeatable operation on the breadboards | Met (without decoupling caps; see Limitations) |

## Limitations

- Tag directory only: no data array, so offset bit `A0` is unused.
- Manual LOAD: no main memory or automatic miss fill.
- Single-digit counters (0–9 wrap) and no dedicated HIT/MISS LEDs on the physical build.
- No debounce network on the TEST button.
- No 0.1 µF decoupling capacitors across the 26 ICs on the breadboards.

## Possible Extensions

- Add 0.1 µF decoupling capacitors on every IC and debounce on TEST
- Automatic miss-penalty controller / address sequencer
- Small data array to return data on a hit
- PCB or FPGA implementation

## Author & Course

- Author: Husnain Afzal 
- Course: CS221 Digital Logic Design, Fall 2026
- Instructor: Ahsan Shah, Lecturer, FCSE
- Institute: GIK Institute of Engineering Sciences and Technology, Faculty of Computer Science and Engineering

## License

This project is released for educational use. You are free to fork, study, and modify it.
