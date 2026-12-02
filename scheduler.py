"""
CPU Scheduling Simulator (console based)
=========================================
Algorithms : FCFS, SJF (non-preemptive), SRTF (preemptive SJF),
             Priority Scheduling (preemptive or non-preemptive)

Computed per process:
    CT  = completion time
    TAT = CT  - AT
    WT  = TAT - BT
    RT  = first start time - AT

Conventions:
    * Times are non-negative integers (1 time unit = 1 simulation tick).
    * A SMALLER priority number means a HIGHER priority (1 is the highest).
    * Tie-breaking rule (chosen by the user when entering data):
        1) Earlier arrival time, then input order   (default)
        2) Smaller process ID (alphanumeric order)

Run:  python scheduler.py   (then pick an algorithm from the menu)
"""

import re
import sys

IDLE = "IDLE"
LINE_WIDTH = 78


# --------------------------------------------------------------------------
# Data model
# --------------------------------------------------------------------------
class Process:
    def __init__(self, pid, at, bt, priority, order):
        self.pid = pid
        self.at = at
        self.bt = bt
        self.priority = priority
        self.order = order  # input order, used for tie-breaking
        self.reset()

    def reset(self):
        self.remaining = self.bt
        self.start = None   # first time the CPU was given to the process
        self.ct = None

    @property
    def tat(self):
        return self.ct - self.at

    @property
    def wt(self):
        return self.tat - self.bt

    @property
    def rt(self):
        return self.start - self.at


# --------------------------------------------------------------------------
# Input helpers + validation
# --------------------------------------------------------------------------
def natural_key(text):
    """Sort 'P2' before 'P10'."""
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", text)]


def ask_int(prompt, minimum, maximum=None):
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print("  ! Please enter a whole number.")
            continue
        if value < minimum or (maximum is not None and value > maximum):
            rng = f">= {minimum}" if maximum is None else f"between {minimum} and {maximum}"
            print(f"  ! Value must be {rng}.")
            continue
        return value


def ask_choice(prompt, options):
    while True:
        raw = input(prompt).strip().lower()
        if raw in options:
            return raw
        print(f"  ! Please choose one of: {', '.join(options)}")


def read_processes():
    # Ask for the number of processes and limit the input to a reasonable range.
    n = ask_int("Number of processes (1-20): ", 1, 20)
    procs, used = [], set()
    print("\nEnter details for each process.")
    print("(Priority: smaller number = higher priority)\n")
    for i in range(n):
        print(f"--- Process #{i + 1} ---")
        # Keep asking until a non-empty, unique process ID is entered.
        while True:
            pid = input("  Process ID (e.g. P1): ").strip()
            if not pid:
                print("  ! Process ID cannot be empty.")
            elif pid.upper() in used:
                print("  ! Duplicate Process ID.")
            else:
                break
        used.add(pid.upper())
        # Store numeric values after validating that they are in range.
        at = ask_int("  Arrival time (>= 0): ", 0)
        bt = ask_int("  Burst time   (>= 1): ", 1)
        pr = ask_int("  Priority     (>= 0): ", 0)
        procs.append(Process(pid, at, bt, pr, i))
    return procs


# --------------------------------------------------------------------------
# Scheduling engine
# --------------------------------------------------------------------------
def make_tiebreak(rule):
    if rule == "pid":
        return lambda p: (natural_key(p.pid), p.order)
    return lambda p: (p.at, p.order)


def simulate(processes, key_fn, preemptive):
    """
    Tick-by-tick simulation.
      key_fn(p)   -> sort key; the process with the smallest key is chosen.
      preemptive  -> if False, a running process keeps the CPU until it ends.
    Returns the timeline as a list of (start, end, label) segments.
    """
    for p in processes:
        p.reset()

    # Advance one CPU tick at a time until every process has completed.
    time, done, running = 0, 0, None
    n = len(processes)
    ticks = []  # label executed at every time unit

    while done < n:
        # Find only processes that have arrived and still need CPU time.
        ready = [p for p in processes if p.at <= time and p.remaining > 0]
        if not ready:                       # CPU idle until next arrival
            ticks.append(IDLE)
            time += 1
            running = None
            continue

        # Non-preemptive algorithms keep the current process until it finishes.
        if not preemptive and running is not None and running.remaining > 0:
            current = running               # keep going, no preemption
        else:
            current = min(ready, key=key_fn)
        running = current

        # Record the first start time once, then reduce the process burst.
        if current.start is None:
            current.start = time
        current.remaining -= 1
        ticks.append(current.pid)
        time += 1

        # Mark completion when no CPU time remains for this process.
        if current.remaining == 0:
            current.ct = time
            done += 1
            running = None

    # Merge identical consecutive ticks into one segment for the Gantt chart.
    timeline = []
    for t, label in enumerate(ticks):
        if timeline and timeline[-1][2] == label:
            timeline[-1] = (timeline[-1][0], t + 1, label)
        else:
            timeline.append((t, t + 1, label))
    return timeline


