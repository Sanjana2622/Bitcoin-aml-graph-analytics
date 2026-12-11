"""Bitcoin money-laundering investigation dashboard (Streamlit).

Run from the repository root:   streamlit run app/app.py
Reads app/data/{transactions,edges,chains}.parquet and metrics.json, which are written by
notebooks/02_Features_Clustering_Anomaly_Detection.ipynb.
"""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parent / "data"
FILES = ["transactions.parquet", "edges.parquet", "chains.parquet", "metrics.json"]
LABEL_COLORS = {"illicit": "#B42318", "licit": "#1F7A4D", "unknown": "#A0A8B5"}
LABELS = ["illicit", "licit", "unknown"]

st.set_page_config(page_title="Bitcoin AML graph analytics", page_icon="🔎", layout="wide")
st.markdown(
    """<style>
    [data-testid="stMetricValue"] {font-size: 1.6rem;}
    .note {color:#5B6573; font-size:0.9rem;}
    </style>""",
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner="Loading results")
def load_data():
    tx = pd.read_parquet(DATA / "transactions.parquet")
    edges = pd.read_parquet(DATA / "edges.parquet")
    chains = pd.read_parquet(DATA / "chains.parquet")
    metrics = json.loads((DATA / "metrics.json").read_text())
    return tx, edges, chains, metrics


def frame(records, index=None):
    df = pd.DataFrame(records)
    if index and index in df.columns:
        df = df.set_index(index)
    elif "index" in df.columns:
        df = df.set_index("index")
    return df


def neighbourhood(edges, center, hops, limit=400):
    nodes, frontier = {center}, {center}
    for _ in range(hops):
        e = edges[edges.src.isin(frontier) | edges.dst.isin(frontier)]
        new = set(e.src) | set(e.dst)
        frontier = new - nodes
        nodes |= new
        if len(nodes) > limit:
            break
    return nodes, edges[edges.src.isin(nodes) & edges.dst.isin(nodes)]


def draw_graph(nodes, sub_edges, tx_idx, highlight=(), title=""):
    G = nx.DiGraph()
    G.add_nodes_from(nodes)
    G.add_edges_from(sub_edges[["src", "dst"]].itertuples(index=False, name=None))
    pos = nx.kamada_kawai_layout(G.to_undirected()) if len(G) <= 250 else nx.spring_layout(G, seed=7)
    fig, ax = plt.subplots(figsize=(10, 6))
    nx.draw_networkx_edges(G, pos, ax=ax, alpha=0.35, width=0.8, arrows=True, arrowsize=7)
    for lab in ["unknown", "licit", "illicit"]:
        ns = [n for n in G.nodes if tx_idx.at[n, "label"] == lab]
        if ns:
            nx.draw_networkx_nodes(
                G, pos, nodelist=ns, ax=ax, node_color=LABEL_COLORS[lab],
                node_size=[30 + 260 * tx_idx.at[n, "rf_prob"] for n in ns],
                edgecolors=["black" if n in highlight else "white" for n in ns],
                linewidths=[2.2 if n in highlight else 0.5 for n in ns], label=f"{lab} ({len(ns)})")
    ax.legend(loc="upper right", fontsize=8, frameon=False)
    ax.set_title(title, fontsize=10)
    ax.axis("off")
    return fig


missing = [f for f in FILES if not (DATA / f).exists()]
if missing:
    st.error("The dashboard needs the model results in app/data/ (missing: " + ", ".join(missing) + "). "
             "Run notebooks/01 and notebooks/02 in order; notebook 02 writes these files.")
    st.stop()

tx, edges, chains, metrics = load_data()
tx_idx = tx.set_index("id")
test = tx[tx.period == "test"]

st.sidebar.title("Bitcoin AML")
st.sidebar.caption("Graph-based detection of money-laundering patterns in the Elliptic Bitcoin dataset")
page = st.sidebar.radio("View", ["Overview", "Investigate a transaction", "Alert queue",
                                 "Laundering patterns", "Model performance", "Big data pipeline"])
