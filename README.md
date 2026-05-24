# CPU Process Scheduling Simulator

This project is a Python-based CPU process scheduling simulator for Operating Systems study and experimentation. It implements four common scheduling algorithms, calculates scheduling metrics for each process, and visualizes execution timelines as Gantt charts.

The project can be run in two ways:

- `gui_embedded.py`: a Tkinter desktop GUI with an embedded Matplotlib Gantt chart.
- `scheduler_extended.py`: a command-line menu interface that runs the same scheduling logic.

## Project Goals

- Simulate CPU scheduling behavior for multiple processes.
- Compare scheduling algorithms using waiting time and turnaround time.
- Show process execution order with Gantt charts.
- Demonstrate the effect of optional context switching overhead.
- Provide both GUI and CLI access to the simulator.

## Features

- First-Come, First-Served (FCFS)
- Shortest Job First, non-preemptive (SJF)
- Priority Scheduling, non-preemptive
- Round Robin (RR) with configurable time quantum
- Optional context switch time
- Idle CPU interval support
- Per-process metrics:
  - start time
  - completion time
  - turnaround time
  - waiting time
- Average turnaround time and average waiting time in the GUI
- Matplotlib Gantt chart visualization
- Sample process data included by default
- Manual process input support

## Project Structure

```text
Process Scheduler Project 2/
|-- README.md
|-- gui_embedded.py
|-- scheduler_extended.py
`-- __pycache__/
```

### `scheduler_extended.py`

Contains the core scheduling implementation and the CLI menu.

Important components:

- `Process`: dataclass representing a process.
- `fcfs()`: First-Come, First-Served scheduling.
- `sjf_nonpreemptive()`: Shortest Job First scheduling.
- `priority_nonpreemptive()`: Priority scheduling.
- `round_robin()`: Round Robin scheduling.
- `plot_gantt()`: Matplotlib Gantt chart rendering for the CLI.
- `print_table()`: formatted process results table.
- `sample_processes()`: built-in sample workload.
- `run_menu()`: command-line menu entry point.

### `gui_embedded.py`

Contains the Tkinter GUI that imports and uses the scheduling functions from `scheduler_extended.py`.

GUI capabilities:

- process input text area
- algorithm selector
- Round Robin quantum input
- context switch time input
- results table
- average metric display
- embedded dark-theme Gantt chart

## Requirements

- Python 3.7 or newer
- Tkinter
- Matplotlib

Tkinter is included with most Python installations. Matplotlib is required for Gantt chart rendering.

Install Matplotlib if needed:

```bash
python3 -m pip install matplotlib
```

On this machine, the project was verified with:

```text
Python 3.12.2
Matplotlib 3.10.9
Tkinter available
```

## How to Run

### Run the GUI

```bash
python3 gui_embedded.py
```

The GUI opens a desktop window. The default sample input is already loaded, so you can select an algorithm and click `Run`.

### Run the CLI

```bash
python3 scheduler_extended.py
```

The CLI shows this menu:

```text
==== Scheduler Extended ====
1. FCFS
2. SJF (non-preemptive)
3. Round Robin
4. Priority (non-preemptive)
5. Use sample and run all
6. Manual input
```

After choosing an option, enter the context switch time. Use `0` to disable context switching overhead.

## Input Format

Each process is entered on its own line:

```text
pid arrival burst priority
```

The priority value is optional in some code paths. If it is omitted, the process priority defaults to `0`.

Fields:

- `pid`: unique process ID
- `arrival`: arrival time
- `burst`: CPU burst time
- `priority`: priority value, where a lower number means higher priority

Example:

```text
1 0 5 2
2 1 3 1
3 2 8 4
4 3 6 2
```

This means:

| PID | Arrival | Burst | Priority |
| --- | ------- | ----- | -------- |
| 1   | 0       | 5     | 2        |
| 2   | 1       | 3     | 1        |
| 3   | 2       | 8     | 4        |
| 4   | 3       | 6     | 2        |

## Scheduling Algorithms

### First-Come, First-Served (FCFS)

FCFS runs processes in order of arrival time. If multiple processes arrive at the same time, the lower process ID runs first.

Properties:

- non-preemptive
- simple to understand and implement
- can cause long waits when a large process arrives before shorter ones

### Shortest Job First (SJF)

SJF chooses the available process with the smallest burst time. If tied, it uses arrival time and then process ID.

Properties:

- non-preemptive
- often reduces average waiting time
- requires knowing burst times in advance

### Priority Scheduling

Priority scheduling chooses the available process with the highest priority. In this project, a lower priority number means higher priority. Ties are resolved by arrival time and then process ID.

Properties:

- non-preemptive
- useful when some work should run before other work
- can make low-priority processes wait for a long time

### Round Robin

Round Robin runs processes using a FIFO ready queue and a configurable time quantum. If a process does not finish within its time quantum, it is placed back into the queue.

Properties:

- preemptive
- fair for interactive workloads
- quantum size strongly affects response time and overhead

## Context Switching

All algorithms accept a context switch time.

When context switching is enabled, the simulator inserts a `CS` interval between different processes. This increases total elapsed time and is shown in the Gantt chart.

Set context switch time to `0` to disable it.

## Metrics

### Turnaround Time

```text
turnaround time = completion time - arrival time
```

Turnaround time measures how long the process spent in the system from arrival to completion.

### Waiting Time

For FCFS, SJF, and Priority:

```text
waiting time = start time - arrival time
```

For Round Robin:

```text
waiting time = turnaround time - burst time
```

Round Robin can start and stop a process multiple times, so waiting time is calculated from total turnaround time minus actual CPU burst time.

## Sample Results

Using the sample input and context switch time `0`:

```text
1 0 5 2
2 1 3 1
3 2 8 4
4 3 6 2
```

| Algorithm | Gantt Order | Avg Turnaround | Avg Waiting |
| --------- | ----------- | -------------- | ----------- |
| FCFS | P1, P2, P3, P4 | 11.25 | 5.75 |
| SJF | P1, P2, P4, P3 | 10.75 | 5.25 |
| Priority | P1, P2, P4, P3 | 10.75 | 5.25 |
| Round Robin, q=2 | P1, P2, P3, P1, P4, P2, P3, P1, P4, P3, P4, P3 | 15.25 | 9.75 |

## Example CLI Output

For FCFS with the sample input and no context switch time:

```text
PID | Arrival | Burst | Pri | Start |  Comp |  TAT | Wait
-----------------------------------------------------------
  1 |       0 |     5 |   2 |     0 |     5 |    5 |    0
  2 |       1 |     3 |   1 |     5 |     8 |    7 |    4
  3 |       2 |     8 |   4 |     8 |    16 |   14 |    6
  4 |       3 |     6 |   2 |    16 |    22 |   19 |   13
```

## Notes and Limitations

- SJF and Priority are implemented as non-preemptive algorithms.
- Priority values use the convention `lower number = higher priority`.
- Process input should use integer values.
- The GUI validates basic input format, but it does not deeply validate every scheduling edge case.
- The CLI calls `plt.show()` after plotting, so the chart window may need to be closed before the program continues.

## Educational Use

This project is suitable for demonstrating Operating Systems scheduling concepts, comparing algorithm behavior, and experimenting with how arrival time, burst time, priority, quantum, and context switching affect performance.
# Operating-System-Project
