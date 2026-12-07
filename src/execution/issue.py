#issue stage. each cycle takes the next instr give it a RS and ROB entry
#and collect its operands (value or the tag of the instr that will produce it
#and record that its destination reg is now being produced by that rob entry

class RegisterStatus:
    #register status table
    #for each register it remembers rob tag of latest in flight instr that will write it
    #or none if no such instr exists

    def __init__(self):
        self.tags = [None] * 8 #one slot per reg, none = value in reg

    def get(self, r):
        #tag of instr producing reg r
        return None if r == 0 else self.tags[r]

    def set(self, r, tag):
        #record that rob entry tag will produce reg r
        if r != 0: self.tags[r] = tag

    def clear_if(self, r, tag):
        #forget producer only if its still the latest one
        #r is none for store/beq/ret (no destination register), so skip those
        if r is not None and r != 0 and self.tags[r] == tag:
            self.tags[r] = None

    def reset(self):
        #forget everything (when rebuilding after branch midprediction
        self.tags = [None] * 8

class IssueUnit:
    #performs issue stage, one instr per cycle
    def __init__(self, program, rs, rob, regs, status):
        self.program = {i.pc: i for i in program} #addr to static instr
        self.pc = program[0].pc if program else 0 #addr of the next instr to issue
        self.rs = rs #reservation stations
        self.rob = rob #reorder buffer
        self.regs = regs #register file (committed values)
        self.status = status #register status table (above)
        self.next_sequence = 1 #next unique sequence_id to hand out

    def redirect(self, new_pc):
        #change where issuing continues (used after taken branch/call/ret)
        self.pc = new_pc

    def finished(self):
        #true when theres no instr left to issue at the current pc
        return self.pc not in self.program

    def _read_source(self, reg):
        #find one operand. returns (value, tag) exactly one is not None
        #or both are none when instr doesnt use source
        if reg is None:
            return None, None #this instr has no such source
        tag = self.status.get(reg)
        if tag is None:
            return self.regs.read(reg), None #nobody is producing it, read reg
        entry = self.rob.get_entry(tag) #somebody is producing it, look in rob
        if entry.ready:
            return entry.value, None
        return None, tag

    def issue(self, cycle):
        #issue the instr at self.pc in this cycle
        #returns the issued instr, or none if nothing was issued
        static = self.program.get(self.pc)
        if static is None:
            return None #no more instr

        #is a rs free?
        station = self.rs.find_free(static.opcode)
        if station is None:
            return None #pool full so stall

        #make a fresh copy for this run and give it unique sequence_id
        instr = static.clone()
        instr.sequence_id = self.next_sequence

        #is there a free rob entry? allocate() returns its tag or none if rob is full
        tag = self.rob.allocate(instr)
        if tag is None:
            return None #rob full so stall
        self.next_sequence += 1 #the sequence number is used up

        #collect operands before touching destinations status
        vj, qj = self._read_source(instr.source1) #j = source 1
        vk, qk = self._read_source(instr.source2) #k = source 2

        #put the inst in its rs
        station.fill(instr, vj, vk, qj, qk, dest=tag)

        #record things for later
        instr.issue_cycle = cycle
        instr.rob_tag = tag
        instr.predicted_next_pc = instr.pc + 1  #always not taken: keep going in order

        #rename destination. later readers must now wait for this rob entry
        if instr.destination is not None:
            self.status.set(instr.destination, tag)

        #move onto next instr
        self.pc = instr.pc + 1
        return instr

