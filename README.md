# CPU Scheduling Simulator

A Python console application that simulates and compares four CPU
scheduling approaches: **First Come, First Served (FCFS)**, **Shortest
Job First (SJF)**, **Shortest Remaining Time First (SRTF)**, and
**Priority Scheduling**.

The simulator accepts process details from the user, builds a CPU
execution timeline, displays a Gantt chart, calculates scheduling
metrics, and can run all algorithms for comparison.

## Features

-   Supports FCFS, non-preemptive SJF, preemptive SRTF, and preemptive
    or non-preemptive Priority Scheduling.
-   Accepts up to 20 processes per input set.
-   Validates process IDs and numeric inputs.
-   Allows two tie-breaking rules:
    1.  Earlier arrival time, then input order (default).
    2.  Smaller process ID (alphanumeric/natural order, so `P2` comes
        before `P10`).
-   Displays a Gantt chart and a per-process results table.
-   Calculates average turnaround, waiting, and response times, plus CPU
    utilization.
-   Provides a comparison summary when all algorithms are run.

## Requirements

-   Python 3.7 or later is recommended.
-   No third-party packages are required. The program uses Python's
    standard library (`re` and `sys`).

## Getting Started

### 1. Save the program

Save the supplied Python source file as:

``` text
scheduler.py
```

### 2. Open a terminal

Change to the directory containing `scheduler.py`.

For example, on Windows:

``` powershell
cd path\to\your\folder
```

On macOS or Linux:

``` bash
cd /path/to/your/folder
```

### 3. Run the program

``` bash
python scheduler.py
```

If your system uses `python3` to launch Python, run:

``` bash
python3 scheduler.py
```

The program displays the CPU Scheduling Simulator title and asks you to
enter process information. After the initial data and tie-breaking rule
are entered, the main menu appears.

## Input Guide

At startup, enter the number of processes and then the details for each
process.

  -----------------------------------------------------------------------
  Input                   Meaning                 Valid input
  ----------------------- ----------------------- -----------------------
  Number of processes     How many processes to   Whole number from 1 to
                          simulate                20

  Process ID (PID)        Unique label for a      Non-empty and unique;
                          process, such as `P1`   IDs are compared
                                                  without regard to case
                                                  for duplicate checking

  Arrival Time (AT)       Time when the process   Whole number greater
                          becomes ready for the   than or equal to 0
                          CPU                     

  Burst Time (BT)         Total CPU time required Whole number of at
                          by the process          least 1

  Priority                Scheduling priority of  Whole number greater
                          the process             than or equal to 0
  -----------------------------------------------------------------------

**Priority convention:** a smaller priority number means a higher
priority. For example, priority `1` is higher than priority `3`.

The program asks you to select a tie-breaking rule after process entry:

-   **Option 1 --- Arrival time, then input order:** among processes
    with equal scheduling criteria, the earlier arrival time is
    preferred; if arrival times are also equal, the process entered
    first is preferred.
-   **Option 2 --- Smaller process ID:** among processes with equal
    scheduling criteria, the alphanumerically smaller process ID is
    preferred. Numeric portions are ordered naturally (for example, `P2`
    before `P10`).

The tie-breaking rule is used whenever the algorithm's main selection
criterion is equal.

### Example input

This is an illustrative three-process data set:

  Process ID     Arrival Time   Burst Time   Priority
  ------------ -------------- ------------ ----------
  P1                        0            5          2
  P2                        1            3          1
  P3                        2            1          3

Enter the values when prompted; do not enter the table itself.

## Main Menu

After the initial setup, the program displays these choices:

  -----------------------------------------------------------------------
  Menu option                         Action
  ----------------------------------- -----------------------------------
  `1`                                 Run FCFS

  `2`                                 Run SJF (non-preemptive)

  `3`                                 Run SRTF (preemptive)

  `4`                                 Run Priority Scheduling; then
                                      choose preemptive or non-preemptive
                                      mode

  `5`                                 Run all four algorithms and compare
                                      their results

  `6`                                 Enter or replace the process data

  `7`                                 Change the tie-breaking rule

  `8`                                 Show the current process data and
                                      tie-breaking rule

  `0`                                 Exit the program
  -----------------------------------------------------------------------

After an algorithm finishes, press **Enter** when prompted to return to
the main menu.

Changing process data replaces the current process list. Changing the
tie-breaking rule keeps the current process data.

## Scheduling Algorithms

### 1. FCFS --- First Come, First Served

Processes are selected in arrival-time order. Once a process starts, it
continues until its burst time is completed.

-   **Type:** Non-preemptive
-   **Selection criterion:** Earliest arrival time; ties use the
    selected tie-breaking rule.

### 2. SJF --- Shortest Job First

When the CPU is available to select a process, the ready process with
the shortest total burst time is selected. Once started, it runs to
completion.

-   **Type:** Non-preemptive
-   **Selection criterion:** Shortest burst time; ties use the selected
    tie-breaking rule.

### 3. SRTF --- Shortest Remaining Time First

At each simulation tick, the ready process with the least remaining CPU
time is selected. A newly arrived process can take the CPU if its
remaining time is shorter than that of the currently running process.

