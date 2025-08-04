import os
import sqlite3
import argparse

import pandas as pd

def read_sqlite(path):
    con = sqlite3.connect(path)

    df_m = pd.read_sql_query("SELECT * from measurements", con)
    df_q = pd.read_sql_query("SELECT * from queries", con)
    df_o = pd.read_sql_query("SELECT * from query_optimizer_configs", con)

    df = df_m.merge(df_o, left_on='query_optimizer_config_id', right_on='id').merge(df_q, left_on='query_id', right_on='id')

    print(f"Showing content of {path} SQLITE database:")
    print(f"Number of queries: {df['query_path'].nunique()}")
    if df['query_path'].nunique() in [112, 113]:
        return
    print('=================================================')
    print()
    for query_path, group in df.groupby('query_path'):
        num_entries = group.shape[0]
        print(query_path, num_entries, '' if num_entries > 0 else '\t***')

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--path', type=str, help='Path to the database')
    args = parser.parse_args()

    read_sqlite(args.path)

if __name__ == '__main__':
    main()
