# ₿ Bitcoin AML Graph Analytics
### Detecting Money Laundering Patterns in Bitcoin Transactions Using Graph-Based Big Data Analytics

<p align="center">

**A Big Data Analytics, Graph Analytics and Machine Learning Project**

</p>

---

## 📌 Project Overview

Bitcoin and other cryptocurrencies allow transactions to take place across decentralized networks. Although these transactions provide transparency through public blockchains, the complexity of transaction networks can make it difficult to identify suspicious financial activities.

This project focuses on detecting potential money laundering patterns in Bitcoin transactions using **Graph Analytics, Big Data Technologies, Unsupervised Learning and Supervised Machine Learning**.

The system analyzes relationships between Bitcoin transactions, identifies suspicious transaction structures, detects potential anomalies, and predicts the likelihood of illicit activity.

It also provides an interactive **Streamlit dashboard** that allows users to investigate transactions, explore suspicious patterns, examine model performance, and review high-risk alerts.

### Main Objectives

- Analyze Bitcoin transaction data to identify suspicious activities.
- Represent transactions as a directed graph.
- Use Hadoop and Apache Spark for large-scale data processing.
- Extract graph-based structural features.
- Apply clustering and anomaly detection techniques.
- Develop a supervised Machine Learning model for illicit transaction classification.
- Identify suspicious transaction chains and laundering patterns.
- Build an interactive dashboard for investigation and visualization.

---

## 🛠️ Technologies Used

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Big Data Processing | Apache Hadoop, HDFS, MapReduce |
| Distributed Processing | Apache Spark, PySpark, Spark SQL |
| Graph Analytics | GraphFrames, NetworkX |
| Machine Learning | Spark MLlib, Scikit-learn |
| Algorithms | K-Means, Isolation Forest, Random Forest |
| Data Processing | Pandas, NumPy, PyArrow |
| Visualization | Matplotlib, Streamlit |
| Development Tools | Jupyter Notebook, VS Code, Git, GitHub |

---

## 📊 Dataset

This project uses the **Elliptic Bitcoin Transaction Dataset (Weber et al., 2019)**.

The dataset contains Bitcoin transaction information and relationships between transactions.

### Dataset Statistics

| Attribute | Description |
|---|---|
| Total Transactions | 203,769 |
| Transaction Relationships | 234,355 |
| Transaction Features | 166 |
| Time Steps | 49 |
| Illicit Transactions | 4,545 |
| Licit Transactions | 42,019 |
| Unknown Transactions | 157,205 |

The dataset contains three main CSV files:

- `elliptic_txs_features.csv`
- `elliptic_txs_classes.csv`
- `elliptic_txs_edgelist.csv`

