# Detecting Money Laundering Patterns in Bitcoin Transactions Using Graph-Based Big Data Analytics

Course project for **CSE 3712 Big Data Analytics**. The system stores the Elliptic Bitcoin dataset in **Hadoop HDFS**,
processes it with **MapReduce** and **Apache Spark (PySpark, Spark SQL, GraphFrames, MLlib)**, detects suspicious
transactions and laundering structures with graph features, clustering, anomaly detection and a supervised
reference model, and serves the results in an investigator **dashboard (Streamlit)**.

## Key results

Models are fitted on time steps 1–34 and evaluated on time steps 35–49, which they never saw.

| Result | Value |
|---|---|
| Transaction graph | 203,769 transactions, 234,355 flows of funds, 49 disjoint snapshots (one per time step), acyclic; all 7 validation checks pass |
| HDFS and MapReduce | 690 MB feature file stored as 6 HDFS blocks; MapReduce degree and label counts match Spark exactly |
| Illicit homophily | an illicit transaction's labelled neighbour is illicit more than 5× as often as chance |
| Peeling chains | chain segments of 100+ hops are 57.7% illicit (5.9× the 9.8% base rate) |
| K-Means (k = 2) | isolates 12,617 transactions with no illicit member (triage) |
| Anomaly detection | K-Means distance and Isolation Forest score ROC-AUC ≈ 0.20: illicit transactions are not statistical outliers |
| Random Forest (MLlib) | ROC-AUC 0.92, PR-AUC 0.79, illicit precision 0.96, recall 0.72, F1 0.83 |
| Concept drift | detection collapses after the dark-market shutdown at time step 43 |
| Dashboard output | 5,002 high-risk alerts in the test period, 97% of the labelled ones illicit, 4,195 unlabelled leads |


## Architecture

```
Elliptic CSVs (690 MB) ──> HDFS (/elliptic/raw, 128 MB blocks) ──> MapReduce jobs (degrees, join, counts)
                                     │
                                     └──> Spark: explicit schema, Parquet ──> GraphFrames graph (203,769 nodes, 234,355 edges)
                                              ──> graph features (PageRank, 2-hop reach, chain segments, roles)
                                              ──> MLlib K-Means + K-Means distance, Isolation Forest, MLlib Random Forest
                                              ──> temporal evaluation (fit on time steps 1–34, test on 35–49)
                                              ──> app/data ──> Streamlit dashboard
```

## Repository layout

| Path | Content |
|---|---|
| `notebooks/01_Data_Preparation_and_Graph_Construction.ipynb` | Loading, quality checks, EDA, graph construction and validation (executed, with outputs) |
| `notebooks/02_Features_Clustering_Anomaly_Detection.ipynb` | Graph features, preprocessing, K-Means, anomaly detection, Random Forest, pattern analysis, evaluation, export (executed) |
| `hadoop/` | HDFS setup and ingestion, three Hadoop Streaming MapReduce jobs, Spark-on-HDFS job, local MapReduce runner |
| `app/app.py` | Streamlit dashboard (reads `app/data/`) |
| `figures/` | All figures used in the report and slides |
| `docs/` | Final report, presentation, contribution matrix, demo-video script, viva notes |
| `data/` | Put the three Elliptic CSV files here (not committed) |

## How to run

**1. Environment** (Python 3.10+, Java 17+):

```bash
pip uninstall -y graphframes          # the old 0.6 package conflicts with graphframes-py
pip install -r requirements.txt
```

Put `elliptic_txs_features.csv`, `elliptic_txs_classes.csv` and `elliptic_txs_edgelist.csv` in `data/`.

**2. Hadoop layer** (Ubuntu or Windows WSL2; tested with Hadoop 3.5.0):

```bash
bash hadoop/setup_hadoop.sh            # installs Hadoop, configures and starts single-node HDFS
export HADOOP_HOME=~/hadoop PATH=~/hadoop/bin:$PATH
bash hadoop/hdfs_ingest.sh data        # CSVs -> HDFS, block report
bash hadoop/run_mapreduce.sh           # 3 MapReduce jobs on HDFS
python hadoop/spark_hdfs_ingest.py     # Spark reads HDFS, writes Parquet back to HDFS
```

Without Hadoop (e.g. plain Windows), the same mapper/reducer code runs with the local runner:
`python hadoop/mapreduce/run_local.py --data data`.

**3. Analytics** (run from `notebooks/`, fresh kernel, in order): `01_...ipynb`, then `02_...ipynb`.
The first run downloads the GraphFrames JAR from Maven Central. Notebook 02 writes the dashboard data to `app/data/`.

**4. Dashboard** (from the repository root):

```bash
streamlit run app/app.py
```

## Dataset

Elliptic Data Set (Weber et al., 2019): 203,769 Bitcoin transactions, 234,355 directed payment flows, 166 anonymised
features, labels illicit (4,545), licit (42,019) and unknown (157,205), over 49 time steps.

## AI assistance

Parts of the code and documentation were developed with an AI assistant (Claude), with the course instructor's
permission. All reported results were produced by running the code in this repository on the dataset.
