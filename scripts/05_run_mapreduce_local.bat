@echo off
echo Running Hadoop Streaming mapper and reducer locally...
type data\processed\healthcare_cleaned.csv | python scripts\03_mapper.py | sort | python scripts\04_reducer.py > results\mapreduce_local_counts.tsv
echo Finished. Results saved to results\mapreduce_local_counts.tsv
type results\mapreduce_local_counts.tsv