**Dataset source:** [Elliptic Bitcoin Dataset – Kaggle](https://www.kaggle.com/datasets/ellipticco/elliptic-data-set)

The original CSV files are not included in this repository. They must be downloaded separately.

---

## 🏗️ Project Architecture

The project follows a complete Big Data and Machine Learning pipeline.

```mermaid
flowchart TD
    A["Elliptic Bitcoin Dataset"] --> B["Hadoop HDFS"]
    B --> C["Hadoop MapReduce"]
    C --> D["Apache Spark / PySpark"]
    D --> E["Data Preprocessing"]
    E --> F["Graph Construction"]
    F --> G["Graph Feature Engineering"]
    G --> H["Machine Learning"]
    H --> I["Model Evaluation"]
    I --> J["Streamlit Dashboard"]
```

### Workflow Explanation

**1. Data Collection and Storage**

- Load the Elliptic Bitcoin transaction dataset.
- Store the raw dataset in Hadoop Distributed File System (HDFS).
- Organize transaction features, classes, and transaction relationships.

**2. Big Data Processing**

- Use Hadoop MapReduce for distributed data processing.
- Calculate transaction degrees and label counts.
- Use Apache Spark and PySpark for scalable processing.
- Convert processed datasets into Parquet format.

**3. Graph Construction**

- Represent every Bitcoin transaction as a graph node.
- Represent every flow of funds as a directed edge.
- Construct the transaction graph using GraphFrames.
- Perform graph validation and structural analysis.

**4. Graph Feature Engineering**

Extract structural information such as:

- In-degree and Out-degree
- PageRank
- Two-hop neighbourhood
- Chain segment length
- Structural transaction roles

**5. Machine Learning**

Apply different Machine Learning approaches:

- K-Means Clustering
- K-Means Distance-based Anomaly Detection
- Isolation Forest
- Random Forest Classification

**6. Evaluation and Visualization**

- Evaluate models using ROC-AUC, PR-AUC, Precision, Recall and F1-score.
- Analyze suspicious transaction chains.
- Visualize results using Matplotlib.
- Display investigation results through a Streamlit dashboard.

---

## 🔍 Data Analysis and Graph Analytics

The project performs exploratory data analysis and graph-based analysis to understand Bitcoin transaction behaviour.

### Transaction Class Distribution

![Transaction Class Distribution](figures/01_class_distribution.png)

### Class Distribution Across Time Steps

![Class Distribution Across Time](figures/02_class_by_time_step.png)

### Feature Analysis

![Top Features](figures/03_top_features_cohens_d.png)

### Transaction Graph Analysis

![Degree Distribution](figures/06_degree_distribution.png)

The graph analysis helps identify relationships between transactions and understand how funds move through the network.

---

## 🤖 Machine Learning Implementation

The project implements multiple Machine Learning techniques to identify suspicious transaction behaviour.

### 1. K-Means Clustering

K-Means is used to group transactions based on their behavioural and structural features.

- Experiment with different values of K.
- Use the elbow method and silhouette score.
- Select the final number of clusters.
- Analyze the risk characteristics of each cluster.

![K-Means Selection](figures/11_kmeans_k_selection.png)

### 2. Anomaly Detection

Two unsupervised anomaly detection approaches are implemented:

**K-Means Distance**

Measures how far a transaction is from its assigned cluster centre.

**Isolation Forest**

Identifies observations that are relatively unusual compared with the rest of the dataset.

The analysis shows that unusual transactions are not necessarily illicit transactions. Therefore, anomaly detection alone is insufficient for reliable money laundering detection.

### 3. Random Forest Classification

A Random Forest model is implemented using Apache Spark MLlib.

The model learns from labelled transaction data and predicts the likelihood of illicit activity.

**Temporal Evaluation:**

- Training: Time steps 1–34
- Testing: Time steps 35–49

This approach evaluates the model on future time steps that were not used during training.

### Model Performance

| Evaluation Metric | Result |
|---|---:|
| ROC-AUC | 0.92 |
| PR-AUC | 0.79 |
| Precision | 0.96 |
| Recall | 0.72 |
| F1-Score | 0.83 |

![Random Forest Feature Importance](figures/13_rf_feature_importance.png)

### Model Comparison

![Method Comparison](figures/14_method_comparison.png)

**Important Finding:** The model's detection performance drops significantly after time step 43, demonstrating the effect of changing transaction behaviour over time (concept drift).

---

## 🔗 Suspicious Transaction Pattern Detection

One of the important objectives of this project is identifying suspicious structures in Bitcoin transaction networks.

The project analyzes:

- Transaction chains
- Peeling-chain candidates
- Structural transaction roles
- Connected transaction components
- Suspicious subgraphs
- Fund movement patterns

### Transaction Chain Analysis

![Largest Illicit Chain](figures/09_largest_illicit_chain.png)

The analysis identifies long transaction chain segments that are disproportionately associated with known illicit activity.

For chain segments containing 100 or more hops, the observed illicit rate is **57.7%**, approximately 5.9 times the overall labelled illicit rate.

### Structural Role Analysis

![Transaction Roles and Chains](figures/15_patterns_roles_chains.png)

These patterns help identify suspicious transaction structures that may not be obvious when analyzing individual transactions independently.

---

## 📸 Streamlit Dashboard

The project includes an interactive Streamlit dashboard that provides a user-friendly interface for exploring the results.

The dashboard contains six main sections.

### 1. Overview

Displays overall transaction statistics, transaction distributions, risk tiers and test-period model results.

![Dashboard Overview](screenshots/dashboard-overview.png)

### 2. Investigate a Transaction

Allows users to enter a transaction ID and examine:

- Risk score
- Risk category
- Known transaction label
- Structural role
- K-Means cluster
- Chain segment length
- Connected transaction graph

![Transaction Investigation](screenshots/transaction-investigation.png)

### 3. Alert Queue

Displays transactions ranked according to their predicted risk scores.

Users can:

- Filter by time steps.
- Set a minimum risk score.
- Examine high-risk transactions.
- Download alerts as a CSV file.

![Alert Queue](screenshots/alert-queue.png)

### 4. Laundering Patterns

Visualizes suspicious transaction structures, structural roles and chain segment patterns.

![Laundering Patterns](screenshots/laundering-patterns.png)

### 5. Model Performance

Displays model evaluation metrics, cluster analysis, feature importance and detection performance over time.

![Model Performance](screenshots/model-performance.png)

### 6. Big Data Pipeline

Provides a visual representation of the complete processing pipeline, from the original dataset through Hadoop, Spark, GraphFrames and Machine Learning to the dashboard.

![Big Data Pipeline](screenshots/big-data-pipeline.png)

---

## 📈 Key Project Results

| Analysis | Result |
|---|---|
| Transactions Analyzed | 203,769 |
| Transaction Relationships | 234,355 |
| Graph Validation | All 7 validation checks passed |
| K-Means | 2 selected clusters |
| Random Forest ROC-AUC | 0.92 |
| Random Forest F1-Score | 0.83 |
| High-Risk Alerts | 5,002 |
| Unlabelled Investigation Leads | 4,195 |
| Long Chain Illicit Rate | 57.7% |

These results demonstrate how combining graph analytics and machine learning can support the identification of potentially suspicious transaction behaviour.

---

## 📁 Project Structure

```text
bitcoin-aml-graph-analytics/
│
├── app/
│   ├── app.py
│   └── data/
│       ├── transactions.parquet
│       ├── edges.parquet
│       ├── chains.parquet
│       └── metrics.json
│
├── notebooks/
│   ├── 01_Data_Preparation_and_Graph_Construction.ipynb
│   └── 02_Features_Clustering_Anomaly_Detection.ipynb
│
├── hadoop/
│   ├── setup_hadoop.sh
│   ├── hdfs_ingest.sh
│   ├── run_mapreduce.sh
│   ├── spark_hdfs_ingest.py
│   └── mapreduce/
│
├── figures/
│   ├── 01_class_distribution.png
│   ├── 02_class_by_time_step.png
│   ├── 03_top_features_cohens_d.png
│   └── ...
│
├── screenshots/
│   └── Dashboard screenshots
│
├── docs/
│   ├── Final_Project_Report.pdf
│   ├── Final_Presentation.pdf
│   ├── Final_Project_Report.docx
│   ├── Final_Presentation.pptx
│   ├── Viva_Prep.md
│   ├── Demo_Video_Script.md
│   └── Contribution_Matrix.md
│
├── data/
│   └── README.md
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚙️ Installation and Setup

### Prerequisites

Install the following:

- Python 3.10 or newer
- Java JDK 17 or newer
- VS Code or Jupyter Notebook
- Git

For the complete Hadoop pipeline, use Ubuntu or Windows WSL2 with Hadoop 3.5.0.

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/bitcoin-aml-graph-analytics.git
```

```bash
cd bitcoin-aml-graph-analytics
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip uninstall -y graphframes
pip install -r requirements.txt
```

### Step 4: Run the Dashboard

The repository includes pre-generated Parquet files and metrics required by the dashboard.

Run:

```bash
streamlit run app/app.py
```

The dashboard will be available at:

```text
http://localhost:8501
```

### Step 5: Run the Machine Learning Notebooks

Open the notebooks folder in Jupyter Notebook or VS Code.

Execute the notebooks in this order:

1. `01_Data_Preparation_and_Graph_Construction.ipynb`
2. `02_Features_Clustering_Anomaly_Detection.ipynb`

Place the three original Elliptic CSV files inside the `data/` directory before running the complete analytics pipeline.

### Step 6: Run the Hadoop Pipeline (Optional)

For the Hadoop and HDFS implementation, use Ubuntu or WSL2.

```bash
bash hadoop/setup_hadoop.sh
```

```bash
bash hadoop/hdfs_ingest.sh data
```

```bash
bash hadoop/run_mapreduce.sh
```

```bash
python hadoop/spark_hdfs_ingest.py
```

Refer to the Hadoop scripts and project notebooks for the complete processing workflow.

---

## 📚 Documentation

Additional project documentation is available in the `docs/` directory:

- **Final Project Report:** Detailed explanation of the project, methodology and findings.
- **Final Presentation:** Project overview and results.
- **Viva Preparation:** Important questions and answers related to the implementation.
- **Demo Video Script:** Guide for demonstrating the project.
- **Contribution Matrix:** Team responsibilities and contributions.

---

## 🚀 Future Improvements

- Integrate more advanced Graph Neural Networks (GNNs).
- Explore Graph Attention Networks (GATs).
- Improve detection of evolving laundering patterns.
- Implement continuous model retraining to handle concept drift.
- Add real-time transaction monitoring.
- Improve interactive graph exploration and investigation features.

---

## 👩‍💻 Project Information

**Project Title:** Detecting Money Laundering Patterns in Bitcoin Transactions Using Graph-Based Big Data Analytics

**Course:** CSE 3712 – Big Data Analytics

**Project Type:** Big Data Analytics + Graph Analytics + Machine Learning

**Dataset:** Elliptic Bitcoin Transaction Dataset

---

## ⭐ Acknowledgements

We acknowledge the creators of the Elliptic Bitcoin Transaction Dataset (Weber et al., 2019) and the developers of the open-source technologies used in this project, including Apache Hadoop, Apache Spark, GraphFrames and Streamlit.

If you find this project interesting, consider giving the repository a ⭐ on GitHub.

