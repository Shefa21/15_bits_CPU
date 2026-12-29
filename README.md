# 15-bit Single-Cycle CPU

A MIPS-style processor with its own 15-bit instruction set, built gate by gate in Logisim, plus a Python assembler that turns assembly programs into machine code the CPU runs.

![The CPU running a program in Logisim](docs/cpu_simulation.gif)

Built for **CSE332 Computer Organization and Architecture** at North South University (Spring 2025).

## Highlights

- **Custom instruction set:** 10 instructions in three formats (R, I and J), all 15 bits wide.
- **Single-cycle datapath:** every instruction is fetched, decoded and executed in one clock cycle.
- **Hand-built parts:** register file, ALU, ALU control, control unit, program counter and NOP detection, all from logic gates.
- **Separate instruction and data memory:** programs live in ROM, data in RAM.
- **Assembler:** written in Python, it checks programs for mistakes and reports the line number, with tests.

## Instruction set

| Instruction | Format | Opcode | Function | What it does |
| --- | --- | --- | --- | --- |
| `and rd, rs, rt` | R | `000` | `000` | rd = rs AND rt |
| `xor rd, rs, rt` | R | `000` | `001` | rd = rs XOR rt |
| `sub rd, rs, rt` | R | `000` | `010` | rd = rs − rt |
| `nop` | R | `000` | `000` | nothing (all 15 bits are 0) |
| `addi rt, rs, imm` | I | `011` | | rt = rs + imm |
| `ori rt, rs, imm` | I | `010` | | rt = rs OR imm |
| `lw rt, rs, imm` | I | `110` | | rt = memory[rs + imm] |
| `sw rt, rs, imm` | I | `100` | | memory[rs + imm] = rt |
| `beq rt, rs, imm` | I | `001` | | if rt = rs, go to instruction imm |
| `jmp address` | J | `101` | | go to instruction address |

### Instruction formats

```
R-type   | opcode (3) | rs (3) | rt (3) | rd (3) | function (3) |
I-type   | opcode (3) | rs (3) | rt (3) |      immediate (6)     |
J-type   | opcode (3) |              address (12)                |
```

There are 8 registers, `r0` to `r7`. `r0` is used as the zero register.

## How it works

![Datapath overview](docs/datapath.svg)

1. **Fetch:** the program counter (PC) picks the next 15-bit instruction from ROM.
2. **Decode:** the instruction is split into its fields. The **control unit** reads the opcode and sets the control signals below; the **ALU control** combines ALUOp with the function field to pick the ALU operation.
3. **Execute:** the **ALU** works on two registers, or on a register and the immediate. It also sets a zero flag, which `beq` uses to compare registers.
4. **Memory and write-back:** `lw` and `sw` use the ALU result as the RAM address. The result, from the ALU or from RAM, is written back to `rd` or `rt`.
5. **Next instruction:** the PC moves to PC + 1, unless `beq` (when equal) or `jmp` sends it to another instruction.

A **NOP detector** compares each instruction with all zeros and, on a match, blocks register and memory writes for that cycle.

### Control signals

| Instruction | RegDst | ALUSrc | MemtoReg | RegWrite | MemRead | MemWrite | Branch | Jump | ALUOp |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| `and` / `xor` / `sub` | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | `10` |
| `addi` | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | `01` |
| `ori` | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | `11` |
| `lw` | 0 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | `01` |
| `sw` | x | 1 | x | 0 | 0 | 1 | 0 | 0 | `01` |
| `beq` | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | `00` |
| `jmp` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | x |
| `nop` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | x |

### ALU control

| ALUOp | Function | ALU operation | Used by |
| :-: | :-: | --- | --- |
| `10` | `000` | AND | `and` |
| `10` | `001` | XOR | `xor` |
| `10` | `010` | subtract | `sub` |
| `01` | | add | `addi`, `lw`, `sw` |
| `11` | | OR | `ori` |
| `00` | | subtract (to compare) | `beq` |

## Writing and running a program

Write assembly in a `.asm` file. Commas are optional, and comments start with `;` or `#`:

```asm
; if a == b: c = a and b, else: c = a - b
addi r1, r0, 5     ; 0: a = 5
addi r2, r0, 6     ; 1: b = 6
beq  r1, r2, 5     ; 2: if a == b, go to instruction 5
sub  r3, r1, r2    ; 3: else: c = a - b
jmp  6             ; 4: skip the "then" part
and  r3, r1, r2    ; 5: then: c = a and b
nop                ; 6: end
```

Assemble it (Python 3.8 or later, no packages needed):

```bash
python assembler.py examples/if_else.asm --listing
```

```
  0  011000001000101  3045
  1  011000010000110  3086
  2  001010001000101  1445
  3  000001010011010  029a
  4  101000000000110  5006
  5  000001010011000  0298
  6  000000000000000  0000
7 instructions -> examples/if_else.hex
```

Mistakes are reported with the line number:

```
examples/test.asm: line 3: immediate 70 is out of range (-32 to 63)
    addi r1, r0, 70
```

Then run it on the CPU:

1. Open `cpu.circ` in [Logisim](http://www.cburch.com/logisim/) (made with version 2.7.1) and switch to the **datapath** circuit.
2. Right-click the **ROM**, choose **Load Image…** and pick the `.hex` file.
3. Press **reset**, then step the clock with **Ctrl+T**, or turn on **Simulate → Ticks Enabled**. The hex displays show the current instruction and the value being written.

## Example programs

| Program | What it shows |
| --- | --- |
| [`if_else.asm`](examples/if_else.asm) | an if/else built from `beq` and `jmp` |
| [`subtract_and_store.asm`](examples/subtract_and_store.asm) | arithmetic, then storing the result in RAM |
| [`branch_and_jump.asm`](examples/branch_and_jump.asm) | comparing registers and looping with `jmp` |
| [`all_instructions.asm`](examples/all_instructions.asm) | every instruction in the set |

Each one has its assembled `.hex` file next to it, ready to load into the ROM.

## Tests

```bash
python -m unittest discover tests
```

The tests check every instruction's encoding, the error messages, and that each example still assembles to its `.hex` file.

## Project structure

```
cpu.circ             the CPU in Logisim (datapath, control unit, ALU, register file, PC, NOP detector)
assembler.py         assembler: .asm -> Logisim ROM image (.hex)
examples/            example programs and their machine code
tests/               assembler tests
docs/                animation and datapath diagram
```

## Authors

Shefa Tabassum and Easfiah Hossain Lamia.
