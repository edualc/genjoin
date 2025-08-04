import random
random.seed(113)

import argparse
import json
import pandas as pd
from tqdm.auto import tqdm

from ImportantConfig import Config
from PGUtils import PGGRunner


def load_queries(queries_path):
    with open(queries_path) as f:
        queries = json.load(f)
    return queries



def main(args):
    train_queries = load_queries(f'workload/{args.workload}__random_split_a__train.json')
    test_queries = load_queries(f'workload/{args.workload}__random_split_a__test.json')
    df = pd.DataFrame(train_queries + test_queries, columns=['query', 'query_ident', '_0']).sort_values(['query_ident'])

    config = Config()
    pgrunner = PGGRunner(
        config.database,
        config.user,
        config.password,
        config.ip,
        config.port,
        need_latency_record=True,
        latency_file=config.latency_file
    )

    count_without_timeout = 0
    workload_iteration = 0

    while True:
        for i, row in tqdm(df.iterrows(), total=len(df), desc=f"{args.workload} iteration {workload_iteration}"):
            query = row['query']
            plan_json = pgrunner.getAnalysePlanJson(query, args.timeout_ms)

            if plan_json['timeout']:
                count_without_timeout = 0
                print(f"\t{args.timeout_ms//1000} s timeout on query {row['query_ident']}")

        workload_iteration += 1
        count_without_timeout += 1

        if count_without_timeout > args.min_iterations_without_fail:
            break


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--workload', default='JOB', type=str)
    parser.add_argument('--min_iterations_without_fail', default=2, type=int)
    parser.add_argument('--timeout_ms', default=20*1000, type=int)

    args = parser.parse_args()
    main(args)
