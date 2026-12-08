
import tkinter as tk
from tkinter import ttk, messagebox

from processor import Processor
from core.parser import parse_program, parse_memory


class TomasuloGUI:

    STAGES = ["Commit", "Writeback", "Execute", "Issue"]

    STAGE_EXPLANATIONS = {
        "Commit": """
COMMIT STAGE

The Commit stage retires the oldest instruction in the Reorder Buffer (ROB).

WHAT HAPPENS?
1. The processor checks the instruction at the head of the ROB.
2. It checks whether the instruction is ready.
3. If it is ready, its result becomes permanent.
4. Register or memory updates are applied when appropriate.
5. The ROB entry is removed.

WHY?
Instructions can execute out of order, but they must commit in program
order. This preserves the correct program state.
""",

        "Writeback": """
WRITEBACK STAGE

The Writeback stage broadcasts the results of completed instructions.

WHAT HAPPENS?
1. The processor checks for completed instructions.
2. The result is placed in the corresponding ROB entry.
3. The result is broadcast through the Common Data Bus (CDB).
4. Reservation stations waiting for that ROB tag receive the value.
5. Their waiting tags are cleared.

WHY?
The CDB allows dependent instructions to receive their operands
without the producing instruction writing directly into them.
""",

        "Execute": """
EXECUTE STAGE

The Execute stage performs the actual operation.

WHAT HAPPENS?
1. The processor checks the reservation stations.
2. It finds instructions whose operands are ready.
3. It checks whether the required functional unit is available.
4. The instruction begins execution.
5. The functional unit performs the operation.
6. When execution finishes, the result becomes ready for Writeback.

WHY?
Instructions do not have to execute in program order.
An instruction can execute as soon as its operands and functional
unit are available.
""",

        "Issue": """
ISSUE STAGE

The Issue stage takes the next instruction from the program.

WHAT HAPPENS?
1. The processor reads the next instruction.
2. It finds an available reservation station.
3. It allocates an entry in the ROB.
4. It checks the Register Status table for source operands.
5. If an operand is available, its value is stored in Vj or Vk.
6. If an operand is not ready, its ROB tag is stored in Qj or Qk.
7. The destination register is associated with the new ROB tag.

WHY?
Register renaming avoids false dependencies and allows independent
instructions to execute while other instructions are waiting.
"""
    }

    def __init__(self, root):
        self.root = root
        self.root.title("Tomasulo Algorithm - Educational Simulator")
        self.root.geometry("1250x750")
        self.root.minsize(1150, 750)

        self.processor = None
        self.program_number = tk.StringVar(value="1")

        self.stage_index = 0
        self.total_steps = 0

        self.create_widgets()

    # =========================================================
    # GUI LAYOUT
    # =========================================================

    def create_widgets(self):

        title = ttk.Label(
            self.root,
            text="Tomasulo Algorithm Simulator",
            font=("Arial", 22, "bold")
        )
        title.pack(pady=(12, 3))

        subtitle = ttk.Label(
            self.root,
            text="Interactive step-by-step explanation of out-of-order execution",
            font=("Arial", 11)
        )
        subtitle.pack(pady=(0, 10))

        self.create_controls()
        self.create_progress_panel()
        self.create_main_area()

    def create_controls(self):

        controls = ttk.Frame(self.root)
        controls.pack(fill="x", padx=12, pady=8)

        ttk.Label(
            controls,
            text="Select Program:"
        ).pack(side="left", padx=5)

        selector = ttk.Combobox(
            controls,
            textvariable=self.program_number,
            values=["1", "2", "3"],
            state="readonly",
            width=5
        )
        selector.pack(side="left", padx=5)

        ttk.Button(
            controls,
            text="Load Program",
            command=self.load_program
        ).pack(side="left", padx=5)

        ttk.Button(
            controls,
            text="Next Step",
            command=self.step_stage
        ).pack(side="left", padx=5)

        ttk.Button(
            controls,
            text="Run Cycle",
            command=self.run_cycle
        ).pack(side="left", padx=5)

        ttk.Button(
            controls,
            text="Run All",
            command=self.run_all
        ).pack(side="left", padx=5)

        ttk.Button(
            controls,
            text="Reset",
            command=self.reset
        ).pack(side="left", padx=5)

    def create_progress_panel(self):

        frame = ttk.LabelFrame(
            self.root,
            text="Simulation Progress"
        )
        frame.pack(fill="x", padx=12, pady=5)

        top = ttk.Frame(frame)
        top.pack(fill="x", padx=10, pady=8)

        self.cycle_label = ttk.Label(
            top,
            text="Cycle: 0",
            font=("Arial", 12, "bold")
        )
        self.cycle_label.pack(side="left", padx=10)

        self.stage_label = ttk.Label(
            top,
            text="Current stage: Not started",
            font=("Arial", 12, "bold")
        )
        self.stage_label.pack(side="left", padx=20)

        self.step_label = ttk.Label(
            top,
            text="Overall stage step: 0",
            font=("Arial", 12, "bold")
        )
        self.step_label.pack(side="left", padx=20)

        self.status_label = ttk.Label(
            frame,
            text="Load a program to begin.",
            font=("Arial", 10)
        )
        self.status_label.pack(
            anchor="w",
            padx=20,
            pady=(0, 8)
        )

        stage_frame = ttk.Frame(frame)
        stage_frame.pack(
            fill="x",
            padx=10,
            pady=(0, 10)
        )

        self.stage_boxes = []

        for i, stage in enumerate(self.STAGES):

            box = tk.Label(
                stage_frame,
                text=f"{i + 1}. {stage}",
                font=("Arial", 10, "bold"),
                relief="groove",
                padx=10,
                pady=7,
                bg="#e5e7eb",
                fg="#111827"
            )

            box.pack(
                side="left",
                fill="x",
                expand=True,
                padx=3
            )

            self.stage_boxes.append(box)

    def create_main_area(self):

        main = ttk.PanedWindow(
            self.root,
            orient="horizontal"
        )
        main.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=8
        )

        left = ttk.Frame(main)
        right = ttk.Frame(main)

        main.add(left, weight=3)
        main.add(right, weight=2)

        self.create_processor_tables(left)
        self.create_learning_panel(right)

    # =========================================================
    # TABLES
    # =========================================================

    def create_processor_tables(self, parent):

        tables = ttk.Frame(parent)
        tables.pack(fill="both", expand=True)

        self.register_table = self.create_table(
            tables,
            "Register File",
            ["Register", "Value"],
            0, 0
        )

        self.status_table = self.create_table(
            tables,
            "Register Status",
            ["Register", "ROB Tag"],
            0, 1
        )

        self.rs_table = self.create_table(
            tables,
            "Reservation Stations",
            ["Name", "Busy", "Op", "Vj", "Vk", "Qj", "Qk"],
            1, 0
        )

        self.rob_table = self.create_table(
            tables,
            "Reorder Buffer",
            ["Tag", "Instruction", "Value", "Address", "Ready"],
            1, 1
        )

        self.memory_table = self.create_table(
            tables,
            "Memory",
            ["Address", "Value"],
            2, 0
        )

        self.stats_label = ttk.Label(
            tables,
            text="Statistics will appear here.",
            justify="left",
            font=("Arial", 10)
        )
        self.stats_label.grid(
            row=2,
            column=1,
            sticky="nw",
            padx=8,
            pady=8
        )

        # Instruction Timeline
        self.timeline_table = self.create_table(
            tables,
            "Instruction Timeline",
            [
                "Seq",
                "Instruction",
                "Issue",
                "Start",
                "Finish",
                "Writeback",
                "Commit",
                "Status"
            ],
            3, 0
        )

        # Make the timeline span both columns.
        self.timeline_table.master.grid_configure(
            columnspan=2
        )

        tables.columnconfigure(0, weight=1)
        tables.columnconfigure(1, weight=1)

        tables.rowconfigure(0, weight=1)
        tables.rowconfigure(1, weight=2)
        tables.rowconfigure(2, weight=1)
        tables.rowconfigure(3, weight=2)

    def create_table(self, parent, title, columns, row, column):

        frame = ttk.LabelFrame(
            parent,
            text=title
        )

        frame.grid(
            row=row,
            column=column,
            sticky="nsew",
            padx=5,
            pady=5
        )

        table = ttk.Treeview(
            frame,
            columns=columns,
            show="headings",
            height=7
        )

        for col in columns:

            table.heading(
                col,
                text=col
            )

            table.column(
                col,
                width=90,
                anchor="center"
            )

        scrollbar_y = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=table.yview
        )

        scrollbar_x = ttk.Scrollbar(
            frame,
            orient="horizontal",
            command=table.xview
        )

        table.configure(
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )

        table.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        scrollbar_y.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        scrollbar_x.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        return table

    # =========================================================
    # LEARNING PANEL
    # =========================================================

    def create_learning_panel(self, parent):

        frame = ttk.LabelFrame(
            parent,
            text="Step-by-Step Explanation"
        )

        frame.pack(
            fill="both",
            expand=True
        )

        self.explanation = tk.Text(
            frame,
            wrap="word",
            font=("Arial", 11),
            padx=12,
            pady=12,
            height=25
        )

        scrollbar = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=self.explanation.yview
        )

        self.explanation.configure(
            yscrollcommand=scrollbar.set
        )

        self.explanation.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.set_explanation(
            "WELCOME TO THE TOMASULO EDUCATIONAL SIMULATOR!\n\n"
            "Load one of the example programs to begin.\n\n"
            "Use Next Step to execute one processor stage at a time.\n\n"
            "Use Run Cycle to complete the remaining stages of the "
            "current cycle.\n\n"
            "Use Run All to finish the entire program.\n\n"
            "The four stages are:\n"
            "1. Commit\n"
            "2. Writeback\n"
            "3. Execute\n"
            "4. Issue\n\n"
            "The Instruction Timeline records the lifecycle of "
            "every issued instruction."
        )

    # =========================================================
    # LOAD AND RESET
    # =========================================================

    def load_program(self):

        try:

            number = self.program_number.get()

            program_path = (
                f"../tests/programs/program{number}.asm"
            )

            memory_path = (
                f"../tests/programs/program{number}_memory.txt"
            )

            program = parse_program(program_path)
            initial_memory = parse_memory(memory_path)

            self.processor = Processor(
                program,
                initial_memory
            )

            self.stage_index = 0
            self.total_steps = 0

            self.update_display()
            self.update_stage_visuals()

            self.status_label.config(
                text="Program loaded successfully."
            )

            self.stage_label.config(
                text="Next stage: Commit"
            )

            self.set_explanation(
                f"PROGRAM {number} LOADED\n\n"
                "The processor has been initialized.\n\n"
                "The Register File contains the initial register values.\n"
                "The Memory table contains the initial memory values.\n"
                "The Reorder Buffer is empty because no instructions "
                "have been issued yet.\n"
                "The Reservation Stations are also empty.\n\n"
                "The processor is ready to begin.\n\n"
                "Click Next Step to start with the Commit stage."
            )

        except Exception as error:

            messagebox.showerror(
                "Loading Error",
                str(error)
            )

    def reset(self):

        if self.processor is None:
            return

        self.load_program()

    # =========================================================
    # STAGE EXECUTION
    # =========================================================

    def start_new_cycle(self):

        if self.processor.finished():
            return False

        self.processor.cycle += 1
        self.processor.stats.update_cycle()

        return True

    def step_stage(self):

        if self.processor is None:

            messagebox.showwarning(
                "No Program",
                "Load a program first."
            )
            return

        if self.processor.finished() and self.stage_index == 0:

            self.status_label.config(
                text="Program finished."
            )
            return

        # Start a new clock cycle before Commit.
        if self.stage_index == 0:

            if not self.start_new_cycle():
                return

        stage = self.STAGES[self.stage_index]

        before = self.take_snapshot()

        try:

            if stage == "Commit":

                self.processor.commit_stage()

            elif stage == "Writeback":

                self.processor.writeback_stage()

            elif stage == "Execute":

                self.processor.execute_stage()

            elif stage == "Issue":

                self.processor.issue_stage()

                # Clear the CDB at the end of the cycle.
                self.processor.writeback.clear_cdb()

            after = self.take_snapshot()

            # Increment only after the stage succeeds.
            self.total_steps += 1

            self.update_display()

            explanation = self.build_stage_explanation(
                stage,
                before,
                after
            )

            self.set_explanation(explanation)

            self.stage_label.config(
                text=f"Current stage: {stage}"
            )

            self.status_label.config(
                text=f"Completed {stage}."
            )

            # Advance to the next stage.
            self.stage_index += 1

            if self.stage_index == 4:

                self.stage_index = 0

                if self.processor.finished():

                    self.stage_label.config(
                        text="All stages completed"
                    )

                    self.status_label.config(
                        text="Program finished."
                    )

                else:

                    self.stage_label.config(
                        text="Next stage: Commit"
                    )

            self.update_progress_labels()
            self.update_stage_visuals()

        except Exception as error:

            messagebox.showerror(
                "Simulation Error",
                str(error)
            )

    def run_cycle(self):

        if self.processor is None:

            messagebox.showwarning(
                "No Program",
                "Load a program first."
            )
            return

        if self.processor.finished() and self.stage_index == 0:

            self.status_label.config(
                text="Program finished."
            )
            return

        # Complete the remaining stages of the current cycle.
        # If no stage has been executed yet, run all four stages.

        while True:

            if self.processor.finished() and self.stage_index == 0:
                break

            self.step_stage()

            if self.stage_index == 0:
                break

        if self.processor.finished():

            self.status_label.config(
                text="Program finished."
            )

    def run_all(self):

        if self.processor is None:

            messagebox.showwarning(
                "No Program",
                "Load a program first."
            )
            return

        try:

            maximum_steps = 400000

            while not self.processor.finished():

                self.step_stage()

                if self.total_steps > maximum_steps:

                    raise RuntimeError(
                        "Maximum step limit exceeded."
                    )

            self.update_display()
            self.update_progress_labels()

            self.stage_label.config(
                text="Execution complete"
            )

            self.status_label.config(
                text="Program finished."
            )

            self.set_explanation(
                self.get_final_explanation()
            )

        except Exception as error:

            messagebox.showerror(
                "Simulation Error",
                str(error)
            )

    # =========================================================
    # SNAPSHOTS
    # =========================================================

    def take_snapshot(self):

        p = self.processor

        snapshot = {
            "registers": [],
            "status": [],
            "stations": [],
            "rob": [],
            "memory": []
        }

        for i, value in enumerate(p.registers.values):

            snapshot["registers"].append(
                f"R{i} = {value}"
            )

        for i, tag in enumerate(p.status.tags):

            snapshot["status"].append(
                f"R{i} = {tag if tag is not None else '-'}"
            )

        for station in p.rs.all_stations():

            snapshot["stations"].append(
                f"{station.name}: "
                f"Busy={station.busy}, "
                f"Op={station.op}, "
                f"Vj={station.Vj}, "
                f"Vk={station.Vk}, "
                f"Qj={station.Qj}, "
                f"Qk={station.Qk}, "
                f"Remaining={getattr(station, 'remaining', None)}, "
                f"Finished={getattr(station, 'finished', None)}"
            )

        for i in range(p.rob.count):

            tag = (p.rob.head + i) % p.rob.capacity
            entry = p.rob.entries[tag]

            if entry is not None:

                snapshot["rob"].append(
                    f"ROB {tag}: "
                    f"{entry.instruction.text}, "
                    f"Value={entry.value}, "
                    f"Address={entry.address}, "
                    f"Ready={entry.ready}"
                )

        for address, value in sorted(p.memory.words.items()):

            snapshot["memory"].append(
                f"Memory[{address}] = {value}"
            )

        return snapshot

    def get_changes(self, before, after):

        changes = []

        labels = {
            "registers": "REGISTER FILE",
            "status": "REGISTER STATUS",
            "stations": "RESERVATION STATIONS",
            "rob": "REORDER BUFFER",
            "memory": "MEMORY"
        }

        for section, label in labels.items():

            old_items = set(before[section])
            new_items = set(after[section])

            removed = old_items - new_items
            added = new_items - old_items

            if removed or added:

                changes.append(f"\n{label} CHANGES:")

                for item in sorted(removed):
                    changes.append(f"  - {item}")

                for item in sorted(added):
                    changes.append(f"  + {item}")

        if not changes:

            changes.append(
                "\nNo visible table values changed during this stage."
            )

        return "\n".join(changes)

    # =========================================================
    # INSTRUCTION TIMELINE
    # =========================================================

    def update_timeline(self):

        self.clear_table(self.timeline_table)

        if self.processor is None:
            return

        for instruction in self.processor.issued_instructions:

            if instruction.squashed:

                status = "SQUASHED"

            elif instruction.commit_cycle is not None:

                status = "COMMITTED"

            elif instruction.write_cycle is not None:

                status = "WRITTEN BACK"

            elif instruction.finish_cycle is not None:

                status = "EXECUTED"

            elif instruction.start_cycle is not None:

                status = "EXECUTING"

            elif instruction.issue_cycle is not None:

                status = "ISSUED"

            else:

                status = "PENDING"

            self.timeline_table.insert(
                "",
                "end",
                values=(
                    instruction.sequence_id,
                    instruction.text,
                    self.format_cycle(instruction.issue_cycle),
                    self.format_cycle(instruction.start_cycle),
                    self.format_cycle(instruction.finish_cycle),
                    self.format_cycle(instruction.write_cycle),
                    self.format_cycle(instruction.commit_cycle),
                    status
                )
            )

    def format_cycle(self, cycle):

        if cycle is None:
            return "-"

        return cycle

    # =========================================================
    # EXPLANATIONS
    # =========================================================

    def build_stage_explanation(self, stage, before, after):

        explanation = (
            f"OVERALL STAGE STEP: {self.total_steps}\n"
            f"CLOCK CYCLE: {self.processor.cycle}\n"
            f"CURRENT STAGE: {stage}\n\n"
        )

        explanation += self.STAGE_EXPLANATIONS[stage]

        explanation += "\n"
        explanation += "=" * 45
        explanation += "\nWHAT CHANGED IN THIS STEP?\n"

        explanation += self.get_changes(
            before,
            after
        )

        explanation += (
            "\n\nThe tables show the processor state after "
            "this stage has completed."
        )

        return explanation

    def get_final_explanation(self):

        p = self.processor

        return (
            "PROGRAM COMPLETED!\n\n"
            f"Total stage steps executed: {self.total_steps}\n"
            f"Total clock cycles: {p.stats.total_cycles}\n"
            f"Instructions committed: "
            f"{p.stats.instructions_committed}\n"
            f"IPC: {p.stats.calculate_ipc():.3f}\n"
            f"Branch misprediction rate: "
            f"{p.stats.calculate_misprediction_rate():.2f}%\n\n"
            "WHAT DO THESE NUMBERS MEAN?\n\n"
            "Total stage steps:\n"
            "The number of individual Commit, Writeback, Execute, "
            "and Issue stage executions performed by the simulator.\n\n"
            "Total clock cycles:\n"
            "The number of clock cycles used by the simulation.\n\n"
            "Instructions committed:\n"
            "The number of instructions that successfully completed "
            "and became part of the permanent processor state.\n\n"
            "IPC:\n"
            "Instructions Per Cycle. It measures the average number "
            "of instructions committed per clock cycle.\n\n"
            "Branch misprediction rate:\n"
            "The percentage of resolved branch predictions that "
            "were incorrect.\n\n"
            "The Instruction Timeline shows when each instruction "
            "was issued, executed, written back, and committed."
        )

    def set_explanation(self, text):

        self.explanation.configure(state="normal")

        self.explanation.delete(
            "1.0",
            "end"
        )

        self.explanation.insert(
            "1.0",
            text
        )

        self.explanation.configure(state="disabled")
        self.explanation.see("1.0")

    # =========================================================
    # PROGRESS DISPLAY
    # =========================================================

    def update_progress_labels(self):

        if self.processor is None:
            return

        self.cycle_label.config(
            text=f"Cycle: {self.processor.cycle}"
        )

        self.step_label.config(
            text=f"Overall stage step: {self.total_steps}"
        )

    def update_stage_visuals(self):

        for i, box in enumerate(self.stage_boxes):

            if i < self.stage_index:

                box.config(
                    bg="#16a34a",
                    fg="white"
                )

            elif i == self.stage_index:

                box.config(
                    bg="#2563eb",
                    fg="white"
                )

            else:

                box.config(
                    bg="#e5e7eb",
                    fg="#111827"
                )

        if self.stage_index == 0:

            for box in self.stage_boxes:

                box.config(
                    bg="#e5e7eb",
                    fg="#111827"
                )

    # =========================================================
    # UPDATE TABLES
    # =========================================================

    def clear_table(self, table):

        for item in table.get_children():
            table.delete(item)

    def update_display(self):

        if self.processor is None:
            return

        p = self.processor

        tables = [
            self.register_table,
            self.status_table,
            self.rs_table,
            self.rob_table,
            self.memory_table,
            self.timeline_table
        ]

        for table in tables:
            self.clear_table(table)

        # Register File
        for i, value in enumerate(p.registers.values):

            self.register_table.insert(
                "",
                "end",
                values=(f"R{i}", value)
            )

        # Register Status
        for i, tag in enumerate(p.status.tags):

            self.status_table.insert(
                "",
                "end",
                values=(
                    f"R{i}",
                    tag if tag is not None else "-"
                )
            )

        # Reservation Stations
        for station in p.rs.all_stations():

            self.rs_table.insert(
                "",
                "end",
                values=(
                    station.name,
                    station.busy,
                    station.op or "-",
                    station.Vj,
                    station.Vk,
                    station.Qj,
                    station.Qk
                )
            )

        # Reorder Buffer
        for i in range(p.rob.count):

            tag = (p.rob.head + i) % p.rob.capacity
            entry = p.rob.entries[tag]

            if entry is not None:

                self.rob_table.insert(
                    "",
                    "end",
                    values=(
                        tag,
                        entry.instruction.text,
                        entry.value,
                        entry.address,
                        entry.ready
                    )
                )

        # Memory
        for address, value in sorted(p.memory.words.items()):

            self.memory_table.insert(
                "",
                "end",
                values=(address, value)
            )

        # Instruction Timeline
        self.update_timeline()

        # Statistics
        self.stats_label.config(
            text=(
                "SIMULATION STATISTICS\n\n"
                f"Total cycles: {p.stats.total_cycles}\n"
                f"Committed instructions: "
                f"{p.stats.instructions_committed}\n"
                f"IPC: {p.stats.calculate_ipc():.3f}\n"
                f"Branch misprediction: "
                f"{p.stats.calculate_misprediction_rate():.2f}%"
            )
        )

        self.update_progress_labels()


if __name__ == "__main__":

    root = tk.Tk()
    app = TomasuloGUI(root)
    root.mainloop()
