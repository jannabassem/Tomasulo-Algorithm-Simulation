
from core.parser import parse_program, parse_memory
from processor import Processor


def run_program(program_number):
    print("\n")
    print("=" * 70)
    print(f"RUNNING PROGRAM {program_number}")
    print("=" * 70)

    # Build file paths
    program_path = f"../tests/programs/program{program_number}.asm"
    memory_path = f"../tests/programs/program{program_number}_memory.txt"

    # Parse assembly and initial memory
    program = parse_program(program_path)
    initial_memory = parse_memory(memory_path)

    # Create a fresh processor for this program
    processor = Processor(program, initial_memory)

    # Run simulation
    processor.run()


def main():
    for number in range(1, 4):
        run_program(number)


if __name__ == "__main__":
    main()