st.sidebar.markdown(
    "<p class='note'>Models were trained on time steps 1–34. Scores for those steps are in-sample; "
    "judge the system on time steps 35–49.</p>", unsafe_allow_html=True)

# --------------------------------------------------------------------------------------------- Overview
if page == "Overview":
    st.title("Bitcoin money-laundering detection")
    st.write("Each Bitcoin transaction is a node and each flow of funds between transactions is an edge. "
             "The system combines graph features, clustering, anomaly detection and a supervised model "
             "to rank transactions by money-laundering risk.")
    c = st.columns(4)
    c[0].metric("Transactions", f"{len(tx):,}")
    c[1].metric("Flows of funds (edges)", f"{len(edges):,}")
    c[2].metric("Known illicit transactions", f"{(tx.label == 'illicit').sum():,}")
    c[3].metric("High-risk alerts, test period", f"{(test.risk_tier == 'High').sum():,}")

    st.subheader("Transactions per time step")
    per_step = (tx.pivot_table(index="time_step", columns="label", values="id", aggfunc="count")
                .reindex(columns=LABELS).fillna(0))
    st.bar_chart(per_step, color=[LABEL_COLORS[l] for l in LABELS])
    st.caption("Time steps are about two weeks apart. Illicit activity collapses after time step 43.")

    left, right = st.columns(2)
    with left:
        st.subheader("Risk tiers")
        tiers = (tx.pivot_table(index="risk_tier", columns="period", values="id", aggfunc="count")
                 .reindex(["High", "Medium", "Low"]).fillna(0).astype(int))
        st.dataframe(tiers)
        st.caption("High: model risk ≥ 0.5. Medium: risk ≥ 0.2 or flagged by an anomaly detector.")
    with right:
        st.subheader("Test-period results")
        res = frame(metrics["results"], "method")[["ROC_AUC", "PR_AUC", "precision", "recall", "F1"]]
        st.dataframe(res.style.format("{:.3f}"))

# ----------------------------------------------------------------------------- Investigate a transaction
elif page == "Investigate a transaction":
    st.title("Investigate a transaction")
    example = int(test.sort_values("rf_prob", ascending=False).id.iloc[0])
    query = st.text_input("Transaction ID", value=str(example),
                          help="Prefilled with the highest-risk transaction of the test period.")
    try:
        tid = int(query.strip())
    except ValueError:
        st.warning("Enter a numeric transaction ID.")
        st.stop()
    if tid not in tx_idx.index:
        st.warning(f"Transaction {tid} is not in the dataset.")
        st.stop()
    r = tx_idx.loc[tid]

    c = st.columns(4)
    c[0].metric("Risk score", f"{r.rf_prob:.2f}")
    c[1].metric("Risk tier", r.risk_tier)
    c[2].metric("Known label", r.label)
    c[3].metric("Time step", f"{int(r.time_step)} ({r.period})")
    c = st.columns(4)
    c[0].metric("Structural role", r.role)
    c[1].metric("K-Means cluster", int(r.cluster))
    c[2].metric("Chain segment length", int(r.chain_len))
    flags = [n for n, f in [("K-Means", r.kmeans_flag), ("Isolation Forest", r.if_flag)] if f == 1]
    c[3].metric("Anomaly flags", ", ".join(flags) if flags else "none")

    hops = st.radio("Neighbourhood", [1, 2], format_func=lambda h: f"{h} hop" + ("s" if h > 1 else ""),
                    horizontal=True)
    nodes, sub = neighbourhood(edges, tid, hops)
    st.pyplot(draw_graph(nodes, sub, tx_idx, highlight={tid},
                         title=f"Flows of funds around transaction {tid} (outlined); node size = risk"))
    plt.close("all")
    if len(nodes) > 400:
        st.caption("Large neighbourhood: expansion stopped at about 400 transactions.")

    direct = pd.concat([edges[edges.dst == tid].assign(direction="sends to this transaction", other=lambda d: d.src),
                        edges[edges.src == tid].assign(direction="receives from this transaction", other=lambda d: d.dst)])
    if len(direct):
        nb = tx_idx.loc[direct.other, ["label", "rf_prob", "role", "chain_len"]].reset_index()
        nb.insert(1, "direction", direct.direction.values)
        st.subheader("Directly connected transactions")
        st.dataframe(nb.rename(columns={"id": "transaction", "rf_prob": "risk"}), hide_index=True)

