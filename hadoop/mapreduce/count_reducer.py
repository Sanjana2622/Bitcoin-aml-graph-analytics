#!/usr/bin/env python3
"""MapReduce Job 3 (reducer) - aggregation: transactions per time step and class.

Input : "<time_step>\t<label>\t1" grouped by time step
Output: "<time_step>\t<illicit>\t<licit>\t<unknown>\t<total>"
"""
import sys

def emit(step, counts):
    total = sum(counts.values())
    print("%s\t%d\t%d\t%d\t%d" % (step, counts["illicit"], counts["licit"], counts["unknown"], total))

current, counts = None, None
for line in sys.stdin:
    line = line.rstrip("\n")
    if not line:
        continue
    step, label, n = line.split("\t")
    if step != current:
        if current is not None:
            emit(current, counts)
        current, counts = step, {"illicit": 0, "licit": 0, "unknown": 0}
    counts[label] += int(n)
if current is not None:
    emit(current, counts)
