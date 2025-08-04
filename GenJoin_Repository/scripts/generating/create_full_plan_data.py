import os
import sys
sys.path.append(os.getcwd())
import numpy as np
import pandas as pd
import json
import argparse

import torch

from src.database.query_loader import QueryLoader
from src.encoding.database_graph import DatabaseGraph
from src.encoding.join_graph import JoinGraph, SimpleJoinGraph, JoinType, RedundantJoinException, JoinNotPossibleException
from src.database.selectivity_extractor import PostgresSelectivityExtractor, SelectivityExtractorCannotExtractException, WORKLOADS
from src.encoding.encoder import QueryEncoder, PlanEncoder
from src.database.postgres_executor import PostgresExecutor
from src.database.utils import PlanHinter, PlanParser, gather_join_order
from src.utils.query_helper import parse_sql_query
from src.utils.path_helper import DB_CONFIG

from tqdm.auto import tqdm


DEMO_BASE_PATH = 'data/demonstrations/'  # 'data/demonstrations/JOB'
PROCESSED_BASE_PATH = 'data/processed/'
DEMO_TYPE = 'cvae' # 'job_lt5_sec'
N_RUNS = 5
np.random.seed(1234)
torch.manual_seed(1234)


def gather_exec_time(query, executor, n_runs=3, return_all=False, return_planning_time=False): 
    """
    Query should be already with EXPLAIN (ANALYZE, ...)!
    """
    
    is_timeout = False
    try:
        execution_time, execution_times, planning_time = executor.get_exec_time(query, log_execution=False, return_all=True, n_runs=n_runs, return_planning_time=True)
    except Exception as e:
        is_timeout = True
    else:
        if execution_time is None:
            is_timeout = True
            execution_time = executor.statement_timeout
            execution_times = [execution_time] * n_runs
            planning_time = 0
    if return_planning_time:
        if return_all:
            return execution_times, is_timeout, planning_time
        else:
            return execution_time, is_timeout, planning_time
    else:
        if return_all:
            return execution_times, is_timeout
        else:
            return execution_time, is_timeout


def generate_encoding(join_graph, hinter, executor=None, selectivity_extractor=None, n_runs=3):
 
    # Making random query plan based on random hints coming from vector
    plan_enc = PlanEncoder.encode(join_graph)
    plan_query = hinter.vec_to_hint(join_graph, plan_enc.numpy())
    plan_exec_times, _ = gather_exec_time(plan_query, executor=executor, n_runs=n_runs,
                                          return_all=True)
    # plan_exec_times__log = torch.log(1+torch.tensor(plan_exec_times))
    plan_exec_times = torch.tensor(plan_exec_times)

    return plan_enc, plan_exec_times
    

