# Viva preparation: likely questions and answers

**Why model the data as a graph?** Laundering is visible in how money moves across many transactions. Our data proves it: an illicit transaction's labelled neighbour is illicit 52% of the time vs 9.8% by chance (5.3×), and chain segments of 100+ hops are 57.7% illicit.

**Where is Hadoop used?** HDFS stores the raw data (the 690 MB file is split into 6 blocks of up to 128 MB). Three Hadoop Streaming MapReduce jobs run on HDFS: degrees (WordCount pattern), a reduce-side join of features and labels, and counts per time step. Spark reads from HDFS and writes Parquet back. MapReduce and Spark give identical results.

**How does a reduce-side join work?** The mapper tags each record with its source file (T = features, C = classes) and emits the transaction ID as the key. The shuffle brings all records of one ID to the same reducer call, which combines them.

**Why Parquet?** Columnar and compressed (690 MB CSV becomes about 92 MB); Spark reads only the columns it needs.

**Why an explicit schema instead of inferSchema?** inferSchema reads the whole 690 MB file an extra time and may guess types wrongly.

**Why are the features named local_feat / agg_feat?** Elliptic never published what each column means, only the groups: 93 local and 72 aggregated neighbourhood features.

**How did you validate the graph?** Seven checks (nulls, duplicates, self-loops, dangling endpoints, isolated nodes, reciprocal edges, edges crossing time steps), all zero. 49 connected components (one per time step) found by GraphFrames and confirmed by NetworkX; the graph is acyclic as Bitcoin requires.

**Why fit on time steps 1–34 and test on 35–49?** It simulates real use (predicting the future) and follows Weber et al. (2019). A random split would leak future patterns into training.

**Why is accuracy not reported?** Only 6.5% of labelled test transactions are illicit; predicting "licit" for everything would be 93.5% accurate. We use illicit-class precision, recall, F1, ROC-AUC and PR-AUC.

**Why k = 2?** Highest silhouette (0.66) among solutions whose smallest cluster has at least 1% of the data. Cluster 1 (12,617 transactions) has no illicit member: useful for triage.

**Why did anomaly detection fail?** ROC-AUC 0.20: illicit transactions are *less* unusual than licit ones. The outliers are big licit services (fan-out hubs and fan-in collectors are 23% of Isolation Forest flags but 1.2% of transactions). Laundering is designed to look normal. Lorenz et al. (2020) report the same.

**Why exact percentile instead of approxQuantile?** With a relative error of 0.01, the approximate 99th percentile can return the maximum, which flagged only one transaction in our first attempt.

**Why the signed-log transform?** Values reach 289 standard deviations; without it K-Means split the data 203,638 vs 131.

**Did graph features improve the Random Forest?** No (F1 0.824 vs 0.826), because Elliptic's 72 aggregated features already describe each transaction's neighbours. The graph's value is in revealing multi-transaction structures such as chains.

**What happens after time step 43?** A major dark market was shut down; laundering behaviour changed and recall dropped to near zero (concept drift). A real system needs retraining.

**What is a peeling chain?** A long chain of transactions where each step forwards most of the funds and peels off a small amount to another destination, often an exchange.

**What would you do with more time?** Graph neural networks, active learning with few labels, retraining for drift, subgraph detection on Elliptic2, and a multi-node cluster.
