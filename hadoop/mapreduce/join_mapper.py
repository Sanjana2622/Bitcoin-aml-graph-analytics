#!/usr/bin/env python3
"""MapReduce Job 2 (mapper) - reduce-side JOIN of the features file and the classes file on txId.

Both files are given as input to the same job. They are told apart by their shape:
  features: "txId,time_step,f1,...,f165"  -> "<txId>\tT\t<time_step>"
  classes : "txId,class"                  -> "<txId>\tC\t<class>"
Only the first two columns of the 690 MB features file are needed.
"""
import sys

for line in sys.stdin:
    parts = line.rstrip("\n").split(",", 2)
    if len(parts) < 2 or not parts[0].isdigit():     # header "txId,class" or blank line
        continue
    if len(parts) == 3:                               # features file (more than two columns)
        print("%s\tT\t%s" % (parts[0], parts[1]))
    else:                                             # classes file
        print("%s\tC\t%s" % (parts[0], parts[1]))
