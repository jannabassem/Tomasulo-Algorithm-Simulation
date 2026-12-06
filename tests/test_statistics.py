
import unittest
from utils.statistics import Statistics


class TestStatistics(unittest.TestCase):

    def setUp(self):
        self.stats = Statistics()

    def test_constructor(self):
        self.assertEqual(self.stats.total_cycles, 0)
        self.assertEqual(self.stats.instructions_committed, 0)
        self.assertEqual(self.stats.branch_predictions, 0)
        self.assertEqual(self.stats.branch_mispredictions, 0)

    def test_update_cycle(self):
        self.stats.update_cycle()
        self.assertEqual(self.stats.total_cycles, 1)

        self.stats.update_cycle()
        self.assertEqual(self.stats.total_cycles, 2)

    def test_record_commit(self):
        self.stats.record_commit()
        self.assertEqual(self.stats.instructions_committed, 1)

        self.stats.record_commit()
        self.assertEqual(self.stats.instructions_committed, 2)

    def test_record_branch_correct_prediction(self):
        self.stats.record_branch(False)

        self.assertEqual(self.stats.branch_predictions, 1)
        self.assertEqual(self.stats.branch_mispredictions, 0)

    def test_record_branch_misprediction(self):
        self.stats.record_branch(True)

        self.assertEqual(self.stats.branch_predictions, 1)
        self.assertEqual(self.stats.branch_mispredictions, 1)

    def test_calculate_ipc(self):
        self.stats.total_cycles = 100
        self.stats.instructions_committed = 80

        self.assertEqual(self.stats.calculate_ipc(), 0.8)

    def test_calculate_ipc_zero_cycles(self):
        self.assertEqual(self.stats.calculate_ipc(), 0)

    def test_calculate_misprediction_rate(self):
        self.stats.branch_predictions = 10
        self.stats.branch_mispredictions = 3

        self.assertEqual(self.stats.calculate_misprediction_rate(), 30)

    def test_calculate_misprediction_rate_zero_branches(self):
        self.assertEqual(self.stats.calculate_misprediction_rate(), 0)


if __name__ == "__main__":
    unittest.main()
