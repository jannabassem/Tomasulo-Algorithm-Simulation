
import unittest
from src.control.rob import ReorderBuffer, ROBEntry
from src.core.instruction import Instruction


class TestROB(unittest.TestCase):

    def setUp(self):
        self.rob = ReorderBuffer()

    def create_instruction(self, pc):
        return Instruction(
            pc=pc,
            opcode="ADD",
            text="ADD R1, R2, R3"
        )

    def test_constructor(self):
        self.assertEqual(self.rob.capacity, 8)
        self.assertEqual(self.rob.count, 0)
        self.assertEqual(self.rob.head, 0)
        self.assertEqual(self.rob.tail, 0)
        self.assertTrue(self.rob.is_empty())
        self.assertFalse(self.rob.is_full())

    def test_allocate(self):
        instruction = self.create_instruction(0)

        tag = self.rob.allocate(instruction)

        self.assertEqual(tag, 0)
        self.assertEqual(instruction.rob_tag, 0)
        self.assertEqual(self.rob.count, 1)

    def test_allocate_full(self):
        for i in range(8):
            self.rob.allocate(self.create_instruction(i))

        self.assertTrue(self.rob.is_full())

        result = self.rob.allocate(self.create_instruction(8))

        self.assertIsNone(result)
        self.assertEqual(self.rob.count, 8)

    def test_get_head(self):
        instruction = self.create_instruction(0)
        self.rob.allocate(instruction)

        entry = self.rob.get_head()

        self.assertIsNotNone(entry)
        self.assertIs(entry.instruction, instruction)

    def test_get_entry(self):
        instruction = self.create_instruction(0)
        tag = self.rob.allocate(instruction)

        entry = self.rob.get_entry(tag)

        self.assertIsNotNone(entry)
        self.assertIs(entry.instruction, instruction)

    def test_get_invalid_entry(self):
        self.assertIsNone(self.rob.get_entry(10))

    def test_remove_head(self):
        instruction = self.create_instruction(0)
        self.rob.allocate(instruction)

        removed = self.rob.remove_head()

        self.assertIs(removed.instruction, instruction)
        self.assertEqual(self.rob.count, 0)
        self.assertTrue(self.rob.is_empty())

    def test_remove_empty(self):
        self.assertIsNone(self.rob.remove_head())

    def test_circular_behavior(self):
        for i in range(8):
            self.rob.allocate(self.create_instruction(i))

        self.rob.remove_head()

        new_instruction = self.create_instruction(8)
        tag = self.rob.allocate(new_instruction)

        self.assertEqual(tag, 0)
        self.assertEqual(new_instruction.rob_tag, 0)


if __name__ == "__main__":
    unittest.main()
