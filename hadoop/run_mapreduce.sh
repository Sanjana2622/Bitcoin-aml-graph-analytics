#!/usr/bin/env bash
# Run the three Hadoop Streaming MapReduce jobs on the data stored in HDFS (run hdfs_ingest.sh first).
#   Job 1  degrees per transaction            (edge list -> in/out degree)          WordCount pattern
#   Job 2  join features + classes on txId    (reduce-side join of two HDFS files)
#   Job 3  transactions per time step & class (aggregation of Job 2's output)
set -euo pipefail
MR="$(cd "$(dirname "$0")/mapreduce" && pwd)"
JAR="$(ls "$HADOOP_HOME"/share/hadoop/tools/lib/hadoop-streaming-*.jar | head -1)"
OUT=/elliptic/mr
hdfs dfs -rm -r -f -skipTrash "$OUT" > /dev/null 2>&1 || true

run() {  # name mapper reducer output inputs...
  local name=$1 mapper=$2 reducer=$3 output=$4; shift 4
  local inputs=(); for i in "$@"; do inputs+=(-input "$i"); done
  echo ">> $name"
  hadoop jar "$JAR" -files "$MR/$mapper,$MR/$reducer" \
    -mapper "python3 $mapper" -reducer "python3 $reducer" "${inputs[@]}" -output "$output" 2>&1 \
    | grep -E "Map input records|Map output records|Reduce input groups|Reduce output records|completed successfully|ERROR" || true
}
run "Job 1: degrees"               degree_mapper.py   degree_reducer.py $OUT/degrees  /elliptic/raw/elliptic_txs_edgelist.csv
run "Job 2: join features+classes" join_mapper.py     join_reducer.py   $OUT/joined   /elliptic/raw/elliptic_txs_features.csv /elliptic/raw/elliptic_txs_classes.csv
run "Job 3: counts per time step"  identity_mapper.py count_reducer.py  $OUT/class_by_time_step $OUT/joined

echo; echo "== Job 1 summary (compare with Notebook 1, section 4.3)"
hdfs dfs -cat $OUT/degrees/part-* | awk -F'\t' '{n++; if($2>mi)mi=$2; if($3>mo)mo=$3; if($2==0)s++; if($3==0)k++}
  END{printf "transactions %d | max in-degree %d | max out-degree %d | sources %d | sinks %d\n",n,mi,mo,s,k}'
echo "== Job 3 output: time_step  illicit  licit  unknown  total (first 10 steps)"
hdfs dfs -cat $OUT/class_by_time_step/part-* | head -10
