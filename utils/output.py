
def print_instruction_table(instructions):
    print("\n========== INSTRUCTION TIMELINE ==========\n")

    # Print the column headings
    print(f"{'Instruction':<25}{'Issue':>8}{'Start':>8}{'Finish':>8}{'Write':>8}{'Commit':>8}")
    print("-" * 65)

    # Print each instruction and its cycle information
    for instruction in instructions:

        issue = instruction.issue_cycle
        start = instruction.start_cycle
        finish = instruction.finish_cycle
        write = instruction.write_cycle
        commit = instruction.commit_cycle

        # Display '-' when a cycle value is missing
        issue = "-" if issue is None else issue
        start = "-" if start is None else start
        finish = "-" if finish is None else finish
        write = "-" if write is None else write
        commit = "-" if commit is None else commit

        print(
            f"{instruction.text:<25}"
            f"{issue:>8}"
            f"{start:>8}"
            f"{finish:>8}"
            f"{write:>8}"
            f"{commit:>8}"
        )


def print_statistics(statistics):
    print("\n========== SIMULATION STATISTICS ==========\n")

    print(f"Total cycles: {statistics.total_cycles}")
    print(f"Instructions committed: {statistics.instructions_committed}")
    print(f"IPC: {statistics.calculate_ipc():.3f}")
    print(f"Branch misprediction rate: {statistics.calculate_misprediction_rate():.2f}%")
