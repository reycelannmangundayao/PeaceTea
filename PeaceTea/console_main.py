# +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
# Team PeaceTea | IT-2107
# Banker's Algorithm - Deadlock Avoidance (console version)
#
# We added comments to highlight the important parts of the code
# and make it easier to follow and understand.
# +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

# INPUT LIMITS
MAX_PROCESSES = 10
MAX_RESOURCES = 10


# NEED MATRIX
# Need = Max - Allocation | Remaining resources needed by each process
def compute_need(max_matrix, allocation):
    need = []
    for i in range(len(max_matrix)):
        row = []
        for j in range(len(max_matrix[i])):
            row.append(max_matrix[i][j] - allocation[i][j])
        need.append(row)
    return need


# AVAILABLE RESOURCES
# Available = Total - Allocated | Resources not yet assigned
def compute_available(total, allocation):
    available = []
    for j in range(len(total)):
        used = 0
        for i in range(len(allocation)):
            used = used + allocation[i][j]
        available.append(total[j] - used)
    return available


# TOTAL ALLOCATED
# Total Allocated = Sum of each column of Allocation
def compute_total_allocation(allocation):
    total_allocated = []
    for j in range(len(allocation[0])):
        used = 0
        for i in range(len(allocation)):
            used = used + allocation[i][j]
        total_allocated.append(used)
    return total_allocated


# RESOURCE COMPUTATION TRACE
# Shows the step-by-step computation of Total Allocated and Available
def trace_total_allocation(total, allocation):
    total_allocated = compute_total_allocation(allocation)
    lines = ["===== HOW AVAILABLE IS COMPUTED =====", "",
             "Step 1: Total Allocated = add up each column of Allocation"]

    for j in range(len(total)):
        parts = []
        for i in range(len(allocation)):
            parts.append(str(allocation[i][j]))
        lines.append("   R%d: %s = %d" % (j, " + ".join(parts), total_allocated[j]))

    lines.append("")
    lines.append("Step 2: Available = Total - Total Allocated")

    for j in range(len(total)):
        lines.append("   R%d: %d - %d = %d" % (j, total[j], total_allocated[j],
                                               total[j] - total_allocated[j]))

    lines.append("")
    return lines


# RESOURCE COMPARISON
# Checks if the requested or needed resources can be accommodated
def is_less_or_equal(a, b):
    for j in range(len(a)):
        if a[j] > b[j]:
            return False
    return True


# RESOURCE FORMAT
# Converts resource values into a readable format
def vec(v):
    return "(" + ", ".join(str(x) for x in v) + ")"


# SAFETY ALGORITHM
# Need <= Work -> Finish Process -> Return Allocation to Work
# All Finish = True -> SAFE | Otherwise -> UNSAFE
def safety_algorithm(available, allocation, need):
    n = len(allocation)
    m = len(available)

    work = available[:]
    finish = [False] * n
    sequence = []
    work_rows = [["Init", "-", vec(work), "-"]]
    steps = ["Work = Available = " + vec(work),
            "Finish = " + str(finish), ""]

    step_no = 1
    found_one = True

    while found_one:
        found_one = False
        for i in range(n):
            if finish[i]:
                continue

            if is_less_or_equal(need[i], work):
                old_work = work[:]
                for j in range(m):
                    work[j] = work[j] + allocation[i][j]

                finish[i] = True
                sequence.append("P" + str(i))
                found_one = True

                steps.append("Check P%d: Need %s <= Work %s ?  YES"
                            % (i, vec(need[i]), vec(old_work)))
                steps.append("     Work = %s + Alloc %s = %s  ->  Finish[P%d] = True"
                            % (vec(old_work), vec(allocation[i]), vec(work), i))
                steps.append("     Finish = " + str(finish))
                work_rows.append([str(step_no), "P" + str(i), vec(work), "True"])
                step_no = step_no + 1
            else:
                steps.append("Check P%d: Need %s <= Work %s ?  NO  -> P%d waits"
                            % (i, vec(need[i]), vec(work), i))

    is_safe = all(finish)
    steps.append("")
    steps.append("Final Finish flags: " + str(finish))
    return is_safe, sequence, work_rows, finish, steps


