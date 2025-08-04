# Copyright 2022 Intel Corporation
# SPDX-License-Identifier: MIT
#
"""Run AutoSteer's training mode to explore alternative query plans"""
from typing import Type
import storage
import os
import sys

import random
import numpy as np
import torch

import connectors.connector
from connectors import mysql_connector, duckdb_connector, postgres_connector, presto_connector, spark_connector
from utils.arguments_parser import get_parser
from utils.custom_logging import logger
from autosteer.dp_exploration import explore_optimizer_configs
from autosteer.query_span import run_get_query_span
from inference.train import train_tcnn

# "Data Collection"
def approx_query_span_and_run(connector_type: Type[connectors.connector.DBConnector], benchmark: str, query: str):
    run_get_query_span(connector_type, benchmark, query)
    connector = connector_type()
    explore_optimizer_configs(connector, f'{benchmark}/{query}')


# "Training + Eval"
def inference_mode(connector_type: Type[connectors.connector.DBConnector], benchmark: str, retrain: bool, create_datasets: bool, split_type: str, seed: str):
    train_tcnn(connector_type, benchmark, retrain, create_datasets, split_type, seed)


def get_connector_type(connector: str) -> Type[connectors.connector.DBConnector]:
    if connector == 'postgres':
        return postgres_connector.PostgresConnector
    elif connector == 'mysql':
        return mysql_connector.MySqlConnector
    elif connector == 'spark':
        return spark_connector.SparkConnector
    elif connector == 'presto':
        return presto_connector.PrestoConnector
    elif connector == 'duckdb':
        return duckdb_connector.DuckDBConnector
    logger.fatal('Unknown connector %s', connector)


def seed_libraries(new_seed: int):
    random.seed(new_seed)
    np.random.seed(new_seed)
    torch.manual_seed(new_seed)
    logger.info(f"Seeded `random`, `numpy` and `torch` with {new_seed}.")


# lehl@2024-06-03: Update the configs/<database>.cfg file so that different
# databases can be accessed without having to manually change the .cfg file
# every time.
#
def update_database_config(database, database_name):
    import configparser
    config = configparser.ConfigParser()
    config_file_path = os.path.dirname(__file__) + f'/configs/{database}.cfg'
    config.read(config_file_path)

    if args.database_name != config['DEFAULT']['DB_NAME']:
        logger.info(f"Changing `DB_NAME` in `configs/{database}.cfg` from `{config['DEFAULT']['DB_NAME']}` to `{database_name}`.")
        config['DEFAULT']['DB_NAME'] = database_name

        with open(config_file_path, 'w') as c:
            config.write(c)


if __name__ == '__main__':
    args = get_parser().parse_args()
    seed_libraries(args.seed)
    update_database_config(args.database, args.database_name)

    ConnectorType = get_connector_type(args.database)
    benchmark_name = args.benchmark.split('/')[-1]
    sqlite_database_subspace_with_name = f"{ConnectorType.get_name()}/{args.database_name}/{benchmark_name}/{args.split_type}/seed-{args.seed}"
    storage.TESTED_DATABASE = sqlite_database_subspace_with_name
    
    if benchmark_name not in ['join-order-benchmark', 'stack']:
        logger.fatal('This code was not tested with other benchmarks.')
        sys.exit(1)

    if args.benchmark is None or not os.path.isdir(args.benchmark):
        logger.fatal('Cannot access the benchmark directory containing the sql files with path=%s', args.benchmark)
        sys.exit(1)

    storage.BENCHMARK_ID = storage.register_benchmark(args.benchmark)

    if (args.inference and args.training) or (not args.inference and not args.training):
        logger.fatal('Specify either training or inference mode')
        sys.exit(1)

    if args.training:
        logger.info('Run AutoSteer\'s training mode')
        queries = sorted(list(filter(lambda q: q.endswith('.sql'), os.listdir(args.benchmark))))
        logger.info('Found the following SQL files: %s', queries)
        for query in queries:
            logger.info('run Q%s...', query)
            approx_query_span_and_run(ConnectorType, args.benchmark, query)

    elif args.inference:
        if args.database not in ['postgres', 'presto']:
            logger.fatal('Inference mode is only supported for PrestoDB and PostgreSQL at the moment.')
            sys.exit(1)
        logger.info('Run AutoSteer\'s inference mode')
        inference_mode(ConnectorType, args.benchmark, args.retrain, args.create_datasets, args.split_type, args.seed)
