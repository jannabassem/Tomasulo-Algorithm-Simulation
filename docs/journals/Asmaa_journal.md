Journal – Asmaa Elshabshiri (Member B: ROB, Writeback, Commit, Branch Handling, Statistics, Program 3, and Processor Integration)

Dec 5, 8:00 PM: Went through the project requirements and divided the work with my teammate. I was responsible for the ROB, writeback, commit, branch handling, statistics, and Program 3.

Dec 5, 10:00 PM: Started working on rob.py. Implemented the 8-entry circular ROB, including allocation, checking if it is full or empty, accessing the head, removing committed instructions, and retrieving entries using their tags.

Dec 6, 12:00 AM: Finished the main ROB operations and worked on flush_younger(). This method removes instructions issued after a mispredicted branch and marks them as squashed.

Dec 6, 2:00 PM: Worked on writeback.py. Implemented the CDB logic so completed instructions can send their results to the ROB and broadcast them to reservation stations. Made sure only one instruction writes back per cycle.

Dec 6, 4:00 PM: Implemented commit.py. Added the logic for committing instructions in program order, updating registers for arithmetic and LOAD instructions, and updating memory for STORE instructions. Also handled CALL's return address.

Dec 6, 6:00 PM: Started working on branch.py. Implemented the always-not-taken prediction strategy and branch resolution for BEQ, CALL, and RET. Added the comparison between the predicted and actual next PC to detect mispredictions.

Dec 6, 8:00 PM: Worked on branch recovery. Added flushing of younger ROB entries and reservation stations when a branch is mispredicted. Also made sure flushed instructions are marked as squashed.

Dec 6, 10:00 PM: Implemented statistics.py to keep track of the total number of cycles, committed instructions, IPC, and branch misprediction rate.

Dec 7, 12:00 AM: Started working on Program 3. Wrote an assembly program that calculates 5 + 4 + 3 + 2 + 1 using a loop and two BEQ instructions, then stores the result in memory. Defined the expected final register and memory values.

Dec 7, 2:00 PM: Started putting the components together in processor.py. Connected the ROB, reservation stations, issue unit, execution unit, branch unit, writeback, commit, register file, memory, and statistics.

Dec 7, 3:30 PM: Implemented the main processor cycle loop. Added the stages in the order Commit, Issue, Execute, and Writeback, and connected the writeback logic to the CDB and reservation station broadcasting.

Dec 7, 4:30 PM: Worked on branch recovery inside the processor. Added PC redirection after a misprediction and rebuilt the register status table so that mappings from flushed instructions would not remain.

Dec 7, 5:30 PM: Checked the ROB and reservation station flushing methods. Verified that they remove younger instructions without clearing the branch itself or older instructions. Also checked that RET redirects the PC and rebuilds register status when needed.

Dec 7, 6:30 PM: Added the final simulation report to processor.py. It displays the issue, start, finish, writeback, and commit cycles for each instruction, as well as the final register and memory values, total cycles, IPC, and branch misprediction rate.

Dec 7, 7:30 PM: Prepared the assembly and initial memory files for Programs 1, 2, and 3. Program 1 tests the basic instructions, Program 2 tests dependencies and register renaming, and Program 3 tests loops and branch recovery.

Dec 7, 8:00 PM: Prepared run_all.py to run all three programs using the parser and separate processor instances. Started preparing for the final integration testing and checking the expected outputs.