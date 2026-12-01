# +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
#  Team PeaceTea | IT-2107
#  Banker's Algorithm - Deadlock Avoidance
#
#  This program implements the Banker's Algorithm to manage resource
#  allocation, check system safety, and process resource requests.
#  It contains the core computations used by our program.
#
# +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

# Computing the remaining resources needed by each process
def compute_need(max_matrix, allocation):
    need = []
    for i in range(len(max_matrix)):
        row = []
        for j in range(len(max_matrix[i])):
            row.append(max_matrix[i][j] - allocation[i][j])
        need.append(row)
    return need


# Computing the resources still available in the system
def compute_available(total, allocation):
    available = []
    for j in range(len(total)):
        used = 0
        for i in range(len(allocation)):
            used = used + allocation[i][j]
        available.append(total[j] - used)
    return available


# Computing the total allocated resources of all processes
def compute_total_allocation(allocation):
    total_allocated = []
    for j in range(len(allocation[0])):
        used = 0
        for i in range(len(allocation)):
            used = used + allocation[i][j]
        total_allocated.append(used)
    return total_allocated


# Shows the step-by-step computation of Total Allocated and Available resources
def trace_total_allocation(total, allocation):
    total_allocated = compute_total_allocation(allocation)
    lines = ["===== HOW AVAILABLE IS COMPUTED =====", "",
             "Step 1: Total Allocated = add up each column of Allocation"]

    for j in range(len(total)):
        parts = []
        for i in range(len(allocation)):
            parts.append(str(allocation[i][j]))
        lines.append("   R%d: %s = %d"
                    % (j, " + ".join(parts), total_allocated[j]))

    lines.append("")
    lines.append("Step 2: Available = Total - Total Allocated")

    for j in range(len(total)):
        lines.append("   R%d: %d - %d = %d"
                    % (j, total[j], total_allocated[j],
                       total[j] - total_allocated[j]))

    lines.append("")
    return lines


# Checking if the requested or needed resources are within the available amount
def is_less_or_equal(a, b):
    for j in range(len(a)):
        if a[j] > b[j]:
            return False
    return True


# Formats resource values into a readable format.
def vec(v):
    return "(" + ", ".join(str(x) for x in v) + ")"


# Determines whether all processes can finish without causing a deadlock.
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

# Keep scanning the processes while we are still able to finish one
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


# Checks whether a process request can be granted, must wait, or should be denied.
def resource_request(pid, request, available, allocation, need):
    m = len(request)
    lines = ["RESOURCE REQUEST:  P%d requests %s" % (pid, vec(request)), ""]

    # Step 1: Request <= Need ?
    if not is_less_or_equal(request, need[pid]):
        lines.append("Step 1: Request %s <= Need %s ?  NO"
                    % (vec(request), vec(need[pid])))
        lines.append("ERROR: P%d asked for more than its maximum claim." % pid)
        return "DENIED", lines, None, None, None
    lines.append("Step 1: Request %s <= Need %s ?  YES"
                % (vec(request), vec(need[pid])))

    # Step 2: Request <= Available ?
    if not is_less_or_equal(request, available):
        lines.append("Step 2: Request %s <= Available %s ?  NO"
                    % (vec(request), vec(available)))
        lines.append("Not enough resources right now, so P%d must WAIT." % pid)
        return "WAIT", lines, None, None, None
    lines.append("Step 2: Request %s <= Available %s ?  YES"
                % (vec(request), vec(available)))

    # Step 3: Creating a temporary resource allocation to check the request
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

    # Shows the temporary allocation of every process
    lines.append("     Tentative Allocation (every process):")
    for i in range(len(new_allocation)):
        lines.append("          P%d = %s" % (i, vec(new_allocation[i])))

    # Shows the remaining resources needed by every process
    lines.append("     Tentative Need (every process):")
    for i in range(len(new_need)):
        lines.append("          P%d = %s" % (i, vec(new_need[i])))

    lines.append("")
    lines.append("Step 4: Run Safety Algorithm on the tentative state")

    result = safety_algorithm(new_available, new_allocation, new_need)
    for s in result[4]:
        lines.append("     " + s)

    # Displays the safety result and safe sequence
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