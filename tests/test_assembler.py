"""Run with:  python -m unittest discover tests"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from assembler import AssemblyError, assemble, encode, to_logisim  # noqa: E402


class EncodingTest(unittest.TestCase):
    def test_r_type(self):
        # opcode 000 | rs | rt | rd | function
        self.assertEqual(encode("and r3, r1, r2"), 0b000_001_010_011_000)
        self.assertEqual(encode("xor r4 r1 r2"), 0b000_001_010_100_001)
        self.assertEqual(encode("sub r5, r1, r2"), 0b000_001_010_101_010)

    def test_nop_is_all_zeros(self):
        self.assertEqual(encode("nop"), 0)

    def test_i_type(self):
        # opcode | rs | rt | immediate
        self.assertEqual(encode("addi r1, r0, 5"), 0b011_000_001_000101)
        self.assertEqual(encode("ori r2, r1, 3"), 0b010_001_010_000011)
        self.assertEqual(encode("lw r1, r0, 8"), 0b110_000_001_001000)
        self.assertEqual(encode("sw r3, r0, 6"), 0b100_000_011_000110)
        # Like every I-type instruction, the first register goes in rt and the second in rs.
        self.assertEqual(encode("beq r1, r2, 7"), 0b001_010_001_000111)

    def test_negative_immediate_is_twos_complement(self):
        self.assertEqual(encode("addi r1, r1, -1") & 0b111111, 0b111111)

    def test_j_type(self):
        self.assertEqual(encode("jmp 3"), 0b101_000000000011)

    def test_hex_and_binary_numbers(self):
        self.assertEqual(encode("addi r1, r0, 0x1f"), encode("addi r1, r0, 31"))
        self.assertEqual(encode("jmp 0b101"), encode("jmp 5"))

    def test_every_word_fits_in_15_bits(self):
        for line in ["and r7, r7, r7", "lw r7, r7, 63", "jmp 4095"]:
            self.assertLess(encode(line), 2 ** 15)


class ProgramTest(unittest.TestCase):
    def test_comments_and_blank_lines_are_ignored(self):
        self.assertEqual(assemble("; header\n\naddi r1, r0, 1  # set r1\n"), [encode("addi r1 r0 1")])

    def test_logisim_format(self):
        self.assertEqual(to_logisim([0x3045, 0]), "v2.0 raw\n3045\n0000\n")

    def test_examples_match_their_hex_files(self):
        for source in sorted((ROOT / "examples").glob("*.asm")):
            with self.subTest(source.name):
                expected = source.with_suffix(".hex").read_text()
                self.assertEqual(to_logisim(assemble(source.read_text())), expected)


class ErrorTest(unittest.TestCase):
    def check_error(self, program, message):
        with self.assertRaises(AssemblyError) as caught:
            assemble(program)
        self.assertIn(message, str(caught.exception))

    def test_unknown_instruction(self):
        self.check_error("nop\nadd r1, r2, r3", "line 2: unknown instruction 'add'")

    def test_bad_register(self):
        self.check_error("sub r8, r1, r2", "'r8' is not a register")

    def test_immediate_out_of_range(self):
        self.check_error("addi r1, r0, 64", "out of range")

    def test_jump_out_of_range(self):
        self.check_error("jmp 4096", "out of range")

    def test_wrong_operand_count(self):
        self.check_error("addi r1, r0", "takes 3 operand(s)")


if __name__ == "__main__":
    unittest.main()
