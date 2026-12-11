#!/usr/bin/env bash
# Load the three Elliptic CSV files into HDFS and show how HDFS stores them (blocks, replication).
# Usage:  bash hdfs_ingest.sh ../data
set -euo pipefail
DATA_DIR="${1:-../data}"
hdfs dfs -mkdir -p /elliptic/raw
hdfs dfs -put -f "$DATA_DIR"/elliptic_txs_features.csv "$DATA_DIR"/elliptic_txs_classes.csv "$DATA_DIR"/elliptic_txs_edgelist.csv /elliptic/raw/
echo "== Files in HDFS"; hdfs dfs -ls -h /elliptic/raw
echo "== Space used";   hdfs dfs -du -s -h /elliptic/raw
echo "== Block report (the 690 MB features file is split into 128 MB blocks)"
hdfs fsck /elliptic/raw -files -blocks 2>/dev/null | grep -E "^/elliptic|Total blocks|Average block replication" || true
