#!/usr/bin/env python3
"""MapReduce Job 1 (reducer) - counts in- and out-edges per transaction.

Input (sorted by key by the Hadoop shuffle): "<txId>\tin" / "<txId>\tout"
Output: "<txId>\t<in_degree>\t<out_degree>"
"""
import sys

current, n_in, n_out = None, 0, 0
for line in sys.stdin:
    line = line.rstrip("\n")
    if not line:
        continue
    key, direction = line.split("\t", 1)
    if key != current:
        if current is not None:
            print("%s\t%d\t%d" % (current, n_in, n_out))
        current, n_in, n_out = key, 0, 0
    if direction == "in":
        n_in += 1
    else:
        n_out += 1
if current is not None:
    print("%s\t%d\t%d" % (current, n_in, n_out))
