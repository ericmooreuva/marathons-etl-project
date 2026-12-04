"""Run the marathon results in ETL pipeline: extract, transform, load."""
import argparse
import json
import time

import pandas as pd

from extract import extract
from transform import transform
from load import load, load_mysql


def run(data_dir, output_dir, results_file="marathon_results.csv"):
    """Run all stages and return as a dictionary."""
    start = time.time()
    results, marathons, standards = extract(data_dir, results_file)
    outputs, rejected = transform(results, marathons, standards)
    written = load(outputs, output_dir)
    db_rows = load_mysql(outputs['finishers'], 'marathon_finishers')
    metrics = {'results_read': len(results),
               'rejected_total': sum(rejected.values()),
               'finishers_written': written['finishers'],
               'race_years_written': written['race_summary'],
               'mysql_rows': db_rows,
               'elapsed_seconds': round(time.time() - start, 2)}
    for reason in rejected:
        metrics[reason] = rejected[reason]
    pd.DataFrame([metrics]).to_csv(f"{output_dir}/run_metrics.csv", index=False)
    return metrics


def main():
    parser = argparse.ArgumentParser(description="Clean and summarize marathon results (2000-2019).")
    parser.add_argument("--data-dir", default="data", help="folder with the results file, marathons.csv, and bq_standards.csv")
    parser.add_argument("--output-dir", default="output", help="folder for the output files (mount it)")
    parser.add_argument("--results-file", default="marathon_results.csv", help="results CSV inside --data-dir")
    args = parser.parse_args()
    metrics = run(args.data_dir, args.output_dir, results_file=args.results_file)
    print(json.dumps(metrics, indent=2))
    print(f"Output saved in {args.output_dir}/")


if __name__ == "__main__":
    main()
