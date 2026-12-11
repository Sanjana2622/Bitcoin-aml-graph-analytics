#!/usr/bin/env python3
"""MapReduce Job 1 (mapper) - transaction degrees, the WordCount pattern applied to a graph.

Input : elliptic_txs_edgelist.csv lines "txId1,txId2" (Bitcoin flows from txId1 to txId2)
Output: "<txId>\tout" for the sending transaction and "<txId>\tin" for the receiving one.
"""
import sys

for line in sys.stdin:
    parts = line.strip().split(",")
    if len(parts) != 2 or not parts[0].isdigit():   # skips the header "txId1,txId2" and blank lines
        continue
    print("%s\tout" % parts[0])
    print("%s\tin" % parts[1])
