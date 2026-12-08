class Statistics:
    def __init__(self):
        self.total_cycles = 0
        self.instructions_committed = 0
        self.branch_predictions = 0
        self.branch_mispredictions= 0

    def update_cycle(self):
        self.total_cycles = self.total_cycles + 1

    def record_commit(self):
        self.instructions_committed = self.instructions_committed + 1

    def record_branch(self,mispredicted):
        self.branch_predictions = self.branch_predictions + 1
        if mispredicted is True:
            self.branch_mispredictions = self.branch_mispredictions + 1

    def calculate_ipc(self):
        if self.total_cycles == 0:
            return 0
        IPC = self.instructions_committed / self.total_cycles
        return IPC

    def calculate_misprediction_rate(self):
        if self.branch_predictions == 0:
            return 0
        misprediction_rate = (self.branch_mispredictions / self.branch_predictions) * 100
        return misprediction_rate