# RESOURCE REQUEST
# Request <= Need -> Request <= Available
# Temporary Allocation -> Safety Check -> GRANT / WAIT / DENIED
def resource_request(pid, request, available, allocation, need):
    m = len(request)
    lines = ["RESOURCE REQUEST:  P%d requests %s" % (pid, vec(request)), ""]

    if not is_less_or_equal(request, need[pid]):
        lines.append("Step 1: Request %s <= Need %s ?  NO"
                    % (vec(request), vec(need[pid])))
        lines.append("ERROR: P%d asked for more than its maximum claim." % pid)
        return "DENIED", lines, None, None, None

    lines.append("Step 1: Request %s <= Need %s ?  YES"
                % (vec(request), vec(need[pid])))

    if not is_less_or_equal(request, available):
        lines.append("Step 2: Request %s <= Available %s ?  NO"
                    % (vec(request), vec(available)))
        lines.append("Not enough resources right now, so P%d must WAIT." % pid)
        return "WAIT", lines, None, None, None

    lines.append("Step 2: Request %s <= Available %s ?  YES"
                % (vec(request), vec(available)))

    # TEMPORARY ALLOCATION
    # Copies the current state before testing the request
    new_available = available[:]
    new_allocation = [row[:] for row in allocation]
    new_need = [row[:] for row in need]

    for j in range(m):
        new_available[j] = new_available[j] - request[j]
        new_allocation[pid][j] = new_allocation[pid][j] + request[j]
        new_need[pid][j] = new_need[pid][j] - request[j]

    lines.append("")
    lines.append("Step 3: Tentative state (pretend the request is given)")
    lines.append("     Available       = %s" % vec(new_available))
    lines.append("     Allocation[P%d] = %s" % (pid, vec(new_allocation[pid])))
    lines.append("     Need[P%d]       = %s" % (pid, vec(new_need[pid])))

    # TENTATIVE MATRICES
    # Shows the temporary Allocation and Need of every process
    lines.append("     Tentative Allocation (every process):")

    for i in range(len(new_allocation)):
        lines.append("          P%d = %s" % (i, vec(new_allocation[i])))

    lines.append("     Tentative Need (every process):")

    for i in range(len(new_need)):
        lines.append("          P%d = %s" % (i, vec(new_need[i])))

    lines.append("")
    lines.append("Step 4: Run Safety Algorithm on the tentative state")

    result = safety_algorithm(new_available, new_allocation, new_need)

    for s in result[4]:
        lines.append("     " + s)

    # SAFETY RESULT
    # Shows the safety status and safe sequence of the temporary state
    if result[0]:
        lines.append("Safety result: SAFE STATE.  Safe sequence = < " + ", ".join(result[1]) + " >")
    else:
        lines.append("Safety result: UNSAFE STATE.  No safe sequence exists.")

    if result[0]:
        lines.append("Tentative state is SAFE  ->  GRANT the request.")
        return "GRANT", lines, result, new_available, new_need
    else:
        lines.append("Tentative state is UNSAFE  ->  P%d must WAIT (state rolled back)." % pid)
        return "WAIT", lines, result, new_available, new_need


# RESOURCE DATA
# Total, Allocation, and Max
LINE = "=" * 60

total = []
allocation = []
max_matrix = []


# USER INPUT
# Whole-number limits and resource values entered on one line
def read_int(prompt, low, high):
    while True:
        text = input(prompt).strip()

        if text.isdigit() and low <= int(text) <= high:
            return int(text)

        print("   Please type a whole number from %d to %d." % (low, high))


def read_vector(prompt, m):
    while True:
        parts = input(prompt).split()

        if len(parts) != m:
            print("   Please type exactly %d numbers separated by spaces." % m)
            continue

        all_ok = True

        for p in parts:
            if not p.isdigit():
                all_ok = False

        if not all_ok:
            print("   Only whole numbers 0 or higher are allowed.")
            continue

        numbers = []

        for p in parts:
            numbers.append(int(p))

        return numbers


