# Demo video script (about 6 minutes)

Record the screen with OBS Studio or the Windows Game Bar (Win + G). Speak while you click.

| Time | Who | What to show | What to say |
|---|---|---|---|
| 0:00–0:30 | Member 1 | Title slide | Problem: detecting money-laundering patterns in 203,769 Bitcoin transactions with graph-based big data analytics. |
| 0:30–1:30 | Member 1 | Terminal: `bash hadoop/hdfs_ingest.sh data`, then the NameNode UI at http://localhost:9870 (Utilities → Browse) | Raw data stored in HDFS; the 690 MB file is split into 128 MB blocks. |
| 1:30–2:15 | Member 2 | Terminal: `bash hadoop/run_mapreduce.sh` | Three MapReduce jobs: degrees (WordCount pattern), a reduce-side join, an aggregation. Results match Spark. |
| 2:15–3:15 | Member 2 | Notebook 1: validation table, components chart, illicit chain figure | The graph passes 7 checks; 49 snapshots; illicit transactions cluster together; peeling chain. |
| 3:15–4:15 | Member 3 | Notebook 2: k selection, method comparison, pattern charts | Clustering, two anomaly detectors, Random Forest reference, evaluation on unseen time steps 35–49. |
| 4:15–5:30 | Member 3 | `streamlit run app/app.py`: Overview → Investigate (default high-risk transaction, switch to 2 hops) → Alert queue (download CSV) → Laundering patterns (open a chain) | The investigator's tool: rank, inspect and export suspicious transactions. |
| 5:30–6:00 | All | Conclusion slide | Key results, limitations, future work. |
