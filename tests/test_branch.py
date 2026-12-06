
import unittest

from src.control.branch import Branch
from src.core.instruction import Instruction


class TestBranch(unittest.TestCase):

    def setUp(self):
        self.branch = Branch()

    def test_predict(self):
        instruction = Instruction(
            pc=5,
            opcode="BEQ",
            text="BEQ R1, R2, 3",
            source1=1,
            source2=2,
            target=8
        )

        result = self.branch.predict(instruction)

        self.assertEqual(result, 6)
        self.assertEqual(instruction.predicted_next_pc, 6)

    def test_beq_taken(self):
        instruction = Instruction(
            pc=5,
            opcode="BEQ",
            text="BEQ R1, R2, 3",
            source1=1,
            source2=2,
            target=8
        )

        instruction.predicted_next_pc = 6

        redirect, next_pc = self.branch.resolve(instruction, 5, 5)

        self.assertTrue(redirect)
        self.assertEqual(next_pc, 8)

    def test_beq_not_taken(self):
        instruction = Instruction(
            pc=5,
            opcode="BEQ",
            text="BEQ R1, R2, 3",
            source1=1,
            source2=2,
            target=8
        )

        instruction.predicted_next_pc = 6

        redirect, next_pc = self.branch.resolve(instruction, 1, 2)

        self.assertFalse(redirect)
        self.assertEqual(next_pc, 6)

    def test_call(self):
        instruction = Instruction(
            pc=5,
            opcode="CALL",
            text="CALL function",
            target=10
        )

        instruction.predicted_next_pc = 6

        redirect, next_pc = self.branch.resolve(instruction)

        self.assertTrue(redirect)
        self.assertEqual(next_pc, 10)

    def test_ret(self):
        instruction = Instruction(
            pc=10,
            opcode="RET",
            text="RET"
        )

        instruction.predicted_next_pc = 11

        redirect, next_pc = self.branch.resolve(instruction, 6)

        self.assertTrue(redirect)
        self.assertEqual(next_pc, 6)

    def test_unsupported_instruction(self):
        instruction = Instruction(
            pc=5,
            opcode="ADD",
            text="ADD R1, R2, R3"
        )

        with self.assertRaises(ValueError):
            self.branch.resolve(instruction, 1, 2)


if __name__ == "__main__":
    unittest.main()
