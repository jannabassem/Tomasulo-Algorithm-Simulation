from core.register_file import RegisterFile
from core.memory import Memory

from execution.reservation_station import ReservationStations
from execution.issue import RegisterStatus, IssueUnit
from execution.execute import ExecuteUnit

from control.rob import ReorderBuffer
from control.branch import Branch
from control.writeback import Writeback
from control.commit import Commit

from utils.statistics import Statistics

class Processor:
    def __init__(self,program,initial_memory=None):
        self.memory = Memory()
        self.registers = RegisterFile()
        if initial_memory:
            for address,value in initial_memory.items():
                self.memory.write(address,value)

        self.rob = ReorderBuffer()
        self.rs = ReservationStations()
        self.status = RegisterStatus()
        self.issue_unit = IssueUnit(program, self.rs, self.rob, self.registers, self.status)
        self.execute_unit = ExecuteUnit(self.rs, self.memory) 
        self.branch = Branch()
        self.writeback = Writeback(self.rob)
        self.commit_unit = Commit(self.rob, self.registers, self.memory)

        self.stats = Statistics()
        self.cycle = 0
        self.issued_instructions =[]

    def commit_stage(self):
        instruction = self.commit_unit.commit()
        if instruction is not None:
            instruction.commit_cycle = self.cycle
            self.stats.record_commit() #incrememnt the number of instructions committed in the stats
            self.status.clear_if(instruction.destination, instruction.rob_tag)

    def issue_stage(self):
        instruction = self.issue_unit.issue(self.cycle)
        if instruction is not None:
            self.issued_instructions.append(instruction)
            self.execute_unit.note_issued(instruction)

    def execute_stage(self):
        self.execute_unit.execute_cycle(self.cycle)

    def writeback_stage(self):
        ready = self.execute_unit.ready_to_write(self.cycle)
        if not ready:
            return 
        station = ready[0] #ready[0] picks the first one to get access to the CDB
        instruction = station.instr # station.instr is the actual Instruction object stored inside a reservation station
        opcode = instruction.opcode
        tag = instruction.rob_tag
        entry = self.rob.get_entry(tag)
        if entry is None:
            station.clear()
            return
        if opcode in ("ADD", "SUB", "NOR", "MUL", "LOAD"):
            result = station.result
            if self.writeback.write_result(tag,result): #puts the result in the corresponding ROB entry
                self.rs.broadcast(tag,result)
                instruction.write_cycle = self.cycle
        elif opcode == "STORE":
            entry.address = station.A
            entry.value = station.result
            entry.ready = True
            instruction.write_cycle = self.cycle
        elif opcode == "BEQ":
            redirect, next_pc = self.branch.recover(instruction,self.rob,self.rs,station.Vj,station.Vk)
            self.stats.record_branch(redirect)
            entry.ready = True
            if redirect:
                self.issue_unit.redirect(next_pc)
                self.rebuild_register_status()
            instruction.write_cycle = self.cycle

        elif opcode == "CALL":
            return_address = instruction.pc +1
            if self.writeback.write_result(tag, return_address):
                self.rs.broadcast(tag, return_address)
                instruction.write_cycle = self.cycle
            redirect, next_pc = self.branch.recover(instruction,self.rob,self.rs)
            if redirect:
                self.issue_unit.redirect(next_pc)
                self.rebuild_register_status()

        elif opcode == "RET":
            redirect, next_pc = self.branch.recover(instruction,self.rob,self.rs,station.Vj)
            entry.ready = True
            if redirect:
                self.issue_unit.redirect(next_pc)
                self.rebuild_register_status()
            instruction.write_cycle = self.cycle
        station.clear() #the instruction has finished using that reservation station, another instruction can now occupy it

    def has_busy_stations(self): # the processor must not stop while instructions are still executing
        for station in self.rs.all_stations():
            if station.busy: 
                return True
        return False
    
    def finished(self):
        return (self.issue_unit.finished() and self.rob.is_empty() and not self.has_busy_stations())


    def step_cycle(self):
        # If the processor has already finished, don't advance
        if self.finished():
            return True

        # Start the next cycle
        self.cycle += 1
        self.stats.update_cycle()

        # Execute the stages in the team's agreed order
        self.commit_stage()
        self.writeback_stage()
        self.execute_stage()
        self.issue_stage()

        # Clear the CDB at the end of the cycle
        self.writeback.clear_cdb()

        # Return True if the program has finished
        return self.finished()

    def run(self, max_cycles=100000):
        while not self.finished():

            if self.cycle >= max_cycles:
                raise RuntimeError("Maximum cycle limit exceeded")

            self.step_cycle()

        return self.print_report()

    def rebuild_register_status(self):
        # when a branch is mispredicted, younger instructions are flushed from the ROB
        # their register mappings must also be removed
        self.status.reset()
        for i in range(self.rob.count):
            tag = (self.rob.head + i) % self.rob.capacity
            entry = self.rob.entries[tag]
            if entry is not None:
                instruction = entry.instruction
                if instruction.destination is not None:
                    self.status.set(instruction.destination, tag)


    def print_report(self):
        print("\nINSTRUCTION TIMING")
        print("-" * 85)

        print(
            f"{'Instruction':<25}"
            f"{'Issue':<10}"
            f"{'Start':<10}"
            f"{'Finish':<10}"
            f"{'Write':<10}"
            f"{'Commit':<10}"
        )

        for instruction in self.issued_instructions:
            status = "SQUASHED" if instruction.squashed else ""
            print(
                f"{instruction.text:<25}"
                f"{str(instruction.issue_cycle):<10}"
                f"{str(instruction.start_cycle):<10}"
                f"{str(instruction.finish_cycle):<10}"
                f"{str(instruction.write_cycle):<10}"
                f"{str(instruction.commit_cycle):<10}"
                f"{status}"
            )

        print("\nPROCESSOR STATISTICS")
        print("Total cycles:", self.stats.total_cycles)
        print("Instructions committed:", self.stats.instructions_committed)
        print("IPC:", self.stats.calculate_ipc())
        print("Branch misprediction rate:",
            self.stats.calculate_misprediction_rate(), "%")

        print("\nREGISTERS")
        for i, value in enumerate(self.registers.values):
            print(f"R{i}: {value}")

        print("\nMEMORY")
        for address, value in sorted(self.memory.words.items()):
            print(f"Memory[{address}]: {value}")