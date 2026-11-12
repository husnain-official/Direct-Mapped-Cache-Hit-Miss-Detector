# Direct-Mapped Cache (TTL / Logisim)

A gate-level implementation of a small **direct-mapped cache** built entirely with classic TTL chips, simulated in Logisim-evolution.

This project was developed as part of a **Digital Logic Design (DLD)** course.  

The design models the **tag array + valid bits** of an 8-line direct-mapped cache, including the write path, read path, hit/miss detection, and basic control logic.

---

## Circuit Overview

![Full Circuit Diagram](circuit.svg)

The diagram above shows the complete working core of the cache.  
Major functional blocks are arranged as follows:

- **Left side** – Address input (DIP switches), 74LS138 decoder, and control buttons (Test / Load / Reset)
- **Center** – Eight 74LS175 tag registers + four 74LS74 dual flip-flops (valid bits)
- **Right side** – Five 74LS151 multiplexers (tag + valid selection) and the 74LS85 comparator
- **Top / Control area** – HIT and MISS LEDs with TEST gating logic

---

## Features

- 8 cache lines
- 4-bit tag + 1 valid bit per line
- 3-bit index (A3–A1)
- Shared tag bus write using a 3-to-8 decoder
- Read multiplexing of tag and valid bits
- 4-bit tag comparator (74LS85)
- HIT / MISS generation with TEST button gating
- Manual LOAD and RESET controls

---

## How to Open

1. Clone or download this repository
2. Open `v1.circ` (or the latest `.circ` file) with **Logisim-evolution** (v5.0+ recommended)
3. The TTL library is required (included by default in recent Logisim-evolution releases)

---

## Controls

| Control       | Function                                                      |
|---------------|---------------------------------------------------------------|
| DIP switches  | Address bits A7–A0                                            |
| **Load**      | Writes the current tag and sets the valid bit of the selected line |
| **Test**      | Evaluates the current address and lights the HIT / MISS LEDs  |
| **Reset**     | Clears all valid bits                                         |

### Typical usage sequence

1. Set an address on the DIP switches  
2. Press **Load** to store the tag and mark the line as valid  
3. Change the address (or keep the same one)  
4. Press **Test** to check for a hit or miss  

---

## Address Format

```
A7 A6 A5 A4  |  A3 A2 A1  |  A0
─────────────┼────────────┼────
   Tag (4)   | Index (3)  | unused
```

- **Tag** (A7–A4) is written into the selected 74LS175  
- **Index** (A3–A1) selects one of the eight lines through the 74LS138  
- **A0** is currently unused  

---

## Architecture

```
DIP Switches (A7–A0)
        │
        ├── Tag (A7–A4) ──────────────► shared TAG bus → 8 × 74LS175
        │
        └── Index (A3–A1) ──► 74LS138 ──► clocks for tag + valid
                                      │
                                      └── 4 × 74LS74 (valid bits)

Read path:
  8 tag outputs + 8 valid bits
        │
        ▼
  5 × 74LS151 muxes (selected by the same index)
        │
        ▼
  74LS85 comparator + HIT/MISS logic (gated by TEST)
```

---

## Chip List

| Chip      | Qty | Function                              |
|-----------|-----|---------------------------------------|
| 74LS138   | 1   | 3-to-8 line decoder (write select)    |
| 74LS175   | 8   | 4-bit tag registers                   |
| 74LS74    | 4   | Valid-bit flip-flops (8 total)        |
| 74LS151   | 5   | 8-to-1 multiplexers (4 tag + 1 valid) |
| 74LS85    | 1   | 4-bit magnitude comparator            |
| Gates     | –   | HIT/MISS generation + TEST gating     |

---

## Current Status

- Core functionality complete and tested  
- HIT and MISS LEDs work correctly  
- Write path (Load) and Reset path are functional  
- Counters and 7-segment displays are **not yet implemented**

---

## Possible Future Improvements

- Add hit/miss counters (74LS192) + 7-segment displays  
- Proper hardware debouncing for the push-buttons  
- Simple data array (currently tag-only design)  
- Support for block offset / multi-word lines  
- FPGA implementation of the same architecture  

---

## Author & Course

- **Course**: Digital Logic Design (DLD)  
- **Author**: Sole author of this circuit (up to the current version)  
- This repository is published for educational and portfolio purposes.

---

## License

This project is released for educational use.  
You are free to fork, study, and modify it.  
