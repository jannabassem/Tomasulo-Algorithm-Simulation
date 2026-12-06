class Writeback:
    def __init__(self,rob):
        self.rob = rob
        self.cdb = None
    def write_result(self,tag,value):
        if self.cdb is not None:
            return False
        entry = self.rob.get_entry(tag)
        if entry is not None:
                entry.value = value
                entry.ready = True 
                self.cdb = (tag,value)
                return True
        return False
    def clear_cdb(self):
         self.cdb = None

    