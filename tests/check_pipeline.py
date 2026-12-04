"""Checks the ETL pipeline. run: python tests/check_pipeline.py

tests/data/marathon_results.csv has 8 rows with known answers:
- RUNNER A: 3:04:30 at Chicago 2019, men 18-34 standard 3:05:00 -> BQ; listed twice (duplicate)
- RUNNER B and C: same 190.5 minutes; 2010 standard 3:10 + 59 s grace -> BQ, 2019 -> no BQ
- RUNNER D: age 0 -> kept, blank age group and blank is_bq
- Gerald: '(M38)' in Place -> misaligned row, rejected
- RUNNER G: 95.5 minutes, faster than the world record -> rejected
- RUNNER H: woman 45, 239 minutes at Chicago, October 2011 -> new standard 3:55 -> no BQ
"""
import pandas as pd

from extract import extract
from transform import transform, clean_results, add_fields, add_bq
from load import load
from pipeline import run

TEST_DATA = "tests/data"
TMP_DIR = "/tmp"


def test_extract_reads_records_and_fields():
    # known input: 8 results, 10 marathons, 66 standards with the required columns
    results, marathons, standards = extract(TEST_DATA)
    assert len(results) == 8
    assert len(marathons) == 10
    assert len(standards) == 66
    assert list(results.columns) == ['Name', 'Sex', 'Age', 'Gun Time', 'Place', 'Time', 'Year', 'Marathon']


def test_transform_calculates_pace_and_bq():
    # RUNNER A: 184.5 min -> 7.04 min/mile, gun 186 min, 1.5 min start delay, BQ in 2019
    results, marathons, standards = extract(TEST_DATA)
    clean, rejected = clean_results(results)
    df = add_bq(add_fields(clean), marathons, standards)
    a = df.query("name == 'RUNNER A'").iloc[0]
    assert a['pace_min_per_mile'] == 7.04
    assert a['gun_minutes'] == 186.0
    assert a['start_delay_minutes'] == 1.5
    assert a['age_group'] == '18-34'
    assert a['bq_era'] == '2013-2019'
    assert a['is_bq'] == 1
    # Same time, different standard: 2010 has the 59-second grace, 2019 does not
    assert df.query("name == 'RUNNER B'")['is_bq'].iloc[0] == 1
    assert df.query("name == 'RUNNER C'")['is_bq'].iloc[0] == 0
    # October 2011 already uses harder standard
    h = df.query("name == 'RUNNER H'").iloc[0]
    assert h['bq_era'] == '2013-2019'
    assert h['standard_minutes'] == 235
    assert h['is_bq'] == 0


def test_invalid_and_missing_values():
    # Misaligned row, impossible time, and duplicate are rejected; age 0 is kept with blanks
    results, marathons, standards = extract(TEST_DATA)
    outputs, rejected = transform(results, marathons, standards)
    assert rejected == {'misaligned_row': 1, 'invalid_time': 1, 'duplicate': 1}
    d = outputs['finishers'].query("name == 'RUNNER D'")
    assert len(d) == 1
    assert d['age_group'].isna().iloc[0]
    assert d['is_bq'].isna().iloc[0]


def test_load_writes_expected_fields_and_values():
    # The saved race summary has the expected columns and Chicago 2019's values
    results, marathons, standards = extract(TEST_DATA)
    outputs, rejected = transform(results, marathons, standards)
    written = load(outputs, TMP_DIR)
    saved = pd.read_csv(f"{TMP_DIR}/race_summary.csv")
    assert written['race_summary'] == 4
    assert list(saved.columns) == ['marathon', 'race_name', 'year', 'finishers', 'women_share',
                                   'winning_minutes', 'median_minutes', 'bq_rate', 'bq_known_share']
    chicago = saved.query("marathon == 'Chicago' and year == 2019").iloc[0]
    assert chicago['finishers'] == 2
    assert chicago['median_minutes'] == 187.5
    assert chicago['bq_rate'] == 0.5
    assert chicago['bq_known_share'] == 1.0


def test_complete_pipeline_output():
    # Extract - load on the fixed sample gives these finishers and summary
    metrics = run(TEST_DATA, TMP_DIR)
    finishers = pd.read_csv(f"{TMP_DIR}/finishers.csv")
    summary = pd.read_csv(f"{TMP_DIR}/pace_by_year_sex.csv")
    assert list(finishers['name']) == ['RUNNER A', 'RUNNER B', 'RUNNER C', 'RUNNER D', 'RUNNER H']
    assert summary['year'].tolist() == [2010, 2011, 2019, 2019]
    assert summary['sex'].tolist() == ['M', 'F', 'F', 'M']
    assert summary['median_pace_min_per_mile'].tolist() == [7.27, 9.12, 8.77, 7.155]
    assert summary['bq_rate'].fillna(-1).tolist() == [1.0, 0.0, -1, 0.5]  # -1 = no known age
    assert metrics['results_read'] == 8
    assert metrics['rejected_total'] == 3
    assert metrics['finishers_written'] == 5


test_extract_reads_records_and_fields()
test_transform_calculates_pace_and_bq()
test_invalid_and_missing_values()
test_load_writes_expected_fields_and_values()
test_complete_pipeline_output()
print("All checks passed")
