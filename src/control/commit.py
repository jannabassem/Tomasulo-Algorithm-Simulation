class Commit:
    def __init__(self, rob, register_file, memory):
        self.rob = rob
        self.register_file = register_file
        self.memory = memory
    def commit(self):
        if self.rob.is_empty():
            return None
        rob_head = self.rob.get_head()
        if rob_head.ready == False: 
            return None
        instruction = rob_head.instruction
        if instruction.opcode in ["ADD","SUB","NOR", "MUL","LOAD"]:
            self.register_file.write(instruction.destination, rob_head.value)
        elif instruction.opcode == "STORE":
            self.memory.write(rob_head.address, rob_head.value)
        elif instruction.opcode == "CALL":
            return_address = instruction.pc +1
            self.register_file.write(1, return_address) #saves the return address in R1.
        self.rob.remove_head()
        return instruction

