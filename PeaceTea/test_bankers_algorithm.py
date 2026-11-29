# +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
#  Team PeaceTea | IT-2107
#  Banker's Algorithm - Automated Tests
#
#  This file checks the functions in bankers_algorithm.py without
#  opening the GUI.
#
#  Run: python test_bankers_algorithm.py
#  Displays PASS or FAIL for each test, including expected and actual
#  results.
# +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

from bankers_algorithm import (compute_need, compute_available,
                               safety_algorithm, resource_request)

# textbook example (same data as the LOAD SAMPLE button)
TOTAL = [10, 5, 7]
ALLOCATION = [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]]
MAX = [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]]

passed = 0
failed = 0


def check(test_name, expected, actual):
    global passed, failed
    if expected == actual:
        print("PASS  " + test_name)
        passed = passed + 1
    else:
        print("FAIL  " + test_name)
        failed = failed + 1
    print("      expected: " + str(expected))
    print("      actual:   " + str(actual))


# ---------- Test 1: Need and Available ----------
need = compute_need(MAX, ALLOCATION)
available = compute_available(TOTAL, ALLOCATION)
check("Test 1a - Need = Max - Allocation",
      [[7, 4, 3], [1, 2, 2], [6, 0, 0], [0, 1, 1], [4, 3, 1]], need)
check("Test 1b - Available = Total - column sums",
      [3, 3, 2], available)

# ---------- Test 2: Safe state ----------
is_safe, sequence, work_rows, finish, steps = safety_algorithm(available, ALLOCATION, need)
check("Test 2 - Safe state and safe sequence",
      (True, ["P1", "P3", "P4", "P0", "P2"]), (is_safe, sequence))

# ---------- Test 3: Unsafe state ----------
unsafe_max = [[7, 5, 3], [3, 5, 2], [9, 0, 2], [2, 4, 2], [4, 3, 3]]
unsafe_need = compute_need(unsafe_max, ALLOCATION)
is_safe, sequence, work_rows, finish, steps = safety_algorithm(available, ALLOCATION, unsafe_need)
check("Test 3 - Unsafe state (P0, P1, P2 can never finish)",
      (False, [False, False, False, True, True]), (is_safe, finish))

# ---------- Test 4: Resource requests ----------
decision = resource_request(1, [1, 0, 2], available, ALLOCATION, need)[0]
check("Test 4a - P1 requests (1, 0, 2)", "GRANT", decision)

decision = resource_request(4, [3, 3, 0], available, ALLOCATION, need)[0]
check("Test 4b - P4 requests (3, 3, 0), tentative state unsafe", "WAIT", decision)

decision = resource_request(0, [4, 0, 0], available, ALLOCATION, need)[0]
check("Test 4c - P0 requests (4, 0, 0), more than Available", "WAIT", decision)

decision = resource_request(1, [2, 0, 0], available, ALLOCATION, need)[0]
check("Test 4d - P1 requests (2, 0, 0), more than its Need", "DENIED", decision)

print()
print("RESULT: %d passed, %d failed" % (passed, failed))