-   **Type:** Preemptive
-   **Selection criterion:** Shortest remaining burst time; ties use the
    selected tie-breaking rule.

### 4. Priority Scheduling

The ready process with the highest priority is selected. Remember that a
**smaller priority number represents a higher priority**.

When you choose menu option `4`, the program asks for a mode:

-   **Option 1 --- Non-preemptive:** the selected process keeps the CPU
    until it completes.
-   **Option 2 --- Preemptive:** the CPU may switch to a newly ready
    process with a higher priority.

Ties in priority use the selected tie-breaking rule.

### 5. Run All and Compare

Menu option `5` runs FCFS, SJF, SRTF, and Priority Scheduling using the
same process data and tie-breaking rule. You choose the Priority
Scheduling mode once; that mode is used for the Priority run in the
comparison.

The program then prints a comparison table and identifies the lowest
average turnaround, waiting, and response time. If algorithms tie for a
lowest average, all tied algorithms are shown.

## Understanding the Output

Each algorithm report contains a Gantt chart, a process metrics table,
average metrics, and CPU utilization.

### Gantt chart

The Gantt chart shows which process uses the CPU during each time
interval.

-   Each labeled block represents a process.
-   `IDLE` means no process was ready to run during that interval.
-   The time markers below the chart show the start and end of each
    block.
-   A process appearing in more than one block has been interrupted and
    resumed later (preemption).

### Process results table

  -----------------------------------------------------------------------
  Column                              Meaning
  ----------------------------------- -----------------------------------
  `PID`                               Process ID

  `AT`                                Arrival Time --- when the process
                                      enters the ready queue

  `BT`                                Burst Time --- total CPU time
                                      required

  `Prio`                              Priority value; displayed for
                                      Priority Scheduling reports

  `CT`                                Completion Time --- time when the
                                      process finishes

  `TAT`                               Turnaround Time --- total time from
                                      arrival to completion

  `WT`                                Waiting Time --- total time spent
                                      waiting for the CPU

  `RT`                                Response Time --- time from arrival
                                      until the process first gets the
                                      CPU
  -----------------------------------------------------------------------

The program calculates the metrics as follows:

``` text
CT  = completion time
TAT = CT - AT
WT  = TAT - BT
RT  = first start time - AT
```

All times are measured in simulation ticks. The program uses
whole-number, non-negative time inputs (except burst time, which must be
at least 1).

### Average metrics

The report displays:

-   **Average TAT:** the mean turnaround time of all processes.
-   **Average WT:** the mean waiting time of all processes.
-   **Average RT:** the mean response time of all processes.

Lower averages generally indicate less time spent in the corresponding
measure. Consider all three metrics when comparing algorithms because an
algorithm that performs well on one measure may not perform best on
another.

### CPU utilization

CPU utilization is the percentage of the simulated elapsed time during
which the CPU was executing a process:

``` text
CPU utilization = (busy CPU time / total elapsed time) × 100
```

`IDLE` intervals count as elapsed time but not busy CPU time. The result
is displayed as a percentage.

### Comparison summary

When option `5` is selected, the summary compares the algorithms'
average TAT, WT, and RT. The lowest average for each metric is
identified separately. This means there may be a different
best-performing algorithm for each metric.

The program also prints general notes about trade-offs, including the
convoy effect in FCFS and the possibility of starvation in SJF, SRTF,
and Priority Scheduling.

## Input Validation and Notes

-   The number of processes must be between 1 and 20.
-   Process IDs cannot be blank or duplicated. Duplicate checking is
    case-insensitive.
-   Arrival time and priority must be whole numbers greater than or
    equal to 0.
-   Burst time must be a whole number of at least 1.
-   Menu and mode selections must match one of the displayed choices.
-   If a value is invalid, the program displays a message and asks for
    it again.
-   If the CPU has no ready process, the simulator records an `IDLE`
    interval and advances time until a process arrives.
-   The simulator advances one time unit (one tick) at a time.
-   The program can be stopped with `Ctrl+C`; it then prints a
    termination message.

## Example Workflow

1.  Run `python scheduler.py`.
2.  Enter `3` when asked for the number of processes.
3.  Enter the PID, arrival time, burst time, and priority for each
    process.
4.  Choose tie-breaking option `1` or `2`.
5.  At the main menu, choose an algorithm such as `3` for SRTF, or
    choose `5` to run all algorithms.
6.  If running Priority Scheduling, choose the preemptive or
    non-preemptive mode when prompted.
7.  Review the Gantt chart, process table, averages, and CPU
    utilization.
8.  Press Enter to return to the menu, then choose another option or `0`
    to exit.

## Limitations

-   This is a console-based simulator; it does not provide a graphical
    interface.
-   It models CPU scheduling using one CPU and discrete simulation
    ticks.
-   It does not model context-switch overhead.
-   Priority aging is not implemented, so low-priority processes may
    wait for a long time.
-   The program uses the process information entered during the current
    run; it does not describe a file-based process import or save
    feature.

## Project File

``` text
.
└── scheduler.py
```

## License

No license is specified in the supplied source file. Add a license file
and update this section if you intend to distribute the project under a
particular license.