def run_fcfs(procs, tb):
    return simulate(procs, lambda p: (p.at, tb(p)), False)


def run_sjf(procs, tb):
    return simulate(procs, lambda p: (p.bt, tb(p)), False)


def run_srtf(procs, tb):
    return simulate(procs, lambda p: (p.remaining, tb(p)), True)


def run_priority(procs, tb, preemptive):
    return simulate(procs, lambda p: (p.priority, tb(p)), preemptive)


# --------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------
def print_gantt(timeline):
    """Draw the Gantt chart, wrapping to LINE_WIDTH columns."""
    cells = []
    for s, e, label in timeline:
        width = max(len(label) + 2, len(str(e)) + 1, 5)
        cells.append((s, e, label.center(width), width))

    rows, cur, cur_w = [], [], 1
    for c in cells:
        if cur and cur_w + c[3] + 1 > LINE_WIDTH:
            rows.append(cur)
            cur, cur_w = [], 1
        cur.append(c)
        cur_w += c[3] + 1
    if cur:
        rows.append(cur)

    print("Gantt chart:")
    for row in rows:
        border = "+" + "+".join("-" * c[3] for c in row) + "+"
        body = "|" + "|".join(c[2] for c in row) + "|"
        times = str(row[0][0])
        marks = ""
        pos = 0
        # time labels sit under each '|' boundary
        marks = str(row[0][0])
        for c in row:
            pos += c[3] + 1
            target = pos
            label = str(c[1])
            marks = marks.ljust(target - len(label) + 1) if len(marks) < target - len(label) + 1 else marks
            marks += label
        print(border)
        print(body)
        print(border)
        print(marks)
    print()


def print_table(procs, show_priority=False):
    head = f"{'PID':<8}{'AT':>5}{'BT':>5}"
    if show_priority:
        head += f"{'Prio':>6}"
    head += f"{'CT':>6}{'TAT':>6}{'WT':>6}{'RT':>6}"
    print(head)
    print("-" * len(head))
    for p in sorted(procs, key=lambda x: natural_key(x.pid)):
        row = f"{p.pid:<8}{p.at:>5}{p.bt:>5}"
        if show_priority:
            row += f"{p.priority:>6}"
        row += f"{p.ct:>6}{p.tat:>6}{p.wt:>6}{p.rt:>6}"
        print(row)
    print("-" * len(head))


def averages(procs):
    n = len(procs)
    return (sum(p.tat for p in procs) / n,
            sum(p.wt for p in procs) / n,
            sum(p.rt for p in procs) / n)


def report(name, procs, timeline, show_priority=False):
    print("=" * LINE_WIDTH)
    print(f"  {name}")
    print("=" * LINE_WIDTH)
    print_gantt(timeline)
    print_table(procs, show_priority)
    a_tat, a_wt, a_rt = averages(procs)
    print(f"Average TAT = {a_tat:.2f}")
    print(f"Average WT  = {a_wt:.2f}")
    print(f"Average RT  = {a_rt:.2f}")
    busy = sum(e - s for s, e, l in timeline if l != IDLE)
    total = timeline[-1][1] - timeline[0][0]
    print(f"CPU utilization = {busy / total * 100:.1f}%\n")
    return a_tat, a_wt, a_rt


def print_comparison(results):
    print("=" * LINE_WIDTH)
    print("  COMPARISON SUMMARY")
    print("=" * LINE_WIDTH)
    head = f"{'Algorithm':<32}{'Avg TAT':>10}{'Avg WT':>10}{'Avg RT':>10}"
    print(head)
    print("-" * len(head))
    for name, (t, w, r) in results.items():
        print(f"{name:<32}{t:>10.2f}{w:>10.2f}{r:>10.2f}")
    print("-" * len(head))

    def best(idx):
        low = min(v[idx] for v in results.values())
        return [k for k, v in results.items() if abs(v[idx] - low) < 1e-9], low

    for idx, label in enumerate(("turnaround time", "waiting time", "response time")):
        names, low = best(idx)
        print(f"Lowest average {label:<16}: {', '.join(names)} ({low:.2f})")

    print("\nNotes:")
    print(" - SRTF is provably optimal for average waiting time among these")
    print("   algorithms, but it causes frequent context switches and can starve")
    print("   long jobs.")
    print(" - FCFS is simple and fair by arrival order, but short jobs may wait")
    print("   behind a long one (convoy effect).")
    print(" - Non-preemptive SJF lowers waiting time vs. FCFS but needs burst")
    print("   time estimates and can starve long jobs.")
    print(" - Priority scheduling favors important jobs; low-priority jobs may")
    print("   starve unless aging is used.\n")


