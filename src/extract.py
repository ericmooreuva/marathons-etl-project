"""Extracting. looks at marathon results and my two lookup tables"""
import pandas as pd

RESULT_COLUMNS = ['Name', 'Sex', 'Age', 'Gun Time', 'Place', 'Time', 'Year', 'Marathon']
MARATHON_COLUMNS = ['marathon', 'race_name', 'city', 'state', 'month']
STANDARD_COLUMNS = ['bq_era', 'sex', 'age_group', 'standard_minutes', 'grace_minutes']


def check_columns(df, required, name):
    """raises error in case of missing column"""
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise ValueError(f"{name} is missing columns: {missing}")


def extract(data_dir, results_file="marathon_results.csv"):
    """reads results, marathons.csv, bq_standards from data_dir. returns tuple with required columns.
    """
    results = pd.read_csv(f"{data_dir}/{results_file}", low_memory=False)
    marathons = pd.read_csv(f"{data_dir}/marathons.csv")
    standards = pd.read_csv(f"{data_dir}/bq_standards.csv")
    check_columns(results, RESULT_COLUMNS, results_file)
    check_columns(marathons, MARATHON_COLUMNS, "marathons.csv")
    check_columns(standards, STANDARD_COLUMNS, "bq_standards.csv")
    return results[RESULT_COLUMNS], marathons, standards
