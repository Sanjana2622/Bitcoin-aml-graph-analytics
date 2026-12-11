#!/usr/bin/env python3
"""MapReduce Job 3 (mapper) - identity: passes the joined records through to the shuffle."""
import sys

for line in sys.stdin:
    if line.strip():
        sys.stdout.write(line)
