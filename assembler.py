"""Assembler for the 15-bit single-cycle CPU.

Turns assembly into machine code that Logisim can load into the CPU's ROM
("v2.0 raw" format, one 4-digit hex word per instruction).

    python assembler.py examples/loop.asm               # writes examples/loop.hex
    python assembler.py examples/loop.asm -o out.hex
    python assembler.py examples/loop.asm --listing     # also prints address, binary and hex

Syntax: one instruction per line; commas are optional; comments start with ; or #.

    addi r1, r0, 5     ; r1 = r0 + 5
    beq  r1, r2, 3     ; if r1 == r2, go to instruction 3
    jmp  6             ; jump to instruction 6
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# R-type: opcode 000, then rs, rt, rd and a 3-bit function code.
R_FUNCTIONS = {"and": 0b000, "xor": 0b001, "sub": 0b010}
# I-type: opcode, rs, rt and a 6-bit immediate. For beq the immediate is the
# number of the instruction to go to (the datapath has no branch adder).
I_OPCODES = {"beq": 0b001, "ori": 0b010, "addi": 0b011, "sw": 0b100, "lw": 0b110}
# J-type: opcode and a 12-bit address.
J_OPCODES = {"jmp": 0b101}

IMM_MIN, IMM_MAX = -32, 63   # 6 bits: 0 to 63, or -32 to -1 written as two's complement
ADDR_MAX = 2 ** 12 - 1       # 12-bit jump address


class AssemblyError(ValueError):
    def __init__(self, line_no: int, line: str, message: str):
        super().__init__(f"line {line_no}: {message}\n    {line}")


def _register(token: str) -> int:
    match = re.fullmatch(r"[rR]([0-7])", token)
    if not match:
        raise ValueError(f"'{token}' is not a register (use r0 to r7)")
    return int(match.group(1))


def _number(token: str, low: int, high: int, what: str) -> int:
    try:
        value = int(token, 0)  # accepts 12, -3, 0x1f, 0b101
    except ValueError:
        raise ValueError(f"'{token}' is not a number") from None
    if not low <= value <= high:
        raise ValueError(f"{what} {value} is out of range ({low} to {high})")
    return value


def encode(line: str) -> int:
    """Encode one instruction (without comments) as a 15-bit integer."""
    parts = line.replace(",", " ").split()
    name, args = parts[0].lower(), parts[1:]

    def expect(count: int, usage: str):
        if len(args) != count:
            raise ValueError(f"'{name}' takes {count} operand(s): {usage}")

    if name == "nop":
        expect(0, "nop")
        return 0
    if name in R_FUNCTIONS:
        expect(3, f"{name} rd, rs, rt")
        rd, rs, rt = (_register(a) for a in args)
        return (0b000 << 12) | (rs << 9) | (rt << 6) | (rd << 3) | R_FUNCTIONS[name]
    if name in I_OPCODES:
        expect(3, f"{name} rt, rs, immediate")
        rt, rs = _register(args[0]), _register(args[1])
        imm = _number(args[2], IMM_MIN, IMM_MAX, "immediate") & 0b111111
        return (I_OPCODES[name] << 12) | (rs << 9) | (rt << 6) | imm
    if name in J_OPCODES:
        expect(1, f"{name} address")
        return (J_OPCODES[name] << 12) | _number(args[0], 0, ADDR_MAX, "address")
    raise ValueError(f"unknown instruction '{name}'")


def assemble(source: str) -> list[int]:
    """Assemble a whole program; raises AssemblyError with the line number on mistakes."""
    words = []
    for line_no, raw in enumerate(source.splitlines(), start=1):
        line = re.split(r"[;#]", raw, maxsplit=1)[0].strip()
        if not line:
            continue
        try:
            words.append(encode(line))
        except ValueError as error:
            raise AssemblyError(line_no, raw.strip(), str(error)) from None
    return words


def to_logisim(words: list[int]) -> str:
    return "v2.0 raw\n" + "".join(f"{w:04x}\n" for w in words)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path, help="assembly file")
    parser.add_argument("-o", "--output", type=Path, help="output file (default: source with .hex)")
    parser.add_argument("--listing", action="store_true", help="print each instruction's address, binary and hex")
    args = parser.parse_args(argv)

    try:
        words = assemble(args.source.read_text())
    except AssemblyError as error:
        print(f"{args.source}: {error}", file=sys.stderr)
        return 1

    output = args.output or args.source.with_suffix(".hex")
    output.write_text(to_logisim(words))
    if args.listing:
        for address, word in enumerate(words):
            print(f"{address:3}  {word:015b}  {word:04x}")
    print(f"{len(words)} instructions -> {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