# --------------------------------------------------------------------------
# Menu (case-based selection)
# --------------------------------------------------------------------------
def show_input(procs, rule):
    print("\nCurrent input data:")
    print(f"{'PID':<8}{'AT':>5}{'BT':>5}{'Prio':>6}")
    for p in procs:
        print(f"{p.pid:<8}{p.at:>5}{p.bt:>5}{p.priority:>6}")
    print(f"Tie-break rule: {'arrival time, then input order' if rule == 'arrival' else 'smaller process ID'}\n")


def choose_rule():
    print("\nTie-breaking rule (used when the scheduling criterion is equal):")
    print("  1) Earlier arrival time, then input order")
    print("  2) Smaller process ID")
    return "arrival" if ask_choice("Choose [1/2]: ", ("1", "2")) == "1" else "pid"


def ask_priority_mode():
    print("\nPriority scheduling mode:")
    print("  1) Non-preemptive")
    print("  2) Preemptive")
    return ask_choice("Choose [1/2]: ", ("1", "2")) == "2"


def priority_label(preemptive):
    return f"Priority ({'Preemptive' if preemptive else 'Non-preemptive'})"


def run_one(case, procs, tb, preemptive=None):
    """Run a single algorithm selected by `case` and print its report."""
    show_priority = False
    if case == "1":
        name, timeline = "FCFS", run_fcfs(procs, tb)
    elif case == "2":
        name, timeline = "SJF (Non-preemptive)", run_sjf(procs, tb)
    elif case == "3":
        name, timeline = "SRTF (Preemptive)", run_srtf(procs, tb)
    else:  # case "4": Priority
        if preemptive is None:
            preemptive = ask_priority_mode()
        show_priority = True
        name = priority_label(preemptive)
        timeline = run_priority(procs, tb, preemptive)
    print()
    return name, report(name, procs, timeline, show_priority)


def run_all(procs, tb):
    preemptive = ask_priority_mode()
    print()
    results = {}
    for case in ("1", "2", "3", "4"):
        name, res = run_one(case, procs, tb, preemptive)
        results[name] = res
    print_comparison(results)


def print_menu():
    print("=" * LINE_WIDTH)
    print("  MAIN MENU")
    print("=" * LINE_WIDTH)
    print("  1) FCFS  (First Come, First Served)")
    print("  2) SJF   (Shortest Job First, non-preemptive)")
    print("  3) SRTF  (Shortest Remaining Time First, preemptive)")
    print("  4) Priority Scheduling (you choose preemptive / non-preemptive)")
    print("  5) Run ALL algorithms and compare")
    print("  6) Enter / change process data")
    print("  7) Change tie-breaking rule")
    print("  8) Show current input data")
    print("  0) Exit")


def main():
    print("=" * LINE_WIDTH)
    print("  CPU SCHEDULING SIMULATOR  -  FCFS | SJF | SRTF | PRIORITY")
    print("=" * LINE_WIDTH)
    # The program now accepts only the process details entered by the user.
    procs = read_processes()
    # Choose how equal scheduling criteria should be resolved.
    rule = choose_rule()
    show_input(procs, rule)

    while True:
        print_menu()
        case = ask_choice("Select an option [0-8]: ", tuple("012345678"))
        # Build the selected tie-breaking function once for the current menu action.
        tb = make_tiebreak(rule)

        if case in ("1", "2", "3", "4"):
            run_one(case, procs, tb)
        elif case == "5":
            run_all(procs, tb)
        elif case == "6":
            # Replace the current process list with a newly entered list.
            procs = read_processes()
            show_input(procs, rule)
        elif case == "7":
            # Change tie-breaking without changing the process list.
            rule = choose_rule()
            show_input(procs, rule)
        elif case == "8":
            show_input(procs, rule)
        else:  # "0"
            print("\nThank you for using the CPU Scheduling Simulator. Goodbye!")
            break
        input("Press Enter to return to the menu...")
        print()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram terminated.")
        sys.exit(0)
