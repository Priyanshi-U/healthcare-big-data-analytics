"""Run the healthcare analysis with Apache Spark on HDFS."""

from time import perf_counter

from pyspark.sql import SparkSession, functions as F


INPUT = "hdfs://localhost:9000/healthcare_project/input/healthcare_cleaned.csv"
OUTPUT = "hdfs://localhost:9000/healthcare_project/spark_output"


def write_csv(frame, path: str) -> None:
    frame.write.mode("overwrite").option("header", True).csv(path)


def main() -> None:
    started = perf_counter()
    spark = (
        SparkSession.builder
        .master("local[*]")
        .appName("HealthcareDatasetAnalysis")
        .config("spark.ui.showConsoleProgress", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")

    df = (
        spark.read.option("header", True).option("inferSchema", True).csv(INPUT)
        .withColumn("time_in_hospital", F.col("time_in_hospital").cast("double"))
    )
    total_records = df.count()

    age_counts = df.groupBy("age_group").count().orderBy("age_group")
    gender_counts = df.groupBy("gender").count().orderBy(F.desc("count"))
    readmission_counts = df.groupBy("readmission_status").count().orderBy(F.desc("count"))
    stay_by_readmission = (
        df.groupBy("readmission_status")
        .agg(F.round(F.avg("time_in_hospital"), 2).alias("average_stay_days"))
        .orderBy("readmission_status")
    )
    top_diagnoses = (
        df.groupBy("diag_1")
        .count()
        .orderBy(F.desc("count"))
        .limit(10)
    )

    write_csv(age_counts, f"{OUTPUT}/age_group_counts")
    write_csv(gender_counts, f"{OUTPUT}/gender_counts")
    write_csv(readmission_counts, f"{OUTPUT}/readmission_counts")
    write_csv(stay_by_readmission, f"{OUTPUT}/average_stay_by_readmission")
    write_csv(top_diagnoses, f"{OUTPUT}/top_diagnoses")

    elapsed = perf_counter() - started
    print(f"Spark analysed {total_records:,} records")
    print(f"Execution time: {elapsed:.2f} seconds")
    print("\nReadmission results:")
    readmission_counts.show(truncate=False)
    print("\nAverage stay results:")
    stay_by_readmission.show(truncate=False)
    print(f"Spark results written to: {OUTPUT}")

    spark.stop()


if __name__ == "__main__":
    main()
