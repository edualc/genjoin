import os
import sys
sys.path.append(os.getcwd())
import numpy as np
import pandas as pd

import argparse

from src.database.query_loader import QueryLoader
from src.encoding.join_graph import JoinGraph, JoinType, RedundantJoinException, JoinNotPossibleException
from src.database.selectivity_extractor import PostgresSelectivityExtractor, SelectivityExtractorCannotExtractException, WORKLOADS
from src.encoding.encoder import QueryEncoder, PlanEncoder
from src.database.postgres_executor import PostgresExecutor
from src.database.utils import PlanHinter, PlanParser, gather_join_order
from src.utils.query_helper import parse_sql_query
from scripts.generating.create_full_plan_data import gather_exec_time

from tqdm.auto import tqdm


def main(args):
    executor = PostgresExecutor.create_postgres_engine(statement_timeout=args.timeout)
    ql = QueryLoader(workload=args.workload)

    data = []

    for qid in tqdm(ql.queries(), total=len(ql.queries()), desc='Iterating over queries...'):
        qid = qid.split('.')[0]
        query = ql.get_query(qid)

        execution_times, is_timeout, planning_time = gather_exec_time(query, 
                                                                        executor, 
                                                                        statement_timeout=args.timeout, 
                                                                        n_runs=args.n_runs, 
                                                                        return_all=True, 
                                                                        return_planning_time=True)

        print(f'Query {qid}')
        for i, execution_time in enumerate(execution_times):
            data.append({
                    'query_id': qid,
                    'workload': args.workload,
                    'execution_time': execution_time,
                    'is_timeout': is_timeout,
                    'planning_time': planning_time,
                    'run_id': i,
                    'method': 'PostgreSQL'
            })
            print(f'\trun {i}, execution time: {execution_time:.2f}, planning time: {planning_time:.2f}, is timeout: {is_timeout}')


    import code; code.interact(local=dict(globals(), **locals()))
    df = pd.DataFrame(data)
    df.to_csv(f'data/processed/postgres__{args.workload}__execution_times.csv', index=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--workload', type=str, default='stack')
    parser.add_argument('--n_runs', type=int, default=5)
    parser.add_argument('--timeout', type=int, default=int(2 * 60 * 1000))

    args = parser.parse_args()
    main(args)
