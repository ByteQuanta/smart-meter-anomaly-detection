# Smart Meter Anomaly Detection

End-to-end anomaly detection pipeline for smart meter (energy consumption) data, designed with **production-readiness** and **monitoring** in mind.

This project demonstrates how to go from raw time-series data to anomaly detection models and finally to **production monitoring and alerting**, following real-world ML system design principles.

---

## 🚀 Project Goals

* Detect abnormal electricity consumption patterns from smart meters
* Compare multiple anomaly detection approaches
* Produce explainable, auditable outputs
* Monitor model behavior and data health in production
* Suppress false alarms using historical behavior

---

## 🧠 High-Level Architecture

```text
Raw Data
   ↓
01 Ingestion
   ↓
02 Provenance
   ↓
03 Quality Audit (fail-fast)
   ↓
04 Data Contracts
   ↓
05 Semantic Standardization
   ↓
06 Time Series Characterization
   ↓
07 Feature Store 
   ↓
08 Modeling
   ├─ Isolation Forest (baseline)
   ├─ STL Residual Detection
   └─ Autoencoder
   ↓
Decision Logic (model fusion)
   ↓
09 Production Monitoring
   ├─ Anomaly Rate Monitor
   ├─ Data Drift Detection (PSI)
   ├─ Historical Truth Guard
   └─ Alerting
```

---

## 📁 Repository Structure

```text
smart-meter-anomaly-detection/
│
├── data/
│   ├── 00_raw/
│   ├── 01_provenance/
│   ├── 03_standardized/
│   ├── 04_features/
│   ├── 05_predictions/
│
├── reports/
│   ├── 01_raw/
│   ├── 02_quality_audit/
│   ├── 03_data_contracts/
│   ├── 04_features/
│   ├── 06_time_series_characterization/
│   └── 09_production_monitoring/
│
│
├── src/
│   ├── 01_ingestion/
│   │    ├── fetch_kaggle_data.py
│   │    └── register_raw_dataset.py
│   │
│   ├── 02_provenance/
│   │    ├── dataset_profile.py
│   │    ├── lineage.py
│   │    └── provenance_report.py
│   │
│   ├── 03_quality_audit/
│   │    ├── __init__.py
│   │    ├── completeness_checks.py
│   │    ├── quality_report.py
│   │    ├── schema_checks.py
│   │    └── time_series_checks.py
│   │
│   ├── 04_data_contracts/
│   │    ├── contract_monitor.py
│   │    ├── contract_validator.py
│   │    └── contract.yaml
│   │
│   ├── 05_semantic_standardization/
│   │    ├── run_standardization.py
│   │    ├── semantic_mapper.py
│   │    ├── timezone_alignment.py
│   │    └── unit_normalization.py
│   │
│   ├── 06_time_series_characterization/
│   │    ├── __init__.py
│   │    ├── decomposition.py
│   │    ├── seasonality_detection.py
│   │    ├── stationarity_tests.py
│   │    ├── ts_characterization.py
│   │    └── volality_regimes.py
│   │
│   ├── 07_feature_store/
│   │    ├── seasonal_features.py
│   │    ├── rolling_features.py
│   │    ├── feature_registry.py
│   │    └── base_featurs.py
│   │
│   ├── 08_modeling/
│   │   ├── isolation_forest.py
│   │   ├── stl_residual.py
│   │   ├── autoencoder.py
│   │   └── decision_logic.py
│   │
│   └── 09_production_monitoring/
│       ├── anomaly_rate_monitor.py
│       ├── data_drift.py
│       ├── historical_truth_guard.py
│       └── alerting.py
│
├── .gitignore
├── environment.yml
├── requirements.txt
└── README.md
```

---

## 🧪 Modeling Approaches

### 1️⃣ Isolation Forest (Baseline)

* Unsupervised
* Fast and interpretable baseline
* Outputs anomaly score & binary flag

### 2️⃣ STL Residual Detection

* Decomposes time series into trend / seasonality / residual
* Flags large residual deviations
* Strong for periodic consumption patterns

### 3️⃣ Autoencoder

* Neural reconstruction-based anomaly detection
* Captures nonlinear consumption behavior
* Used as a complementary signal

### 🔀 Decision Logic

Model outputs are fused into a **final anomaly decision** using rule-based logic:

* Agreement between models increases confidence
* Reduces noise from single-model false positives

Output:

```
final_anomaly_decisions.parquet
```

---

## 🏭 Production Monitoring (Core Strength)

This project goes beyond modeling and focuses on **operational robustness**.

### 📈 Anomaly Rate Monitor

* Tracks daily anomaly ratio
* Detects sudden spikes via z-score
* Prevents silent model degradation

### 📊 Data Drift Detection

* Uses **Population Stability Index (PSI)**
* Compares recent feature distributions against reference window
* Feature-level severity: `none | warning | critical`

### 🛡️ Historical Truth Guard

* Compares current anomaly patterns with historical behavior
* Suppresses alerts if pattern is historically normal
* Prevents alert fatigue

### 🔔 Alerting

Final alert decision is made by combining:

* Drift severity
* Anomaly rate shift
* Historical truth validation

Possible outcomes:

* `ALERT`
* `ALERT SUPPRESSED`
* `NO ALERT`

All decisions are written as structured JSON reports.

---

## ▶️ How to Run

Activate environment:

```
conda activate smart-meter-anomaly
```

Run modeling:

```bash
python -m src.08_modeling.isolation_forest
python -m src.08_modeling.decision_logic
```

Run production monitoring:

```bash
python -m src.09_production_monitoring.anomaly_rate_monitor
python -m src.09_production_monitoring.data_drift
python -m src.09_production_monitoring.historical_truth_guard
python -m src.09_production_monitoring.alerting
```

---

## 🧩 Design Principles

* Modular & pipeline-driven
* Fail-fast data quality checks
* Explicit artifacts between stages
* Production monitoring as first-class citizen
* Clear separation of training vs monitoring logic

---

## 📌 Notes

* Monitoring outputs are JSON for easy integration with alerting systems
* The project is intentionally verbose to maximize explainability

---

## 👤 Author

Built as a production-grade anomaly detection case study.

---

## ⭐ Why This Project Matters

Most anomaly detection demos stop at modeling.

This project answers the harder question:

> *"How do we know the system is still behaving correctly in production?"*
