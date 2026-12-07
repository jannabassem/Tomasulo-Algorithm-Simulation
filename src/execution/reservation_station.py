#reservation stations, an instr waits here until both its source operands are available

from core.constants import POOL_OF, POOL_SIZE

class ReservationStation:
    #one reservation station

    def __init__(self, name, pool):
        self.name = name
        self.pool = pool
        self.clear()

    def clear(self):
        #empty station so it can be reused
        self.busy = False #true while instr occupies station
        self.op = None #operation name
        self.Vj = None #value of source 1
        self.Vk = None #value of source 2
        self.Qj = None #ROB tag still producing source 1 (none = not waiting)
        self.Qk = None #ROB tag still producing source 2
        self.A = None #load/store: the offset first, later the full address
        self.dest = None #ROB tag where this instruction's result will go
        self.instr = None #the instruction object itself
        #execution progress
        self.started = False #has execution begun
        self.remaining = 0 #execution cycles still to go
        self.finished = False #execution done, result waiting to be written?
        self.result = None #the computed result
        self.ready_at_issue = False #were both operands ready the moment it was issued
        self.was_ready = False #were both operands ready at the end of prev cycle

    def fill(self, instr, vj, vk, qj, qk, dest):
        #put an issued instr into this station
        #for each source, issue passes either value (vj/vk) or a tag (qj/qk)
        self.busy = True
        self.op = instr.opcode
        self.instr = instr
        self.Vj = vj
        self.Vk = vk
        self.Qj = qj
        self.Qk = qk
        self.A = instr.immediate #offset for load, store, none for others
        self.dest = dest
        self.ready_at_issue = qj is None and qk is None

    def operands_ready(self):
        #true when no source is still waiting for a producer
        return self.busy and self.Qj is None and self.Qk is None

    def capture(self, tag, value):
        #a result was broadcast with this tag, if we were waiting for it take the value
        if not self.busy:
            return
        if self.Qj == tag: #source 1 was waiting for this producer
            self.Vj = value
            self.Qj = None
        if self.Qk == tag: #source 2 was waiting for this producer
            self.Vk = value
            self.Qk = None

class ReservationStations:
    #all RS grouped into pools
    def __init__(self):
        self.pools = {}
        for pool, size in POOL_SIZE.items():
            #names look like LOAD1, LOAD2, ADD1...
            self.pools[pool] = [ReservationStation(f"{pool}{i+1}", pool) for i in range(size)]

    def find_free(self, opcode):
        #return a free station for this instruction, or None if its pool is full
        #None means issue must stall this cycle (structural hazard)
        for station in self.pools[POOL_OF[opcode]]:
            if not station.busy:
                return station
        return None

    def all_stations(self):
        #list of every station
        return [s for pool in self.pools.values() for s in pool]

    def broadcast(self, tag, value):
        #send a result to every waiting station
        for station in self.all_stations():
            station.capture(tag, value)

    def flush_younger(self, sequence_id):
        #after branch misprediction, empty every station holding an instr that is issued later (younger) then branch with this sequence_id
        for station in self.all_stations():
            if station.busy and station.instr.sequence_id > sequence_id:
                station.clear()