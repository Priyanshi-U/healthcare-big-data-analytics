"""Benchmark pandas, local Hadoop-style streaming, and Spark."""

from pathlib import Path
from subprocess import PIPE, Popen, run
from time import perf_counter
import sys

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "processed" / "healthcare_cleaned.csv"
MAPPER = ROOT / "scripts" / "03_mapper.py"
REDUCER = ROOT / "scripts" / "04_reducer.py"
SPARK = ROOT / "scripts" / "06_spark_analysis.py"
OUT = ROOT / "results" / "benchmark"


def benchmark_pandas() -> float:
    started = perf_counter()
    df = pd.read_csv(INPUT)
    df.groupby("readmission_status").size()
    return perf_counter() - started


def benchmark_mapreduce() -> float:
    started = perf_counter()
    with INPUT.open("r", encoding="utf-8", newline="") as source:
        mapper = Popen([sys.executable, str(MAPPER)], stdin=source, stdout=PIPE, text=True)
        sorter = Popen(["sort"], stdin=mapper.stdout, stdout=PIPE, text=True)
        assert mapper.stdout is not None
        mapper.stdout.close()
        reducer = Popen([sys.executable, str(REDUCER)], stdin=sorter.stdout, stdout=PIPE, text=True)
        assert sorter.stdout is not None
        sorter.stdout.close()
        reducer.communicate()
        mapper.wait()
        sorter.wait()
    return perf_counter() - started


def benchmark_spark() -> float:
    started = perf_counter()
    completed = run([sys.executable, str(SPARK)], stdout=PIPE, stderr=PIPE, text=True)
    if completed.returncode != 0:
        print(completed.stderr[-3000:])
        raise RuntimeError("Spark benchmark failed")
    return perf_counter() - started


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    print("Benchmarking pandas...")
    pandas_seconds = benchmark_pandas()
    print("Benchmarking local MapReduce...")
    mapreduce_seconds = benchmark_mapreduce()
    print("Benchmarking Spark; this may take about one minute...")
    spark_seconds = benchmark_spark()

    result = pd.DataFrame([
        {"engine": "pandas", "records": 101763, "seconds": round(pandas_seconds, 2)},
        {"engine": "Hadoop Streaming (local test)", "records": 101763, "seconds": round(mapreduce_seconds, 2)},
        {"engine": "Apache Spark", "records": 101763, "seconds": round(spark_seconds, 2)},
    ])
    result.to_csv(OUT / "benchmark.csv", index=False)
    print("\nBenchmark results:")
    print(result.to_string(index=False))
    print(f"\nSaved to: {OUT / 'benchmark.csv'}")


if __name__ == "__main__":
    main()
