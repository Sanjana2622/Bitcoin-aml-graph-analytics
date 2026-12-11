#!/usr/bin/env python3
"""MapReduce Job 2 (reducer) - completes the join: one record per transaction.

Input : all "T" and "C" records of one txId arrive together after the shuffle.
Output: "<time_step>\t<label>\t1"  with label in {illicit, licit, unknown}; time_step is zero-padded
        so that the next job sorts time steps numerically.
"""
import sys

LABELS = {"1": "illicit", "2": "licit", "unknown": "unknown"}

def emit(time_step, cls):
    if time_step is not None and cls is not None:
        print("%02d\t%s\t1" % (int(time_step), LABELS.get(cls, "unknown")))

current, time_step, cls = None, None, None
for line in sys.stdin:
    line = line.rstrip("\n")
    if not line:
        continue
    key, tag, value = line.split("\t", 2)
    if key != current:
        if current is not None:
            emit(time_step, cls)
        current, time_step, cls = key, None, None
    if tag == "T":
        time_step = value
    else:
        cls = value
if current is not None:
    emit(time_step, cls)