# DATA VALIDATION
# Allocation <= Max | Max <= Total | Total allocated <= Total
def check_data(total, allocation, max_matrix):
    n = len(allocation)
    m = len(total)

    for i in range(n):
        for j in range(m):
            if allocation[i][j] > max_matrix[i][j]:
                return "P%d R%d: Allocation (%d) cannot be bigger than Max (%d)." % (
                    i, j, allocation[i][j], max_matrix[i][j])

            if max_matrix[i][j] > total[j]:
                return "P%d R%d: Max (%d) cannot be bigger than Total (%d)." % (
                    i, j, max_matrix[i][j], total[j])

    available = compute_available(total, allocation)

    for j in range(m):
        if available[j] < 0:
            return "R%d: total allocated is more than the Total (%d)." % (j, total[j])

    return ""


# DISPLAY
# Allocation, Max, Need, and Available
def print_matrix(title, matrix):
    m = len(matrix[0])
    print(title)
    header = "  Process "

    for j in range(m):
        header = header + "  R%-3d" % j

    print(header)

    for i in range(len(matrix)):
        row = "  P%-7d " % i

        for x in matrix[i]:
            row = row + "  %-4d" % x

        print(row)

    print()


def print_state():
    need = compute_need(max_matrix, allocation)
    available = compute_available(total, allocation)

    print("Total     = " + vec(total))
    print()

    print_matrix("ALLOCATION", allocation)
    print_matrix("MAX", max_matrix)
    print_matrix("NEED = MAX - ALLOCATION", need)

    for line in trace_total_allocation(total, allocation):
        print(line)

    print("Total Allocated = column sums of Allocation = " + vec(compute_total_allocation(allocation)))
    print("Available = Total - column sums of Allocation = " + vec(available))
    print()


# WORK / FINISH TABLE
# Tracks process completion and updated Work values
def print_work_table(work_rows):
    print("WORK / FINISH TABLE")
    print("  %-6s %-9s %-18s %s" % ("Step", "Process", "Work", "Finish"))

    for row in work_rows:
        print("  %-6s %-9s %-18s %s" % (row[0], row[1], row[2], row[3]))

    print()


# MENU OPERATIONS
# Enter Data | Load Sample | Show Data | Run Safety | Resource Request
def has_data():
    if len(total) == 0:
        print("\nNo data yet. Choose 1 (Enter new data) or 2 (Load sample data) first.")
        return False

    return True


def enter_data():
    global total, allocation, max_matrix

    print("\n--- ENTER NEW DATA ---")
    n = read_int("Number of processes (1-%d): " % MAX_PROCESSES, 1, MAX_PROCESSES)
    m = read_int("Number of resource types (1-%d): " % MAX_RESOURCES, 1, MAX_RESOURCES)
    print("Type %d numbers separated by spaces for each line." % m)

    new_total = read_vector("Total resources: ", m)

    print("Allocation matrix:")
    new_allocation = []

    for i in range(n):
        new_allocation.append(read_vector("  P%d: " % i, m))

    print("Max matrix:")
    new_max = []

    for i in range(n):
        new_max.append(read_vector("  P%d: " % i, m))

    error = check_data(new_total, new_allocation, new_max)

    if error != "":
        print("\nOOPS! " + error)
        print("The data was NOT saved. Please enter it again.")
        return

    total = new_total
    allocation = new_allocation
    max_matrix = new_max
    print("\nData saved.")


# SAMPLE SELECTION
# Loads and runs a predefined Safety or Resource-Request scenario
def load_sample():
    global total, allocation, max_matrix

    while True:
        print("\n" + LINE)
        print("  LOAD SAMPLE DATA")
        print(LINE)
        print("  1. Safe State Sample")
        print("  2. Unsafe State Sample")
        print("  3. GRANT Request Sample")
        print("  4. WAIT Request Sample (Insufficient Resources)")
        print("  5. WAIT Request Sample (Unsafe State)")
        print("  6. DENIED Request Sample")
        print("  7. Back to Main Menu")

        choice = read_int("\nSelect sample type: ", 1, 7)

        if choice == 7:
            return

        # UNSAFE STATE SAMPLE
        if choice == 2:
            total = [1, 1, 1]

            allocation = [
                [1, 0, 0],
                [0, 1, 0],
                [0, 0, 1]
            ]

            max_matrix = [
                [1, 1, 0],
                [0, 1, 1],
                [1, 0, 1]
            ]

            print("\nUnsafe state sample loaded (3 processes, 3 resource types).")
            run_safety()
            continue

        # SAFE STATE SAMPLE AND RESOURCE REQUEST SAMPLES
        total = [10, 5, 7]

        allocation = [
            [0, 1, 0],
            [2, 0, 0],
            [3, 0, 2],
            [2, 1, 1],
            [0, 0, 2]
        ]

        max_matrix = [
            [7, 5, 3],
            [3, 2, 2],
            [9, 0, 2],
            [2, 2, 2],
            [4, 3, 3]
        ]

        print("\nSample data loaded (5 processes, 3 resource types).")

        if choice == 1:
            run_safety()

        elif choice == 3:
            run_sample_request(1, [1, 0, 2])

        elif choice == 4:
            run_sample_request(0, [0, 4, 0])

        elif choice == 5:
            run_sample_request(4, [3, 3, 0])

        elif choice == 6:
            run_sample_request(1, [2, 0, 0])


