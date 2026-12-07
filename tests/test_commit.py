
import unittest
from unittest.mock import Mock

from src.control.commit import Commit
from src.control.rob import ReorderBuffer
from src.core.instruction import Instruction


class TestCommit(unittest.TestCase):

    def setUp(self):
        self.rob = ReorderBuffer()
        self.register_file = Mock()
        self.memory = Mock()

        self.commit = Commit(
            self.rob,
            self.register_file,
            self.memory
        )

    def create_instruction(self, opcode, destination=None, pc=0):
        return Instruction(
            pc=pc,
            opcode=opcode,
            text=f"{opcode} test",
            destination=destination
        )

    def test_empty_rob(self):
        result = self.commit.commit()

        self.assertIsNone(result)

    def test_not_ready(self):
        instruction = self.create_instruction("ADD", 3)
        self.rob.allocate(instruction)

        result = self.commit.commit()

        self.assertIsNone(result)
        self.assertEqual(self.rob.count, 1)
        self.register_file.write.assert_not_called()

    def test_register_instructions(self):
        opcodes = ["ADD", "SUB", "NOR", "MUL", "LOAD"]

        for opcode in opcodes:
            with self.subTest(opcode=opcode):
                instruction = self.create_instruction(opcode, 3)
                tag = self.rob.allocate(instruction)

                entry = self.rob.get_entry(tag)
                entry.value = 25
                entry.ready = True

                result = self.commit.commit()

                self.assertIs(result, instruction)
                self.register_file.write.assert_called_with(3, 25)
                self.assertEqual(self.rob.count, 0)

                self.register_file.write.reset_mock()

    def test_store(self):
        instruction = self.create_instruction("STORE")
        tag = self.rob.allocate(instruction)

        entry = self.rob.get_entry(tag)
        entry.address = 100
        entry.value = 50
        entry.ready = True

        result = self.commit.commit()

        self.assertIs(result, instruction)
        self.memory.write.assert_called_once_with(100, 50)
        self.assertEqual(self.rob.count, 0)

    def test_call(self):
        instruction = self.create_instruction("CALL", pc=5)
        tag = self.rob.allocate(instruction)

        self.rob.get_entry(tag).ready = True

        result = self.commit.commit()

        self.assertIs(result, instruction)
        self.register_file.write.assert_called_once_with(1, 6)
        self.assertEqual(self.rob.count, 0)

    def test_beq_commit(self):
        instruction = self.create_instruction("BEQ")
        tag = self.rob.allocate(instruction)
        self.rob.get_entry(tag).ready = True

        result = self.commit.commit()

        self.assertIs(result, instruction)
        self.assertEqual(self.rob.count, 0)
        self.register_file.write.assert_not_called()
        self.memory.write.assert_not_called()


if __name__ == "__main__":
    unittest.main()
