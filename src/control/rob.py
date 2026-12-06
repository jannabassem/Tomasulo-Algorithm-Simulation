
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
    def add_entry(self, instruction):
        if self.is_full():
            return False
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



class ROBEntry:
    def __init__(self, instruction):
        self.instruction = instruction
        self.value = None
        self.address = None
        self.ready = False

        