# Healthcare Dataset Analysis Using HDFS, Hadoop MapReduce and Apache Spark

## Dataset

UCI Diabetes 130-US Hospitals dataset (1999–2008).

- 101,766 hospital encounters
- 50 original columns
- Public, anonymized healthcare records
- Main outcome: readmission category (`NO`, `>30`, `<30`)

## Technologies

- Python and pandas: baseline inspection and validation
- HDFS: distributed storage
- Hadoop Streaming MapReduce: distributed counting tasks
- Apache Spark / PySpark: scalable transformations and aggregations
- Matplotlib and Plotly: visual analysis
- Streamlit: interactive dashboard for live presentation

## Main questions

1. Which patient age groups have the most hospital encounters?
2. Which diagnoses and admission types are most common?
3. Which age groups have the highest readmission rate?
4. How does length of hospital stay vary by readmission category?
5. Which hospital-care indicators are associated with readmission?
6. How do pandas, Hadoop MapReduce, and Spark compare in processing time?

## Planned workflow

```text
Raw CSV → cleaning → HDFS → MapReduce and PySpark → results → charts → report
```

## Interactive presentation

Run `run_dashboard.bat` or use `python -m streamlit run app.py` from the project folder.
The dashboard provides filters, KPI cards, interactive charts, benchmark results, and a
methodology tab for the live demonstration.

## Important limitation

The dataset is for educational analysis. It must not be used to make medical decisions about individual patients.
