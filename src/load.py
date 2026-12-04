"""Load. save csv files an a MySQL table if needed"""
import os

import pandas as pd
from sqlalchemy import create_engine, text


def save_csv(df, output_dir, name):
    """Write df to output_dir/name.csv and return its path"""
    path = f"{output_dir}/{name}.csv"
    df.to_csv(path, index=False)
    return path


def load(outputs, output_dir):
    """Save each output in a csv file. Returns dictionary of rows per file"""
    written = {}
    for name, df in outputs.items():
        save_csv(df, output_dir, name)
        written[name] = len(df)
    return written


def load_mysql(df, table):
    """upload df to MYSQL with to_sql. skips if DBHOST is empty"""
    DBHOST = os.environ.get("DBHOST")
    DBUSER = os.environ.get("DBUSER")
    DBPASS = os.environ.get("DBPASS")
    DBNAME = os.environ.get("DBNAME")
    if not all([DBHOST, DBUSER, DBPASS, DBNAME]):
        print("MySQL not configured (DBHOST, DBUSER, DBPASS, DBNAME): skipping database load")
        return 0
    url = f"mysql+mysqlconnector://{DBUSER}:{DBPASS}@{DBHOST}:3306/{DBNAME}"
    engine = create_engine(url)
    try:
        df.to_sql(table, con=engine, if_exists="replace", index=False)
        with engine.connect() as conn:
            count = conn.execute(text(f"SELECT COUNT(*) FROM `{table}`")).scalar()
        print(f"Uploaded {count} rows to {DBNAME}.{table}")
        return count
    finally:
        engine.dispose()