# ------------------------------------------------------------------------------------------ Alert queue
elif page == "Alert queue":
    st.title("Alert queue")
    st.write("Transactions ranked by risk, for review by an investigator.")
    c = st.columns(3)
    steps = c[0].slider("Time steps", 1, 49, (35, 49))
    min_risk = c[1].slider("Minimum risk score", 0.0, 1.0, 0.5, 0.05)
    roles = c[2].multiselect("Structural role", sorted(tx.role.unique()))
    with_flags = st.checkbox("Also include transactions flagged by an anomaly detector")
    labels = st.multiselect("Known label", LABELS, default=LABELS)

    sel = tx[tx.time_step.between(*steps) & tx.label.isin(labels)]
    keep = sel.rf_prob >= min_risk
    if with_flags:
        keep |= (sel.if_flag == 1) | (sel.kmeans_flag == 1)
    sel = sel[keep]
    if roles:
        sel = sel[sel.role.isin(roles)]
    sel = sel.sort_values("rf_prob", ascending=False)

    c = st.columns(3)
    c[0].metric("Alerts", f"{len(sel):,}")
    lab = sel[sel.label != "unknown"]
    c[1].metric("Known illicit among labelled alerts",
                f"{(lab.label == 'illicit').mean():.0%}" if len(lab) else "n/a")
    c[2].metric("Unlabelled alerts (new leads)", f"{(sel.label == 'unknown').sum():,}")
    cols = ["id", "time_step", "label", "rf_prob", "risk_tier", "role", "chain_len", "cluster", "if_flag", "kmeans_flag"]
    st.dataframe(sel[cols].head(1000).rename(columns={"id": "transaction", "rf_prob": "risk"}), hide_index=True)
    st.download_button("Download alerts as CSV", sel[cols].to_csv(index=False), file_name="aml_alerts.csv",
                       mime="text/csv")

# ---------------------------------------------------------------------------------- Laundering patterns
elif page == "Laundering patterns":
    st.title("Laundering patterns")
    st.write("Structural patterns found in the transaction graph, and how often each coincides with known "
             "illicit activity. The dashed baseline is the overall illicit share of labelled transactions "
             f"({100 * metrics['base_rate']:.1f}%).")
    left, right = st.columns(2)
    with left:
        st.subheader("By structural role")
        roles = frame(metrics["roles"], "role").sort_values("illicit_rate_%", ascending=False)
        st.bar_chart(roles["illicit_rate_%"], color="#B42318", horizontal=True)
        st.dataframe(roles[["transactions", "illicit", "licit", "illicit_rate_%", "lift_vs_base"]])
    with right:
        st.subheader("By chain-segment length")
        cl = frame(metrics["chains_by_length"])
        st.bar_chart(cl["illicit_rate_%"], color="#B42318")
        st.dataframe(cl[["transactions", "illicit", "licit", "illicit_rate_%", "lift_vs_base"]])

    st.subheader("Chain segments: peeling-chain candidates")
    period = st.radio("Period", ["test", "train"], horizontal=True)
    ch = chains[chains.period == period].sort_values("mean_risk", ascending=False)
    st.dataframe(ch.head(50), hide_index=True)
    if len(ch):
        cid = st.selectbox("Show chain segment", ch.chain_id.head(50).tolist(),
                           format_func=lambda c: f"{c} (length {int(ch.set_index('chain_id').at[c, 'length'])})")
        members = set(tx.loc[tx.chain_id == cid, "id"])
        sub = edges[edges.src.isin(members) | edges.dst.isin(members)]
        nodes = set(sub.src) | set(sub.dst)
        st.pyplot(draw_graph(nodes, sub, tx_idx, title=f"Chain segment {cid} with every transaction it exchanges funds with"))
        plt.close("all")

