"""CP-SAT model for instance FG-46E4D837B1 (the prose brief governs, not the stale data block)."""
import json
from ortools.sat.python import cp_model

INSTANCE = "FG-46E4D837B1"
LINES = ["M1", "M2", "M3", "M4", "M5", "M6"]  # tier 1..6
COST = {  # costs for M1..M6
    "J1": [10,9,12,1,2,12],   "J2": [10,10,10,13,8,3],  "J3": [7,3,9,11,10,7],
    "J4": [3,7,12,8,9,12],    "J5": [13,8,11,8,2,8],    "J6": [10,9,3,9,8,8],
    "J7": [10,9,7,13,13,2],   "J8": [7,8,10,13,7,3],    "J9": [10,7,3,12,9,10],
    "J10": [9,13,12,1,13,12], "J11": [10,10,1,8,8,11],  "J12": [12,1,9,13,12,7],
    "J13": [2,13,9,11,7,10],  "J14": [10,10,13,7,2,11], "J15": [8,9,7,1,11,9],
    "J16": [1,9,9,9,7,13],    "J17": [13,7,8,1,8,9],    "J18": [9,11,8,1,8,11],
}
CLEARED = {  # Section B; Section G keeps J15 cleared for M4
    "J1": "M3 M4 M5 M6", "J2": "M2 M4 M5 M6", "J3": "M2 M3 M5 M6",
    "J4": "M1 M2 M4 M6", "J5": "M1 M5 M6",    "J6": "M3 M5 M6",
    "J7": "M2 M6",       "J8": "M1 M6",       "J9": "M3 M4",
    "J10": "M3 M4",      "J11": "M1 M2 M3 M6","J12": "M1 M2",
    "J13": "M1 M2 M4",   "J14": "M2 M3 M5",   "J15": "M3 M4 M5 M6",
    "J16": "M1 M2 M3 M6","J17": "M1 M2 M4 M6","J18": "M1 M3 M4",
}
SEPARATE = [("J16","J3"), ("J11","J5"), ("J1","J7"), ("J17","J6"), ("J8","J9")]
HIGHER_TIER = [("J4","J12"), ("J13","J14"), ("J13","J5"), ("J16","J2")]

m = cp_model.CpModel()
x = {(j, l): m.NewBoolVar(f"{j}_{l}") for j in COST for l in LINES}
tier = {j: sum((i + 1) * x[j, l] for i, l in enumerate(LINES)) for j in COST}

for j in COST:
    m.AddExactlyOne(x[j, l] for l in LINES)
    for l in LINES:
        if l not in CLEARED[j].split():
            m.Add(x[j, l] == 0)
for l in LINES:
    m.Add(sum(x[j, l] for j in COST) <= 4)        # Section A
    for a, b in SEPARATE:                         # Section C
        m.Add(x[a, l] + x[b, l] <= 1)
for a, b in HIGHER_TIER:                          # Section D
    m.Add(tier[a] < tier[b])
m.Add(sum(x[j, "M1"] for j in COST) == 3)         # Section E2
m.Minimize(sum(COST[j][i] * x[j, l] for j in COST for i, l in enumerate(LINES)))

solver = cp_model.CpSolver()
status = solver.Solve(m)
assert status == cp_model.OPTIMAL, solver.StatusName(status)
assignment = {j: next(l for l in LINES if solver.Value(x[j, l])) for j in COST}
print(json.dumps({"assignment": assignment, "objective": int(solver.ObjectiveValue())}, indent=2))
