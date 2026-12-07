
class ReorderBuffer:
    def __init__(self):
        self.capacity = 8
        self.entries = [None]*8
        self.head = 0
        self.tail = 0
        self.count = 0

    def is_full(self):
        if self.count >= self.capacity:
            return True
        return False

    def is_empty(self):
        if self.count == 0:
            return True
        return False
    def allocate(self, instruction):
        if self.is_full():
            return None
        tag = self.tail
        entry = ROBEntry(instruction)
        self.entries[tag] = entry
        instruction.rob_tag = tag
        self.tail = (self.tail +1) % self.capacity
        self.count = self.count +1
        return tag
    def get_head(self):
        if self.is_empty():
            return None
        return self.entries[self.head]
    def remove_head(self):
        if self.is_empty():
            return None
        removed_entry = self.entries[self.head]
        self.entries[self.head] = None
        self.head = (self.head + 1) % self.capacity
        self.count = self.count - 1
        return removed_entry
    def get_entry(self,tag):
        if tag not in range(self.capacity):
            return None
        if self.entries[tag] is None:
            return None
        return self.entries[tag]

    def flush_younger(self, sequence_id):
        removed = []
        first_younger = self.count

        for i in range(self.count):
            tag = (self.head + 1) % self.capacity
            entry = self.entries[tag]
            if entry.instruction.sequence_id > sequence_id:
                first_younger = i
                break
        for i in range(first_younger, self.count):
            tag = (self.head + i) % self.capacity
            entry = self.entries[tag]
            if entry is not None:
                entry.instruction.squashed = True
                removed.append(entry)
            self.entries[tag] = None

        self.count = first_younger
        self.tail = (self.head + self.count) % self.capacity
        return removed



class ROBEntry:
    def __init__(self, instruction):
        self.instruction = instruction
        self.value = None
        self.address = None
        self.ready = False

        