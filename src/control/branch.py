class Branch:
    def __init__(self):
        pass
    def predict(self,instruction):
        instruction.predicted_next_pc = instruction.pc +1
        return instruction.predicted_next_pc
    def resolve(self,instruction,operand1=None,operand2=None):
        if instruction.opcode =="BEQ":
            if operand1 is None or operand2 is None:
                raise ValueError("BEQ requires two operands")
            if operand1 == operand2: #beq taken
                next_pc = instruction.target
            else:
                next_pc = instruction.pc +1
        elif instruction.opcode == "CALL":
            next_pc = instruction.target
        elif instruction.opcode == "RET":
            next_pc = operand1
        else:
            raise ValueError("Unsupported instruction")
        redirect_needed = (next_pc != instruction.predicted_next_pc)
        return redirect_needed, next_pc

    def recover(self, instruction, rob, reservation_stations,operand1=None, operand2=None):

        redirect, next_pc = self.resolve(instruction, operand1, operand2)

        if redirect:
            rob.flush_younger(instruction.sequence_id)
            reservation_stations.flush_younger(instruction.sequence_id)

        return redirect, next_pc

    def mark_resolved(self, instruction, rob):
        entry = rob.get_entry(instruction.rob_tag)

        if entry is not None:
            entry.ready = True