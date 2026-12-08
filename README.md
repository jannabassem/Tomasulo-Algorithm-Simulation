# femTomas – Tomasulo Algorithm Simulation

**Course:** CSCE 3301 – Computer Architecture  
**Semester:** Fall 2026  
**Project:** Project 2 – Tomasulo Algorithm Simulation

## 1. Team Members

Janna Alfiky
Asmaa Elshabshiri 


## 2. Project Overview

This project implements a simplified 16-bit RISC processor using **Tomasulo's Algorithm**. The simulator demonstrates out-of-order execution, register renaming, reservation stations, speculative execution, and in-order instruction commitment.

The processor uses a single-issue architecture and an 8-entry Reorder Buffer (ROB). Instructions can execute out of order depending on operand availability and functional-unit availability, while results are committed in program order to maintain correct architectural state.

The simulator also includes a graphical user interface that allows users to execute programs cycle by cycle and observe changes in the processor's internal components.

## 3. Supported Instruction Set

The simulator supports the following instructions:

| Instruction | Description |
|---|---|
| `ADD` | Adds two register values |
| `SUB` | Subtracts one register value from another |
| `NOR` | Performs bitwise NOR |
| `MUL` | Multiplies two register values |
| `LOAD` | Loads a value from memory into a register |
| `STORE` | Stores a register value into memory |
| `BEQ` | Branches if two registers are equal |
| `CALL` | Calls a subroutine and saves the return address in R1 |
| `RET` | Returns to the address stored in R1 |

All register and memory values are represented using 16 bits. Register `R0` is permanently set to zero.

## 4. Main Features

- Tomasulo-based out-of-order instruction execution.
- Single-instruction issue per cycle.
- Register renaming using an 8-entry Reorder Buffer.
- Reservation stations for different instruction types.
- Functional units with instruction-dependent execution latencies.
- Common Data Bus (CDB) for broadcasting execution results.
- In-order instruction commitment.
- Always-not-taken branch prediction.
- Speculative execution and recovery after branch misprediction.
- Assembly program loading and execution.
- Initial memory loading from text files.
- Instruction timing information, including issue, start, finish, writeback, and commit cycles.
- Execution statistics, including total cycles, IPC, and branch misprediction rate.
- Educational GUI for monitoring processor state cycle by cycle.

## 5. Project Structure

```text
Tomasulo-Algorithm-Simulation/
│
├── src/
│   ├── processor.py
│   ├── run_all.py
│   ├── gui.py
│   │
│   ├── core/
│   │   ├── constants.py
│   │   ├── instruction.py
│   │   ├── memory.py
│   │   ├── parser.py
│   │   └── register_file.py
│   │
│   ├── execution/
│   │   ├── execute.py
│   │   ├── functional_units.py
│   │   ├── issue.py
│   │   └── reservation_station.py
│   │
│   ├── control/
│   │   ├── branch.py
│   │   ├── commit.py
│   │   ├── rob.py
│   │   └── writeback.py
│   │
│   └── utils/
│       └── statistics.py
│
├── tests/
│   └── programs/
│       ├── program1.asm
│       ├── program1_memory.txt
│       ├── program2.asm
│       ├── program2_memory.txt
│       ├── program3.asm
│       └── program3_memory.txt
│
└── README.md
```

## 6. Requirements

- Python 3
- Tkinter (for the graphical interface)

No additional third-party Python packages are required if the project uses only the standard library.

## 7. How to Run

### Run the Graphical Interface

Open a terminal in the project directory and run:

```bash
cd src
python3 gui.py
```

### Run All Test Programs

To execute the test programs and display their results in the terminal:

```bash
cd src
python3 run_all.py
```

## 8. Graphical User Interface

The simulator provides an interactive GUI for observing the processor's execution.

The available controls include:

- **Load Program:** Loads an assembly program and its initial memory values.
- **Next Step:** Advances the simulator by one cycle.
- **Run Cycle:** Executes the next processor cycle.
- **Run All:** Executes the program until completion.
- **Reset:** Resets the processor state.

The interface displays the following components:

- **Register File:** Shows the current values of the general-purpose registers.
- **Register Status:** Displays register renaming information.
- **Reservation Stations:** Shows occupied stations, operands, and waiting tags.
- **Reorder Buffer:** Displays instruction status and pending results.
- **Memory:** Displays the current memory contents.
- **Statistics:** Shows execution cycles, committed instructions, IPC, and branch misprediction rate.
- **Instruction Timeline:** Shows the cycle in which each instruction was issued, started, finished, written back, and committed.
- **Explanation Panel:** Provides explanations of the current execution stage and processor activity.

## 9. Test Programs and Results

Three assembly programs are included to test the simulator.

### Program 1

Tests basic arithmetic instructions and memory operations.

**Final Register Values:**

| Register | Value |
|---|---:|
| R0 | 0 |
| R1 | 32 |
| R2 | 12 |
| R3 | 20 |
| R4 | 32 |
| R5 | 65528 |
| R6 | 65507 |
| R7 | 240 |

**Final Memory Values:**

| Address | Value |
|---|---:|
| 0 | 12 |
| 1 | 20 |
| 2 | 32 |
| 3 | 65528 |
| 4 | 65507 |
| 5 | 240 |

**Execution Summary:**
- Total cycles: 33
- Instructions committed: 11

### Program 2

Tests arithmetic operations, memory access, and additional instruction dependencies.

**Final Register Values:**

| Register | Value |
|---|---:|
| R0 | 0 |
| R1 | 0 |
| R2 | 7 |
| R3 | 65528 |
| R4 | 7 |
| R5 | 24464 |
| R6 | 24471 |
| R7 | 307 |

**Final Memory Values:**

| Address | Value |
|---|---:|
| 0 | 300 |
| 1 | 300 |
| 2 | 7 |
| 3 | 24471 |
| 4 | 7 |
| 5 | 65528 |

**Execution Summary:**
- Total cycles: 39
- Instructions committed: 12

### Program 3

Tests control flow using `CALL`, `RET`, and a loop. The program calculates the sum of the integers from 1 to 5.

**Final Register Values:**

| Register | Value |
|---|---:|
| R0 | 0 |
| R1 | 4 |
| R2 | 0 |
| R3 | 1 |
| R4 | 15 |
| R5 | 0 |
| R6 | 0 |
| R7 | 0 |

**Final Memory Values:**

| Address | Value |
|---|---:|
| 0 | 5 |
| 1 | 1 |
| 2 | 15 |

**Execution Summary:**
- Total cycles: 44
- Instructions committed: 26

## 10. Known Limitations

The current implementation uses a fixed hardware configuration.

The following features are not implemented:

- Multiple-instruction issue.
- Dynamic 1-bit or 2-bit branch prediction.
- Cache hierarchy simulation.
- Runtime modification of the number of reservation stations or functional units.

## 11. Release Notes

### Current Version

- Implemented the Tomasulo processor simulation.
- Added instruction parsing and assembly program loading.
- Implemented reservation stations and functional units.
- Added the Reorder Buffer and register renaming.
- Implemented writeback and in-order commit stages.
- Added branch prediction, speculative execution, and recovery.
- Added execution statistics and instruction timing.
- Added an interactive educational GUI.
- Tested the simulator using three assembly programs, including a program with a loop and subroutine calls.

## 12. AI Tool Usage

AI tools were used as development assistance during the project. They helped with code explanations, debugging, implementation suggestions, GUI development, and documentation.

The team reviewed, modified, integrated, and tested the implementation. A separate AI usage disclosure is included in the project report, documenting the tools used, the development process, and relevant prompts and responses.
