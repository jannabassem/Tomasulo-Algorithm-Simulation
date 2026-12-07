
import unittest
from src.control.writeback import Writeback
from src.control.rob import ReorderBuffer
from src.core.instruction import Instruction


class TestWriteback(unittest.TestCase):

    def setUp(self):
        self.rob = ReorderBuffer()
        self.writeback = Writeback(self.rob)

    def create_instruction(self):
        return Instruction(
            pc=0,
            opcode="ADD",
            text="ADD R1, R2, R3"
        )

    def test_constructor(self):
        self.assertIsNone(self.writeback.cdb)

    def test_write_result(self):
        instruction = self.create_instruction()
        tag = self.rob.allocate(instruction)

        result = self.writeback.write_result(tag, 15)

        self.assertTrue(result)
        self.assertEqual(self.rob.get_entry(tag).value, 15)
        self.assertTrue(self.rob.get_entry(tag).ready)
        self.assertEqual(self.writeback.cdb, (tag, 15))

    def test_cdb_already_occupied(self):
        instruction1 = self.create_instruction()
        instruction2 = self.create_instruction()

        tag1 = self.rob.allocate(instruction1)
        tag2 = self.rob.allocate(instruction2)

        self.writeback.write_result(tag1, 10)

        result = self.writeback.write_result(tag2, 20)

        self.assertFalse(result)
        self.assertIsNone(self.rob.get_entry(tag2).value)
        self.assertFalse(self.rob.get_entry(tag2).ready)

    def test_invalid_tag(self):
        result = self.writeback.write_result(10, 15)

        self.assertFalse(result)
        self.assertIsNone(self.writeback.cdb)

    def test_clear_cdb(self):
        instruction = self.create_instruction()
        tag = self.rob.allocate(instruction)

        self.writeback.write_result(tag, 15)
        self.writeback.clear_cdb()

        self.assertIsNone(self.writeback.cdb)


if __name__ == "__main__":
    unittest.main()
