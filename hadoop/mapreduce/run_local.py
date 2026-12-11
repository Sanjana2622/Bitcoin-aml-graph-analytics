#!/usr/bin/env python3
"""Run the three MapReduce jobs WITHOUT a Hadoop cluster (works on Windows, macOS and Linux).

It performs exactly the steps Hadoop Streaming performs - map every input line, shuffle/sort the
mapper output by key, then stream each key group through the reducer - so the same mapper and
reducer files can be tested locally before they are submitted to Hadoop (see ../run_mapreduce.sh).

Usage:  python run_local.py --data ../../data --out ./local_output
"""
import argparse, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))

def run_job(name, mapper, reducer, inputs, output_path):
    start = time.time()
    mapped = []
    for path in inputs:                                         # MAP phase
        with open(path, "r") as f:
            out = subprocess.run([sys.executable, os.path.join(HERE, mapper)], stdin=f,
                                 capture_output=True, text=True, check=True).stdout
        mapped.extend(l for l in out.splitlines() if l)
    mapped.sort(key=lambda l: l.split("\t", 1)[0])              # SHUFFLE & SORT by key
    result = subprocess.run([sys.executable, os.path.join(HERE, reducer)],  # REDUCE phase
                            input="\n".join(mapped) + "\n", capture_output=True, text=True, check=True).stdout
    with open(output_path, "w") as f:
        f.write(result)
    print("%-32s map records: %9d | output lines: %7d | %.1fs"
          % (name, len(mapped), result.count("\n"), time.time() - start))
    return output_path

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(HERE, "..", "..", "data"))
    ap.add_argument("--out", default=os.path.join(HERE, "local_output"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    edges = os.path.join(a.data, "elliptic_txs_edgelist.csv")
    feats = os.path.join(a.data, "elliptic_txs_features.csv")
    classes = os.path.join(a.data, "elliptic_txs_classes.csv")

    deg = run_job("Job 1: degrees", "degree_mapper.py", "degree_reducer.py", [edges],
                  os.path.join(a.out, "degrees.tsv"))
    joined = run_job("Job 2: join features+classes", "join_mapper.py", "join_reducer.py", [feats, classes],
                     os.path.join(a.out, "joined.tsv"))
    counts = run_job("Job 3: counts per time step", "identity_mapper.py", "count_reducer.py", [joined],
                     os.path.join(a.out, "class_by_time_step.tsv"))

    rows = [l.split("\t") for l in open(deg).read().splitlines()]
    ins = [int(r[1]) for r in rows]; outs = [int(r[2]) for r in rows]
    print("\nDegrees : %d transactions | max in %d | max out %d | sources (in=0) %d | sinks (out=0) %d"
          % (len(rows), max(ins), max(outs), ins.count(0), outs.count(0)))
    steps = [l.split("\t") for l in open(counts).read().splitlines()]
    tot = [sum(int(s[i]) for s in steps) for i in (1, 2, 3, 4)]
    print("Classes : illicit %d | licit %d | unknown %d | total %d over %d time steps" % (tot[0], tot[1], tot[2], tot[3], len(steps)))

if __name__ == "__main__":
    main()
