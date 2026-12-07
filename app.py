"""Interactive Streamlit dashboard for the healthcare Big Data project."""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "processed" / "healthcare_cleaned.csv"
RESULTS_PATH = ROOT / "results" / "pandas"
BENCHMARK_PATH = ROOT / "results" / "benchmark" / "benchmark.csv"


st.set_page_config(
    page_title="Healthcare Big Data Dashboard",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data
def load_data(uploaded_file=None) -> pd.DataFrame:
    if uploaded_file is not None:
        return pd.read_csv(uploaded_file, low_memory=False)
    return pd.read_csv(DATA_PATH, low_memory=False)


@st.cache_data
def load_result(filename: str) -> pd.DataFrame:
    return pd.read_csv(RESULTS_PATH / filename)


@st.cache_data
def load_benchmark() -> pd.DataFrame:
    if BENCHMARK_PATH.exists():
        return pd.read_csv(BENCHMARK_PATH)
    return pd.DataFrame(
        {
            "engine": ["pandas", "Hadoop Streaming (local test)", "Apache Spark"],
            "records": [101763, 101763, 101763],
            "seconds": [0.29, 1.65, 45.75],
        }
    )


def make_age_group(df: pd.DataFrame) -> pd.Series:
    if "age_group" in df.columns:
        return df["age_group"]
    if "age" in df.columns:
        return df["age"]
    return pd.Series(["Unknown"] * len(df), index=df.index)


def main() -> None:
    st.title("🏥 Healthcare Big Data Analytics Dashboard")
    st.caption("UCI Diabetes 130-US Hospitals dataset | HDFS • Hadoop MapReduce • Apache Spark")

    with st.sidebar:
        st.header("Project Controls")
        st.write("Use the filters to explore the cleaned healthcare records.")
        uploaded_file = st.file_uploader(
            "Optional: upload another cleaned CSV",
            type=["csv"],
            help="Leave empty to use the project file in data/processed.",
        )

    if not DATA_PATH.exists() and uploaded_file is None:
        st.error("The cleaned dataset was not found. Run scripts/01_prepare_data.py or upload a CSV.")
        st.stop()

    df = load_data(uploaded_file)
    if "readmission_status" not in df.columns:
        st.error("This file does not contain the required readmission_status column.")
        st.stop()

    age_values = sorted(make_age_group(df).dropna().astype(str).unique().tolist())
    gender_values = sorted(df.get("gender", pd.Series(["Unknown"])).fillna("Unknown").astype(str).unique().tolist())
    readmission_values = sorted(df["readmission_status"].fillna("Unknown").astype(str).unique().tolist())

    with st.sidebar:
        selected_age = st.multiselect("Age group", age_values, default=age_values)
        selected_gender = st.multiselect("Gender", gender_values, default=gender_values)
        selected_readmission = st.multiselect(
            "Readmission category", readmission_values, default=readmission_values
        )

    working = df.copy()
    working["age_group_display"] = make_age_group(working).fillna("Unknown").astype(str)
    if "gender" in working.columns:
        working["gender_display"] = working["gender"].fillna("Unknown").astype(str)
    else:
        working["gender_display"] = "Unknown"
    working["readmission_display"] = working["readmission_status"].fillna("Unknown").astype(str)
    if "time_in_hospital" in working.columns:
        working["time_in_hospital"] = pd.to_numeric(working["time_in_hospital"], errors="coerce")
    else:
        working["time_in_hospital"] = float("nan")

    filtered = working[
        working["age_group_display"].isin(selected_age)
        & working["gender_display"].isin(selected_gender)
        & working["readmission_display"].isin(selected_readmission)
    ].copy()

    st.info(
        "Educational analysis only: this dashboard describes patterns in anonymized historical data and does not make medical decisions."
    )

    total_records = len(filtered)
    readmitted_30 = int((filtered["readmission_display"] == "Readmitted within 30 days").sum())
    readmission_rate = (readmitted_30 / total_records * 100) if total_records else 0
    average_stay = filtered["time_in_hospital"].mean() if total_records else 0

    metric1, metric2, metric3, metric4 = st.columns(4)
    metric1.metric("Filtered encounters", f"{total_records:,}")
    metric2.metric("Readmitted within 30 days", f"{readmitted_30:,}")
    metric3.metric("30-day readmission rate", f"{readmission_rate:.2f}%")
    metric4.metric("Average stay", f"{average_stay:.2f} days")

    overview, demographics, readmission, performance, methodology = st.tabs(
        ["Overview", "Demographics", "Readmission", "Performance", "Methodology"]
    )

    with overview:
        st.subheader("Project overview")
        left, right = st.columns(2)
        with left:
            st.markdown(
                """
                **Objective:** analyse hospital encounter records and identify patterns in age,
                gender, readmission, hospital stay and diagnosis codes.

                **Pipeline:** clean with Python/pandas → store in HDFS → process with Hadoop
                Streaming MapReduce and PySpark → validate and visualise results.
                """
            )
        with right:
            st.dataframe(
                pd.DataFrame(
                    {
                        "Technology": ["Python/pandas", "HDFS", "Hadoop MapReduce", "Apache Spark"],
                        "Role": ["Cleaning and baseline", "Distributed storage", "Key-value counting", "Grouping and aggregation"],
                    }
                ),
                use_container_width=True,
                hide_index=True,
            )

        age_counts = filtered.groupby("age_group_display").size().reset_index(name="encounters")
        age_counts = age_counts.sort_values("encounters", ascending=False)
        fig = px.bar(
            age_counts,
            x="encounters",
            y="age_group_display",
            orientation="h",
            title="Hospital encounters by age group",
            labels={"age_group_display": "Age group", "encounters": "Encounters"},
            color="encounters",
            color_continuous_scale="Blues",
        )
        fig.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig, use_container_width=True)

    with demographics:
        st.subheader("Demographic analysis")
        col1, col2 = st.columns(2)
        with col1:
            gender_counts = filtered.groupby("gender_display").size().reset_index(name="encounters")
            fig = px.bar(gender_counts, x="gender_display", y="encounters", color="gender_display", title="Encounters by gender")
            fig.update_layout(showlegend=False, xaxis_title="Gender", yaxis_title="Encounters")
            st.plotly_chart(fig, use_container_width=True)
        with col2:
            age_counts = filtered.groupby("age_group_display").size().reset_index(name="encounters")
            fig = px.pie(age_counts, names="age_group_display", values="encounters", title="Age-group composition")
            st.plotly_chart(fig, use_container_width=True)

    with readmission:
        st.subheader("Readmission analysis")
        col1, col2 = st.columns(2)
        with col1:
            counts = filtered.groupby("readmission_display").size().reset_index(name="encounters")
            fig = px.bar(
                counts,
                x="readmission_display",
                y="encounters",
                color="readmission_display",
                title="Readmission categories",
            )
            fig.update_layout(showlegend=False, xaxis_title="Category", yaxis_title="Encounters")
            st.plotly_chart(fig, use_container_width=True)
        with col2:
            stay = (
                filtered.groupby("readmission_display", as_index=False)["time_in_hospital"]
                .mean()
                .rename(columns={"time_in_hospital": "average_days"})
            )
            fig = px.bar(
                stay,
                x="readmission_display",
                y="average_days",
                color="readmission_display",
                title="Average hospital stay by readmission category",
            )
            fig.update_layout(showlegend=False, xaxis_title="Category", yaxis_title="Average stay (days)")
            st.plotly_chart(fig, use_container_width=True)
        st.dataframe(counts, use_container_width=True, hide_index=True)

    with performance:
        st.subheader("Processing performance")
        benchmark = load_benchmark()
        fig = px.bar(
            benchmark,
            x="engine",
            y="seconds",
            color="engine",
            text="seconds",
            title="Processing time comparison",
            labels={"engine": "Processing engine", "seconds": "Seconds"},
        )
        fig.update_traces(texttemplate="%{text:.2f}s", textposition="outside")
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(benchmark, use_container_width=True, hide_index=True)
        st.caption("Times may vary slightly between runs because of machine load and Spark startup overhead.")

    with methodology:
        st.subheader("How the Big Data pipeline works")
        st.markdown(
            """
            1. **Cleaning:** Python/pandas treats question marks as missing values and creates readable age and readmission labels.
            2. **Storage:** the cleaned CSV is uploaded to `/healthcare_project/input` in HDFS.
            3. **MapReduce:** the mapper emits category-value pairs and the reducer sums values for each key.
            4. **Spark:** PySpark reads the HDFS data and performs groupBy, aggregation and ranking operations.
            5. **Validation:** readmission counts are compared across pandas, MapReduce and Spark.
            """
        )
        st.code(
            "hdfs dfs -ls -h /healthcare_project/input\n"
            "python scripts\\06_spark_analysis.py\n"
            "python scripts\\07_benchmark.py",
            language="text",
        )
        st.success("The dashboard is ready for a live project demonstration.")


if __name__ == "__main__":
    main()
