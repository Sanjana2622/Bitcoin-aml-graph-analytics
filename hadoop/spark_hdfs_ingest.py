"""Spark + HDFS: read the raw Elliptic CSVs from HDFS with an explicit schema and store them on HDFS as
Parquet (columnar, compressed). This is the storage layer of the pipeline: HDFS holds the raw and the
processed data, Spark reads and writes it in parallel.

Usage:  python spark_hdfs_ingest.py            (HDFS at hdfs://localhost:9000, data in /elliptic/raw)
"""
import os, time
from pyspark.sql import SparkSession, functions as F, types as T

HDFS = os.environ.get("HDFS_URI", "hdfs://localhost:9000")
spark = (SparkSession.builder.master("local[*]").appName("Elliptic-HDFS-Ingest")
         .config("spark.ui.showConsoleProgress", "false").getOrCreate())
spark.sparkContext.setLogLevel("ERROR")

cols = ([T.StructField("txId", T.LongType()), T.StructField("time_step", T.IntegerType())]
        + [T.StructField(f"local_feat_{i}", T.DoubleType()) for i in range(1, 94)]
        + [T.StructField(f"agg_feat_{i}", T.DoubleType()) for i in range(1, 73)])
start = time.time()
features = spark.read.csv(f"{HDFS}/elliptic/raw/elliptic_txs_features.csv", schema=T.StructType(cols))
classes = spark.read.csv(f"{HDFS}/elliptic/raw/elliptic_txs_classes.csv", header=True, schema="txId LONG, class STRING")
edges = spark.read.csv(f"{HDFS}/elliptic/raw/elliptic_txs_edgelist.csv", header=True, schema="txId1 LONG, txId2 LONG")
print("Read from HDFS -> features", features.count(), "| classes", classes.count(), "| edges", edges.count())

for name, df in [("features", features), ("classes", classes), ("edges", edges)]:
    df.write.mode("overwrite").parquet(f"{HDFS}/elliptic/parquet/{name}")
print("Written to HDFS as Parquet:", f"{HDFS}/elliptic/parquet/{{features,classes,edges}}")

# Same aggregation as MapReduce Job 3, now in Spark SQL on the Parquet copy (results must match)
label = F.when(F.col("class") == "1", "illicit").when(F.col("class") == "2", "licit").otherwise("unknown")
per_step = (spark.read.parquet(f"{HDFS}/elliptic/parquet/features").select("txId", "time_step")
            .join(spark.read.parquet(f"{HDFS}/elliptic/parquet/classes").withColumn("label", label), "txId")
            .groupBy("time_step").pivot("label", ["illicit", "licit", "unknown"]).count().orderBy("time_step"))
per_step.show(10)
print("Done in %.1fs" % (time.time() - start))
spark.stop()
