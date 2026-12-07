# Healthcare Big Data Analytics

An end-to-end Big Data project for analysing hospital readmission patterns using the UCI Diabetes 130 US Hospitals dataset.

## Project objective

This project cleans and analyses 101,763 hospital encounter records. It compares three processing approaches and presents the results through an interactive Streamlit dashboard:

- Python and pandas for cleaning and the baseline analysis
- HDFS for distributed storage
- Hadoop Streaming MapReduce for key-value aggregation
- Apache Spark and PySpark for grouped analytics
- Streamlit and Plotly for interactive presentation

The project is for academic analysis only. It is not a clinical decision-making system.

## Main findings

| Finding | Result |
|---|---:|
| Cleaned healthcare records | 101,763 |
| Not readmitted | 54,861 |
| Readmitted after 30 days | 35,545 |
| Readmitted within 30 days | 11,357 |
| Highest-encounter age group | 70–80 years |
| Female encounters | 54,708 |
| Male encounters | 47,055 |
| Highest average stay | 4.77 days, readmitted within 30 days |

## Architecture

```text
Raw CSV
   ↓
Python/pandas cleaning
   ↓
Cleaned CSV
   ├── HDFS storage → Hadoop Streaming MapReduce
   └── HDFS storage → Apache Spark / PySpark
                         ↓
                 Results, charts, report
                         ↓
                 Streamlit dashboard
```

## Repository structure

```text
app.py                         Streamlit dashboard
run_dashboard.bat              Windows dashboard launcher
requirements.txt               Python dependencies
PROJECT_PLAN.md                Project plan and execution notes
README.md                      Project documentation
data/raw/                      Original dataset files
data/processed/                Cleaned healthcare CSV
scripts/                       Cleaning, analysis, MapReduce, Spark, benchmark code
results/                       Tables, charts, and benchmark output
report/                        Word report, PDF report, and report figures
```

## Run the dashboard on Windows

Open Command Prompt inside the project folder and run:

```cmd
python -m pip install -r requirements.txt
run_dashboard.bat
```

The dashboard opens at `http://localhost:8501`.

You can also run it directly:

```cmd
python -m streamlit run app.py
```

The dashboard provides:

- KPI cards for encounters, readmissions, readmission rate, and average stay
- Age-group and gender filters
- Age, gender, readmission, and average-stay charts
- Performance comparison of pandas, Hadoop Streaming, and Spark
- A methodology tab explaining the complete pipeline

## Reproduce the analysis

The main scripts are executed in this order:

```cmd
python scripts\01_prepare_data.py
python scripts\02_basic_analysis.py
```

After starting HDFS and uploading the cleaned file, run the Hadoop Streaming job using the command documented in `PROJECT_PLAN.md`. Then run:

```cmd
python scripts\06_spark_analysis.py
python scripts\07_benchmark.py
```

## Benchmark result

The local benchmark processed all 101,763 records:

| Engine | Time |
|---|---:|
| pandas | 0.29 seconds |
| Hadoop Streaming local test | 1.65 seconds |
| Apache Spark | 45.75 seconds |

Pandas is faster for this small dataset because distributed engines have startup overhead. Hadoop and Spark are included because they provide scalable storage and processing architecture for larger datasets.

## Data source

Clore J, Cios K, DeShazo J, and Strack B. *Diabetes 130 US Hospitals for Years 1999–2008*. UCI Machine Learning Repository, DOI: 10.24432/C5230J.

## Academic note

This repository demonstrates a complete Big Data workflow: data preparation, distributed storage, MapReduce aggregation, Spark analytics, performance comparison, visual reporting, and interactive presentation.
