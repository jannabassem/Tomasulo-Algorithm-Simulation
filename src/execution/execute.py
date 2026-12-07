#execute stage
#every clock cycle it decides which waiting instructions may start executing
#keeps the already started ones running using functional_units.run_cycle)

#an instr may start executing only when:
#it was issued in an earlier cycle
#both operands are ready and have been ready before this cycle
#if it is a load: no older not yet committed store writes the same addr


from core.memory import effective_address
from execution.functional_units import run_cycle


class ExecuteUnit:
    def __init__(self, rs, memory):
        self.rs = rs #all rs
        self.memory = memory #main memory
        self.stores = [] #every store issued so far, in program order

    def note_issued(self, instr):
        #the cycle controller calls this with each instr returned by issue()
        #keep track of stores to that loads can check against them
        if instr.opcode == "STORE":
            self.stores.append(instr)

    def _load_must_wait(self, station):
        #true if this load must wait because of an older store that is not yet in memory
        load = station.instr
        address = effective_address(station.Vj, station.A) #where this load will read
        for store in self.stores:
            if store.sequence_id >= load.sequence_id:
                continue #a younger store cannot affect this load
            if store.squashed or store.commit_cycle is not None:
                continue #discarded or already written to memory
            if store.address is None or store.address == address:
                return True #unknown addr, or same address: wait
        return False

    def _may_start(self, station, cycle):
        #can this station begin executing in this cycle
        if not station.busy or station.started or station.finished:
            return False
        if station.instr.issue_cycle >= cycle:
            return False #rule 1: not in its own issue cycle
        if not (station.ready_at_issue or station.was_ready):
            return False #rule 2: operands not ready early enough
        if not station.operands_ready():
            return False #safety check
        if station.op == "LOAD" and self._load_must_wait(station):
            return False #rule 3: older store in the way
        return True

    def execute_cycle(self, cycle):
        #run the execution stage for one clock cycle
        #oldest instruction first: an older store that starts this cycle publishes its
        #addr before a younger load is checked against it
        stations = sorted((s for s in self.rs.all_stations() if s.busy), key=lambda s: s.instr.sequence_id)
        for station in stations:
            if station.finished:
                continue #done, waiting for writeback
            if station.started or self._may_start(station, cycle):
                run_cycle(station, cycle, self.memory) #one cycle of work
        #end of cycle: remember who has operands ready, so a result broadcast in this
        #cycle only lets its consumers start in the next cycle
        for station in stations:
            station.was_ready = station.operands_ready()

    def ready_to_write(self, cycle):
        #stations whose execution ended in an earlier cycle, oldest instr first
        #the writeback stage takes the first one (one res per cycle)
        done = [s for s in self.rs.all_stations()
                if s.busy and s.finished and s.instr.finish_cycle < cycle]
        return sorted(done, key=lambda s: s.instr.sequence_id)

