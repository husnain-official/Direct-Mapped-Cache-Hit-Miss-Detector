"""Behavioral reference model for the Direct-Mapped Cache Hit/Miss Detector.

Matches the hardware specification in CS221 (DLD_Project_Report.docx):
- 8-bit address format: [A7..A4 = 4-bit tag] [A3..A1 = 3-bit index (0..7)] [A0 = offset, unused]
- 8 cache lines, each storing a 4-bit tag and a 1-bit valid flag
- Controls: TEST (lookup + increment HIT/MISS), LOAD (write tag & set valid),
  RESET (clear valid bits & counters), plus STATE inspection and DEMO replay
- Counters wrap modulo 10 to mirror the 74LS192 + 7448 single-digit displays
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class CacheLine:
    tag: int = 0
    valid: bool = False


@dataclass
class DirectMappedCacheDetector:
    num_lines: int = 8
    counter_modulus: int = 10
    lines: list[CacheLine] = field(init=False)
    hits: int = 0
    misses: int = 0

    def __post_init__(self) -> None:
        self.lines = [CacheLine() for _ in range(self.num_lines)]

    @staticmethod
    def parse_address(raw: str) -> tuple[int, int, int]:
        """Parse an 8-bit binary string (with optional spaces/underscores) or hex byte.

        Returns (tag, index, offset) where:
        - tag:    A7..A4 (0..15)
        - index:  A3..A1 (0..7)
        - offset: A0     (0..1, unused by hardware)
        """
        cleaned = raw.strip().replace("_", "").replace(" ", "")
        if cleaned.lower().startswith("0b"):
            bits = cleaned[2:]
            if len(bits) != 8 or any(ch not in "01" for ch in bits):
                raise ValueError("Binary address must be exactly 8 bits (e.g., 0b00111010).")
            value = int(bits, 2)
        elif cleaned.lower().startswith("0x"):
            value = int(cleaned[2:], 16)
            if not (0 <= value <= 0xFF):
                raise ValueError("Hex address must fit in 8 bits (0x00..0xFF).")
        elif len(cleaned) == 8 and all(ch in "01" for ch in cleaned):
            value = int(cleaned, 2)
        else:
            value = int(cleaned, 16)
            if not (0 <= value <= 0xFF):
                raise ValueError("Address must be an 8-bit binary or hex value.")

        tag = (value >> 4) & 0xF
        index = (value >> 1) & 0x7
        offset = value & 0x1
        return tag, index, offset

    def reset(self) -> None:
        """RESET: clear all valid bits and reset both HIT and MISS counters to 0."""
        for line in self.lines:
            line.tag = 0
            line.valid = False
        self.hits = 0
        self.misses = 0

    def load(self, tag: int, index: int) -> dict[str, int | bool | str]:
        """LOAD: write 4-bit tag into indexed line, set valid=1, and report eviction."""
        self._validate_tag_index(tag, index)
        line = self.lines[index]
        previous_tag = line.tag
        was_valid = line.valid
        evicted = was_valid and previous_tag != tag

        line.tag = tag
        line.valid = True

        return {
            "index": index,
            "tag": tag,
            "valid": line.valid,
            "was_valid": was_valid,
            "previous_tag": previous_tag,
            "evicted": evicted,
            "status": "EVICT+LOAD" if evicted else ("RELOAD" if was_valid else "LOAD"),
        }

    def test(self, tag: int, index: int) -> dict[str, int | bool | str]:
        """TEST: evaluate HIT = VS AND (TS == tag) and increment HIT or MISS counter."""
        self._validate_tag_index(tag, index)
        line = self.lines[index]
        vs = line.valid
        eq = line.tag == tag
        is_hit = vs and eq

        if is_hit:
            self.hits = (self.hits + 1) % self.counter_modulus
            reason = "HIT"
        else:
            self.misses = (self.misses + 1) % self.counter_modulus
            reason = "MISS: conflict miss" if vs else "MISS: invalid/empty line"

        return {
            "hit": is_hit,
            "vs": vs,
            "eq": eq,
            "stored_tag": line.tag,
            "switch_tag": tag,
            "index": index,
            "hits": self.hits,
            "misses": self.misses,
            "reason": reason,
        }

    @staticmethod
    def _validate_tag_index(tag: int, index: int) -> None:
        if not (0 <= tag <= 0xF):
            raise ValueError("Tag must be 4 bits (0..15).")
        if not (0 <= index <= 0x7):
            raise ValueError("Index must be 3 bits (0..7).")

    def format_state(self) -> str:
        header = (
            f"Counters -> HIT: {self.hits} | MISS: {self.misses}\n"
            "Line | Valid (V) | Stored Tag (bin / hex)"
        )
        rows = [
            f"  {i}  |     {int(line.valid)}     | {line.tag:04b} (0x{line.tag:X})"
            for i, line in enumerate(self.lines)
        ]
        return "\n".join([header, *rows])


def run_demo_sequence(detector: DirectMappedCacheDetector) -> None:
    """Replay Table VII from DLD_Project_Report.docx (0x3A and 0xCA on line 5)."""
    print("\n--- Running Report Demonstration Sequence (Table VII) ---")
    detector.reset()
    print("Step 0: RESET -> HIT=0, MISS=0")

    steps = [
        ("Step 1", "TEST", "0x3A", "Initial miss on empty line 5"),
        ("Step 2", "LOAD", "0x3A", "Load tag 0011 into line 5"),
        ("Step 3", "TEST", "0x3A", "Hit on line 5"),
        ("Step 4", "TEST", "0xCA", "Miss: tag 1100 != 0011"),
        ("Step 5", "LOAD", "0xCA", "Load tag 1100 into line 5 (evicts 0x3A)"),
        ("Step 6", "TEST", "0xCA", "Hit on line 5"),
        ("Step 7", "TEST", "0x3A", "Conflict miss: 0x3A was evicted"),
    ]

    for label, action, addr_str, note in steps:
        tag, index, _ = detector.parse_address(addr_str)
        if action == "TEST":
            res = detector.test(tag, index)
            print(
                f"{label}: TEST {addr_str} (tag={tag:04b}, idx={index:03b}, "
                f"VS={int(bool(res['vs']))}, EQ={int(bool(res['eq']))}) -> "
                f"{res['reason']} | HIT={res['hits']} MISS={res['misses']} ({note})"
            )
        else:
            res = detector.load(tag, index)
            print(
                f"{label}: LOAD {addr_str} (tag={tag:04b}, idx={index:03b}) -> "
                f"{res['status']} ({note})"
            )


def print_menu() -> None:
    print("\n---- Direct-Mapped Cache Hit/Miss Detector (Behavioral Model) ----")
    print("1. TEST  (lookup 8-bit address & increment HIT/MISS)")
    print("2. LOAD  (write tag into indexed line & set valid=1)")
    print("3. RESET (clear all valid bits & zero both counters)")
    print("4. STATE (show V0-V7, stored tags, EQ/VS preview, and counters)")
    print("5. DEMO  (run Table VII sequence: 2 hits, 3 misses)")
    print("6. QUIT")


def main() -> None:
    detector = DirectMappedCacheDetector()

    while True:
        print_menu()
        choice = input("Select option [1-6]: ").strip()

        if choice == "6":
            break
        if choice == "3":
            detector.reset()
            print("Cache cleared and counters reset to 0.")
            continue
        if choice == "4":
            print()
            print(detector.format_state())
            continue
        if choice == "5":
            run_demo_sequence(detector)
            continue

        if choice not in {"1", "2"}:
            print("[ERROR] Invalid option.")
            continue

        raw_addr = input("Enter 8-bit address (e.g., 0x3A or 00111010): ")
        try:
            tag, index, offset = detector.parse_address(raw_addr)
        except ValueError as exc:
            print(f"[ERROR] {exc}")
            continue

        print(f"Parsed -> TAG={tag:04b} (0x{tag:X}), INDEX={index:03b} ({index}), OFFSET(A0)={offset} [unused]")

        if choice == "1":
            res = detector.test(tag, index)
            print(
                f"VS={int(bool(res['vs']))}, EQ={int(bool(res['eq']))} -> "
                f"{res['reason']} | HIT={res['hits']} MISS={res['misses']}"
            )
            prompt = input("Press LOAD to write this tag into the line? [y/N]: ").strip().lower()
            if prompt == "y":
                load_res = detector.load(tag, index)
                print(f"Updated line {index}: {load_res['status']}")
        elif choice == "2":
            load_res = detector.load(tag, index)
            print(f"Updated line {index}: {load_res['status']} (V=1, tag={tag:04b})")


if __name__ == "__main__":
    main()