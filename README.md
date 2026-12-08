CSCE 3301 – COMPUTER ARCHITECTURE
Fall 2026
Project 2: femTomas
Tomasulo Algorithm Simulation

============================================================
1. TEAM MEMBERS
============================================================

Member A:
Name: Janna Alfiky

Member B:
Name: Asmaa Elshabshiri

============================================================
2. PROJECT OVERVIEW
============================================================

This project implements a cycle-by-cycle simulator of a simplified 16-bit RISC processor using Tomasulo's algorithm with speculation.

The simulator demonstrates out-of-order instruction execution, reservation stations, register renaming, a Reorder Buffer (ROB), result broadcasting, in-order commitment, and speculative branch handling.

The application also includes an educational graphical user interface that allows users to execute a program stage by stage and observe the internal state of the processor.

============================================================
3. SUPPORTED INSTRUCTIONS
============================================================

The simulator supports the following instructions:

LOAD  - Loads a value from memory into a register.
STORE - Stores a register value into memory.
ADD   - Adds two register values.
SUB   - Subtracts one register value from another.
NOR   - Performs a bitwise NOR operation.
MUL   - Multiplies two register values.
BEQ   - Branches if two register values are equal.
CALL  - Calls a subroutine and saves the return address in R1.
RET   - Returns to the address stored in R1.

The processor uses 16-bit registers and memory values. It has eight general-purpose registers (R0–R7). R0 always contains zero.

============================================================
4. MAIN FEATURES
============================================================

- Single-issue processor simulation.
- Reservation stations and functional units.
- Register renaming and dependency tracking.
- An 8-entry Reorder Buffer.
- Common Data Bus (CDB) result broadcasting.
- Out-of-order execution.
- In-order commit.
- Always-not-taken branch prediction.
- Branch misprediction recovery.
- Instruction timing table.
- Processor performance statistics.
- Educational Tkinter GUI.
- Step-by-step execution through Commit, Writeback, Execute, and Issue.
- Live display of the Register File, Register Status, Reservation Stations, ROB, and Memory.
- Instruction Timeline showing issue, execution start, execution finish, writeback, and commit cycles.

============================================================
5. PROJECT STRUCTURE
============================================================

Tomasulo-Algorithm-Simulation/
|
|-- src/
|   |-- processor.py
|   |-- run_all.py
|   |-- gui.py
|   |
|   |-- core/
|   |   |-- constants.py
|   |   |-- instruction.py
|   |   |-- memory.py
|   |   |-- parser.py
|   |   |-- register_file.py
|   |
|   |-- execution/
|   |   |-- execute.py
|   |   |-- functional_units.py
|   |   |-- issue.py
|   |   |-- reservation_station.py
|   |
|   |-- control/
|   |   |-- branch.py
|   |   |-- commit.py
|   |   |-- rob.py
|   |   |-- writeback.py
|   |
|   |-- utils/
|       |-- statistics.py
|
|-- tests/
    |-- programs/
        |-- program1.asm
        |-- program1_memory.txt
        |-- program2.asm
        |-- program2_memory.txt
        |-- program3.asm
        |-- program3_memory.txt

============================================================
6. REQUIREMENTS
============================================================

- Python 3
- Tkinter for the graphical interface.
- No additional third-party packages are required for the GUI.

============================================================
7. HOW TO RUN
============================================================

Open a terminal in the project directory.

To launch the graphical interface:

    cd src
    python3 gui.py

To run the test programs from the terminal:

    cd src
    python3 run_all.py

In the GUI, select a program and click Load Program.

The available controls are:

- Load Program: Loads the selected assembly program and initial memory.
- Next Step: Executes one processor stage.
- Run Cycle: Completes the remaining stages of the current cycle.
- Run All: Executes the program until completion.
- Reset: Reloads the selected program.

============================================================
8. TEST PROGRAMS
============================================================

Three assembly programs are included.

Program 1:
Tests LOAD, STORE, ADD, SUB, NOR, and MUL.

Program 2:
Tests arithmetic and memory instructions with additional data dependencies.

Program 3:
Tests control-flow instructions, including BEQ, CALL, and RET, using a loop.

============================================================
9. TEST RESULTS
============================================================

The following results were obtained during the final simulation tests.

Program 1:
Total cycles: 33
Instructions committed: 11

Final registers:
R0=0, R1=32, R2=12, R3=20,
R4=32, R5=65528, R6=65507, R7=240

Final memory:
Memory[0]=12
Memory[1]=20
Memory[2]=32
Memory[3]=65528
Memory[4]=65507
Memory[5]=240

Program 2:
Total cycles: 39
Instructions committed: 12

Final registers:
R0=0, R1=0, R2=7, R3=65528,
R4=7, R5=24464, R6=24471, R7=307

Final memory:
Memory[0]=300
Memory[1]=300
Memory[2]=7
Memory[3]=24471
Memory[4]=7
Memory[5]=65528

Program 3:
Total cycles: 44
Instructions committed: 26

Final registers:
R0=0, R1=4, R2=0, R3=1,
R4=15, R5=0, R6=0, R7=0

Final memory:
Memory[0]=5
Memory[1]=1
Memory[2]=15


============================================================
10. RELEASE NOTES
============================================================

Final Release – Fall 2026

- Completed the processor simulator.
- Integrated the instruction issue, execution, writeback, and commit stages.
- Added an 8-entry Reorder Buffer.
- Implemented speculative branch handling using an always-not-taken predictor.
- Added branch recovery.
- Added per-instruction timing information and performance statistics.
- Added an educational graphical interface for step-by-step simulation.
- Tested the application using three assembly programs.

Known limitations and unimplemented bonus features:
- Hardware configuration is fixed rather than user-configurable.
- The processor uses single-issue execution.
- Dynamic 1-bit and 2-bit branch prediction are not implemented.
- Cache hierarchy simulation is not implemented.
