from src.control.branch import Branch
from src.instruction import Instruction

branch = Branch()

instruction = Instruction(
    pc=5,
    opcode="BEQ",
    text="BEQ R1, R2, 3",
    source1=1,
    source2=2,
    target=8
)