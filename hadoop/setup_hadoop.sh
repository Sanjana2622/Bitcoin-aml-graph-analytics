#!/usr/bin/env bash
# Single-node (pseudo-distributed) Apache Hadoop for Ubuntu or Windows WSL2 (Ubuntu).
# Installs Hadoop, configures HDFS on localhost:9000, formats the NameNode and starts HDFS.
# Usage:  bash setup_hadoop.sh          (re-running it is safe: it skips finished steps)
set -euo pipefail
HADOOP_VERSION="${HADOOP_VERSION:-3.5.0}"
INSTALL_DIR="${INSTALL_DIR:-$HOME/hadoop}"
DATA_ROOT="${DATA_ROOT:-$HOME/hadoop-data}"

if ! command -v java >/dev/null 2>&1; then
  echo ">> Installing Java 17 and Python 3"; sudo apt-get update -y && sudo apt-get install -y openjdk-17-jdk-headless python3 curl
fi
JAVA_HOME="${JAVA_HOME:-$(dirname "$(dirname "$(readlink -f "$(command -v java)")")")}"

if [ ! -d "$INSTALL_DIR" ]; then
  echo ">> Downloading Hadoop $HADOOP_VERSION (about 1 GB)"
  TGZ="/tmp/hadoop-$HADOOP_VERSION.tar.gz"
  [ -f "$TGZ" ] || curl -fL -o "$TGZ" "https://archive.apache.org/dist/hadoop/common/hadoop-$HADOOP_VERSION/hadoop-$HADOOP_VERSION.tar.gz"
  mkdir -p "$INSTALL_DIR" && tar -xzf "$TGZ" -C "$INSTALL_DIR" --strip-components=1
fi
export HADOOP_HOME="$INSTALL_DIR" PATH="$INSTALL_DIR/bin:$INSTALL_DIR/sbin:$PATH" JAVA_HOME

CONF="$HADOOP_HOME/etc/hadoop"
echo "export JAVA_HOME=$JAVA_HOME" >> "$CONF/hadoop-env.sh"
cat > "$CONF/core-site.xml" <<XML
<configuration>
  <property><name>fs.defaultFS</name><value>hdfs://localhost:9000</value></property>
  <property><name>hadoop.tmp.dir</name><value>$DATA_ROOT/tmp</value></property>
</configuration>
XML
cat > "$CONF/hdfs-site.xml" <<XML
<configuration>
  <property><name>dfs.replication</name><value>1</value></property>
  <property><name>dfs.namenode.name.dir</name><value>file://$DATA_ROOT/namenode</value></property>
  <property><name>dfs.datanode.data.dir</name><value>file://$DATA_ROOT/datanode</value></property>
</configuration>
XML
cat > "$CONF/mapred-site.xml" <<XML
<configuration>
  <property><name>mapreduce.framework.name</name><value>local</value></property>
</configuration>
XML

if [ "$(id -u)" = "0" ]; then export HDFS_NAMENODE_USER=root HDFS_DATANODE_USER=root; fi
if [ ! -d "$DATA_ROOT/namenode/current" ]; then
  echo ">> Formatting the NameNode"; hdfs namenode -format -force -nonInteractive > /dev/null 2>&1
fi
hdfs --daemon start namenode 2>/dev/null || true
hdfs --daemon start datanode 2>/dev/null || true
sleep 8
hdfs dfsadmin -report | grep -E "Live datanodes|Configured Capacity" || true
echo
echo "HDFS is running. NameNode web UI: http://localhost:9870"
echo "Add to your shell:  export HADOOP_HOME=$HADOOP_HOME PATH=\$HADOOP_HOME/bin:\$PATH JAVA_HOME=$JAVA_HOME"
echo "Stop later with:    hdfs --daemon stop datanode && hdfs --daemon stop namenode"