# SAMPLE RESOURCE REQUEST
# Runs a predefined request using the existing Resource-Request Algorithm
def run_sample_request(pid, request):
    need = compute_need(max_matrix, allocation)
    available = compute_available(total, allocation)

    decision, lines, result, new_available, new_need = \
        resource_request(pid, request, available, allocation, need)

    print("\n" + LINE + "\nRESOURCE-REQUEST ALGORITHM\n" + LINE)
    print_state()

    for line in lines:
        print("  " + line)

    print()

    if result is not None:
        print("Work / Finish table of the TENTATIVE state:")
        print_work_table(result[2])

    print("DECISION: " + decision)


def show_data():
    if not has_data():
        return

    print("\n" + LINE + "\nCURRENT DATA\n" + LINE)
    print_state()


def run_safety():
    if not has_data():
        return

    need = compute_need(max_matrix, allocation)
    available = compute_available(total, allocation)

    is_safe, sequence, work_rows, finish, steps = \
        safety_algorithm(available, allocation, need)

    print("\n" + LINE + "\nBANKER'S SAFETY ALGORITHM\n" + LINE)
    print_state()
    print("STEP-BY-STEP TRACE")

    for line in steps:
        print("  " + line)

    print()
    print_work_table(work_rows)

    if is_safe:
        print("RESULT: SAFE STATE")
        print("Safe sequence: < " + ", ".join(sequence) + " >")
        print("Sir Gerald regained his angel form! Deadlock avoided.")

    else:
        stuck = []

        for i in range(len(finish)):
            if not finish[i]:
                stuck.append("P" + str(i))

        print("RESULT: UNSAFE STATE")
        print("These processes can never finish: " + ", ".join(stuck))
        print("Sir Gerald turned into a devil... deadlock is possible.")


def check_request():
    if not has_data():
        return

    n = len(allocation)
    m = len(total)

    print("\n--- RESOURCE REQUEST ---")

    pid = read_int("Requesting process number (0-%d): P" % (n - 1), 0, n - 1)
    request = read_vector("Request vector (%d numbers): " % m, m)

    need = compute_need(max_matrix, allocation)
    available = compute_available(total, allocation)

    decision, lines, result, new_available, new_need = \
        resource_request(pid, request, available, allocation, need)

    print("\n" + LINE + "\nRESOURCE-REQUEST ALGORITHM\n" + LINE)

    for line in lines:
        print("  " + line)

    print()

    if result is not None:
        print("Work / Finish table of the TENTATIVE state:")
        print_work_table(result[2])

    print("DECISION: " + decision)


# MAIN MENU
# Program flow and user selections until Exit
def main():
    while True:
        print("\n" + LINE)
        print("  DEADLOCK MONSTER - BANKER'S ALGORITHM (console version)")
        print(LINE)
        print("  1. Enter new data")
        print("  2. Load sample data")
        print("  3. Show current data")
        print("  4. Run Safety Algorithm")
        print("  5. Resource Request")
        print("  6. Exit")

        choice = read_int("\nSelect option: ", 1, 6)

        if choice == 1:
            enter_data()

        elif choice == 2:
            load_sample()

        elif choice == 3:
            show_data()

        elif choice == 4:
            run_safety()

        elif choice == 5:
            check_request()

        else:
            print("Goodbye! Stay safe from deadlocks.")
            break


main()