# ----------------------------------------------------------------------------------- Model performance
elif page == "Model performance":
    st.title("Model performance")
    st.write(f"Fitted on time steps 1–34, evaluated on {len(test[test.label != 'unknown']):,} labelled "
             f"transactions of time steps 35–49 (illicit share {100 * metrics['test_base_rate']:.1f}%, "
             "which is also the PR-AUC of a random ranking).")
    res = frame(metrics["results"], "method")
    st.dataframe(res.style.format("{:.3f}", subset=["ROC_AUC", "PR_AUC", "precision", "recall", "F1", "precision_at_100"]))
    st.bar_chart(res[["ROC_AUC", "PR_AUC", "F1"]].T, stack=False)

    left, right = st.columns(2)
    with left:
        st.subheader("Choosing the number of clusters")
        sweep = frame(metrics["kmeans_sweep"]).set_index("k")
        st.line_chart(sweep["silhouette"])
        st.caption(f"Selected k = {metrics['best_k']}; PCA kept {metrics['n_pca']} components "
                   f"({100 * metrics['pca_variance']:.0f}% of variance).")
    with right:
        st.subheader("Detection over the test period")
        tmp = frame(metrics["temporal"], "time_step")
        st.line_chart(tmp[["rf_recall", "if_recall", "kmeans_recall"]])
        st.caption("Share of known illicit transactions detected per time step. Note the drop after step 43.")
    st.subheader("Clusters")
    st.dataframe(frame(metrics["cluster_profile"], "cluster"))
    st.subheader("Most important features (Random Forest with graph features)")
    st.bar_chart(frame(metrics["top_features"])["importance"], horizontal=True, color="#1F5F8B")

# ------------------------------------------------------------------------------------ Big data pipeline
else:
    st.title("Big data pipeline")
    st.graphviz_chart("""
    digraph {
      rankdir=LR; node [shape=box, style="rounded,filled", fillcolor="#EEF2F6", color="#8A94A6", fontname="Helvetica", fontsize=11];
      csv [label="Elliptic CSVs\\n690 MB, 3 files"];
      hdfs [label="Hadoop HDFS\\n/elliptic/raw\\n128 MB blocks", fillcolor="#FDECEA"];
      mr [label="MapReduce (Hadoop Streaming)\\ndegrees, join, counts", fillcolor="#FDECEA"];
      spark [label="Apache Spark\\nexplicit schema, Parquet"];
      graph [label="GraphFrames\\n203,769 nodes, 234,355 edges\\nvalidation, components"];
      feat [label="Graph features\\nPageRank, 2-hop reach,\\nchain segments, roles"];
      ml [label="Spark MLlib + scikit-learn\\nK-Means, Isolation Forest,\\nRandom Forest"];
      eval [label="Evaluation\\ntemporal hold-out 35–49"];
      app [label="Streamlit dashboard", fillcolor="#E8F3EC"];
      csv -> hdfs -> spark -> graph -> feat -> ml -> eval -> app; hdfs -> mr;
    }""")
    st.markdown(
        "- **Storage:** raw CSVs in HDFS (`hadoop/hdfs_ingest.sh`), converted to Parquet by Spark "
        "(`hadoop/spark_hdfs_ingest.py`).\n"
        "- **Batch processing:** three Hadoop Streaming MapReduce jobs (`hadoop/run_mapreduce.sh`).\n"
        "- **Graph analytics and machine learning:** PySpark, GraphFrames and MLlib (`notebooks/`).\n"
        "- **Application:** this dashboard reads the exported results (`app/data/`).")
