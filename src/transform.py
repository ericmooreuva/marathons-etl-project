"""Transforming: clean up results, add groups, join tables, and summarize races./"""
import pandas as pd

MARATHON_MILES = 26.2188
MIN_MINUTES = 120     # faster than the world record(2:00:35) is impossible
MAX_MINUTES = 1080    # 18 hours. slower is data erorr
AGE_BINS = [13, 17, 34, 39, 44, 49, 54, 59, 64, 69, 74, 79, 99]
AGE_LABELS = ['14-17', '18-34', '35-39', '40-44', '45-49', '50-54', '55-59',
              '60-64', '65-69', '70-74', '75-79', '80+']
NEW_NAMES = {'Name': 'name', 'Sex': 'sex', 'Age': 'age', 'Gun Time': 'gun_time',
             'Place': 'place', 'Time': 'net_minutes', 'Year': 'year', 'Marathon': 'marathon'}


def clean_results(results):
    """cleans results by renaming columns, rejecting rows, impossible times,
	any duplicates. returns (clean, rejected) where rejected is the amount of
	rows dropped.
    """
    df = results.rename(columns=NEW_NAMES)
    df['name'] = df['name'].str.strip()
    place_number = pd.to_numeric(df['place'], errors='coerce')
    aligned = df[place_number.notna() | df['place'].isna()].copy()
    aligned['place'] = place_number
    valid = aligned[aligned['net_minutes'].between(MIN_MINUTES, MAX_MINUTES)]
    deduped = valid.drop_duplicates(subset=['name', 'sex', 'age', 'net_minutes', 'year', 'marathon'])
    rejected = {'misaligned_row': len(df) - len(aligned),
                'invalid_time': len(aligned) - len(valid),
                'duplicate': len(valid) - len(deduped)}
    return deduped.copy(), rejected


def add_fields(df):
    """adds pace, finish time in hours, gun time in min, delays, and age groups.
	Any age outside of 14-99 wont be in an age group.
    """
    df['pace_min_per_mile'] = (df['net_minutes'] / MARATHON_MILES).round(2)
    df['finish_hours'] = (df['net_minutes'] / 60).round(3)
    parts = df['gun_time'].str.split(':')
    df['gun_minutes'] = (parts.str[0].astype(float) * 60 + parts.str[1].astype(float)
                         + parts.str[2].astype(float) / 60).round(2)
    df['start_delay_minutes'] = (df['gun_minutes'] - df['net_minutes']).round(2)
    df.loc[df['start_delay_minutes'] < 0, 'start_delay_minutes'] = None  # gun before net is impossible
    df['age_group'] = pd.cut(df['age'], bins=AGE_BINS, labels=AGE_LABELS)
    return df


def add_bq(df, marathons, standards):
    """ Combine race details and the Boston qualifying time standard, highlight qualifying bq times.
	Standard is determined by the date of running the race. x > 2002, 2002 < x < summer 2011, to fall 2011 < x. 
	is_bq is either 1 or 0, and blank for U18 or no age recorded.
    """
    df = pd.merge(df, marathons, on='marathon')
    df['bq_era'] = '1990-2002'
    df.loc[df['year'] >= 2002, 'bq_era'] = '2003-2012'
    df.loc[df['year'] * 100 + df['month'] >= 201110, 'bq_era'] = '2013-2019'
    df['age_group'] = df['age_group'].astype(str)
    df = pd.merge(df, standards, on=['bq_era', 'sex', 'age_group'], how='left')
    df['is_bq'] = (df['net_minutes'] <= df['standard_minutes'] + df['grace_minutes']).astype(float)
    df.loc[df['standard_minutes'].isna(), 'is_bq'] = None
    df.loc[df['age_group'] == 'nan', 'age_group'] = None
    return df


def summarize_races(df):
    """ 1 row per year and marathon. (finishers, share of woman, median time, bq rate.
	bq_rate is only 18 y/o or older. 
    """
    df = df.copy()
    df['is_woman'] = df['sex'] == 'F'
    df['bq_known'] = df['is_bq'].notna()
    return (df
            .groupby(['marathon', 'race_name', 'year'])
            .agg(finishers=('name', 'count'),
                 women_share=('is_woman', 'mean'),
                 winning_minutes=('net_minutes', 'min'),
                 median_minutes=('net_minutes', 'median'),
                 bq_rate=('is_bq', 'mean'),
                 bq_known_share=('bq_known', 'mean'))
            .reset_index()
            .round(3))


def summarize_year_sex(df):
    """Finishers, median pace, and BQ rate by year and sex."""
    return (df
            .groupby(['year', 'sex'])
            .agg(finishers=('name', 'count'),
                 median_pace_min_per_mile=('pace_min_per_mile', 'median'),
                 bq_rate=('is_bq', 'mean'))
            .reset_index()
            .round(3))


def transform(results, marathons, standards):
    """Run every transformation. Returns (outputs, rejected) dictionaries"""
    clean, rejected = clean_results(results)
    finishers = add_bq(add_fields(clean), marathons, standards)
    outputs = {'finishers': finishers,
               'race_summary': summarize_races(finishers),
               'pace_by_year_sex': summarize_year_sex(finishers)}
    return outputs, rejected