def main(args):
    WORKLOAD_NAME = args.workload
    SCHEMA_FOLDER = WORKLOADS[WORKLOAD_NAME]
    
    # based on timeout when generating queries; JOB: 1.5, STACK: 0.15
    if WORKLOAD_NAME == 'stack':
        TIMEOUT = 0.15 * 60 * 1000
    elif WORKLOAD_NAME == 'join_order_benchmark' or WORKLOAD_NAME == 'join_order_benchmark_light':
        TIMEOUT = 15 * 60 * 1000
    
    executor = PostgresExecutor.create_postgres_engine(local_port=DB_CONFIG[WORKLOAD_NAME]['DB_PORT'],
                                                       db_name=DB_CONFIG[WORKLOAD_NAME]['DB_NAME'],
                                                       statement_timeout=TIMEOUT)
    
    load_hinter = """
    LOAD 'pg_hint_plan';
    SET pg_hint_plan.enable_hint_table TO off;
    """
    executor.execute(load_hinter)
    
    selectivity_extractor = PostgresSelectivityExtractor(workload_name=WORKLOAD_NAME,
                                                         executor=executor)
    database_graph = DatabaseGraph(selectivity_extractor=selectivity_extractor, workload_name=WORKLOAD_NAME)
    hinter = PlanHinter()
    ql = QueryLoader(WORKLOAD_NAME)
    base_path = os.path.join(DEMO_BASE_PATH, SCHEMA_FOLDER, DEMO_TYPE)
    
    pg_results = []
    ordered_joins = dict()

    for qid in tqdm(ql.queries(), total=len(ql.queries()), desc='Parsing JOIN order to create data for queries...'):
        qid = qid.split('.')[0]
        print(f'Starting {qid} ...')
        if WORKLOAD_NAME == 'join_order_benchmark_light':
            if '21' in qid:
                print(f'Skipping query {qid} as it has problems with allocating memory ...')
                continue
        
        all_plan_enc = []
        all_exec_times = []
        
        query = ql.get_query(qid)
        query_path = os.path.join(base_path, qid)
        if os.path.exists(query_path):
            # all_query_enc = torch.load(os.path.join(query_path, 'query_enc.pt'))
            # all_plan_enc = torch.load(os.path.join(query_path, 'plan_enc.pt'))
            # all_exec_times = torch.load(os.path.join(query_path, 'exec_times.pt'))
            continue
        else:
            os.makedirs(query_path)
            
        jg = SimpleJoinGraph(query, workload_name=WORKLOAD_NAME, 
                       selectivity_extractor=selectivity_extractor, database_graph=database_graph)
        query_enc = QueryEncoder.encode(jg)
        all_query_enc = [query_enc]
        
        # Get times from PostgreSQL
        joins, pg_times, pg_planning_time = gather_join_order(query, executor=executor,
                                                              for_postgres=True, 
                                                              n_runs=N_RUNS,
                                                              return_planning_time=True)
        ordered_joins[qid] = joins
        pg_results.append(('PostgreSQL', 0, None, qid, None, 0, pg_planning_time, pg_times[-3]))
        pg_results.append(('PostgreSQL', 1, None, qid, None, 0, pg_planning_time, pg_times[-2]))
        pg_results.append(('PostgreSQL', 2, None, qid, None, 0, pg_planning_time, pg_times[-1]))
        print(sum(pg_times[-3:]) / 3, pg_planning_time)
        
        counter = 0
        for _ in range(200):
            try:
                plan_enc, exec_times = generate_encoding(jg, hinter, executor=executor, selectivity_extractor=selectivity_extractor, n_runs=N_RUNS)
            except JoinNotPossibleException as e:
                print(f"Cannot encode query {i}:\t{e}")
                continue
            
            # 2024-02-28 suli TODO: we might have not enough values from execution because of errors
            # as of now just skipping such situations during training data generation
            if len(exec_times) == N_RUNS:
                counter += 1
                all_plan_enc.append(plan_enc)
                all_exec_times.append(exec_times[-3:])
                # overwrite intermediate results & save them
                torch.save(torch.stack(all_query_enc), os.path.join(query_path, 'query_enc.pt'))
                torch.save(torch.stack(all_plan_enc), os.path.join(query_path, 'plan_enc.pt'))
                torch.save(torch.stack(all_exec_times), os.path.join(query_path, 'exec_times.pt'))
        
        print(f'Generated {counter} training data samples for query {qid}')
        
    pg_df = pd.DataFrame(pg_results, columns=['method', 'run_id', 'experiment', 
                                              'query_ident', 'split', 'inference_time',
                                              'planning_time', 'execution_time'])
    pg_df.to_csv(os.path.join(PROCESSED_BASE_PATH, SCHEMA_FOLDER, 'postgres16_execution_time.csv'), index=False)
    with open(os.path.join(PROCESSED_BASE_PATH, SCHEMA_FOLDER, 'postgres16_ordered_joins.json'), 'w') as file:
        file.write(json.dumps([ordered_joins]))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--workload', type=str, required=True, help='Defines the worload to be used, i.e. as of now only `join_order_benchmark` for JOB or `stack` for STACK.')
    args = parser.parse_args()
    
    main(args)
