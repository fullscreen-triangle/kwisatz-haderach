"""Chapter 02 figure: what it costs a project to close its contracts with no coordinator.

The book's model of Enthalpy's step rule, at scale. N holders, 20 contracts. Each holder holds
something on each contract's position with probability p (and answers it once, as a node does).
A node looks at a contract only if the position's state has changed since its last `rest`; where
it has nothing to add, it rests on the state it saw. A round ends when every node has stepped,
and the run stops after the first round that adds nothing, as the demonstration's loop does.

Two schedules: sequential (nodes step one after another and each sees what the ones before it
appended, as in the demonstration) and synchronous (every node reads the same state at the start
of a round). The derivation in the chapter gives, per contract with a >= 1 answers,
    sequential:  rests = N + (holders with nothing to add that step before the last answerer)
    synchronous: rests = 2N - a
and 3 rounds; with no answer, N rests and 2 rounds. The script checks both against simulation.
Standard library only; fixed seeds.
"""
import csv
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
M = 20


def simulate(n, p, schedule, rng):
    holds = [[rng.random() < p for _ in range(n)] for _ in range(M)]
    order = list(range(n))
    rng.shuffle(order)
    version = [0] * M          # the state of each position: how many non-rest acts bear on it
    rested = [[None] * n for _ in range(M)]
    answered = [[False] * n for _ in range(M)]
    answers = rests = 0
    for rnd in range(1, 50):
        added = 0
        start = list(version)
        for h in order:
            for c in range(M):
                seen = start[c] if schedule == "synchronous" else version[c]
                if rested[c][h] == seen:
                    continue
                if holds[c][h] and not answered[c][h]:
                    answered[c][h] = True
                    version[c] += 1
                    answers += 1
                else:
                    rested[c][h] = seen
                    rests += 1
                added += 1
        if added == 0:
            break
    # The derivation, contract by contract.
    expect = 0
    for c in range(M):
        a = sum(holds[c])
        if a == 0:
            expect += n
        elif schedule == "synchronous":
            expect += 2 * n - a
        else:
            last = max(i for i, h in enumerate(order) if holds[c][h])
            expect += n + sum(1 for i, h in enumerate(order[:last]) if not holds[c][h])
    assert rests == expect, (n, p, schedule, rests, expect)
    return rnd, answers, rests


rows = []
rng = random.Random(20261209)
for n in list(range(2, 31)) + list(range(32, 101, 4)):
    for p in (0.05, 0.2, 0.5):
        for schedule in ("sequential", "synchronous"):
            for seed in range(3):
                rnd, answers, rests = simulate(n, p, schedule, rng)
                rows.append([n, f"{p}", schedule, seed, f"{rnd}", answers, rests, round(rests / (n * M), 4),
                             answers + rests])
with open(DATA / "02-closure.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["holders", "p_holds", "schedule", "seed", "rounds", "answers", "rests", "rests_per_member_per_contract", "acts"])
    w.writerows(rows)
print("02-closure.csv", len(rows), "rows")
print("rounds seen:", sorted({r[4] for r in rows}))
print("rests per member per contract:", min(r[7] for r in rows), max(r[7] for r in rows))
