# Copyright 2022 Intel Corporation
# SPDX-License-Identifier: MIT
#
"""This module coordinates the query span approximation and the generation of new optimizer configurations for a query"""
import time
import connectors.connector
import storage
from autosteer.optimizer_config import HintSetExploration
from utils.custom_logging import logger
from utils.config import read_config
from utils.util import read_sql_file, hash_sql_result, hash_query_plan


def register_query_config_and_measurement(query_path, disabled_rules, logical_plan, timed_result=None, initial_call=False) -> bool:
    """Register a new optimizer configuration and return whether the plan was already known"""

    result_fingerprint = hash_sql_result(timed_result.result) if timed_result is not None else None
    if timed_result is not None and not storage.register_query_fingerprint(query_path, result_fingerprint):
        logger.warning('Result fingerprint=%s does not match existing fingerprint!', result_fingerprint)

    plan_hash = int(hash_query_plan(str(logical_plan)), 16) & ((1 << 31) - 1)

    is_duplicate = storage.register_query_config(query_path, disabled_rules, logical_plan, plan_hash)
    if is_duplicate:
        logger.info('Plan is already known (according to hash)')
    if not initial_call and timed_result is not None:
        storage.register_measurement(
            query_path,
            disabled_rules,
            walltime=timed_result.time_usecs,
            input_data_size=0,
            nodes=1,
            plantime=timed_result.plantime*1000.0,
            exectime=timed_result.exectime*1000.0
        )
    return is_duplicate


def explore_optimizer_configs(connector: connectors.connector.DBConnector, query_path):
    """Use dynamic programming to find good optimizer configs"""
    logger.info('Start exploring optimizer configs for query %s', query_path)
    sql_query = read_sql_file(query_path)

    hint_set_exploration = HintSetExploration(query_path)
    num_duplicate_plans = 0
    while hint_set_exploration.has_next():
        start = time.time()
        hint_sets = hint_set_exploration.next()
        connector.set_disabled_knobs(hint_sets)
        query_plan = connector.explain(sql_query)
        # Check if a new query plan is generated
        if register_query_config_and_measurement(query_path, hint_set_exploration.get_disabled_opts_rules(), query_plan, timed_result=None, initial_call=True):
            num_duplicate_plans += 1
            continue
        inference_time_ms__explore_config = (time.time() - start) * 1000.0
        storage.register_inference(query_path, inference_time_ms__explore_config, 'explore_config', f"{','.join(hint_sets)}")
        
        execute_hint_set(hint_set_exploration, connector, query_path, sql_query, query_plan)
    logger.info('Found %s duplicated query plans!', num_duplicate_plans)


def execute_hint_set(config: HintSetExploration, connector: connectors.connector.DBConnector, query_path: str, sql_query: str, query_plan: str):
    """Execute and register measurements for an optimizer configuration"""
    # Query is already executed once with initial_call = True in #explore_optimizer_configs before
    num_repetitions = int(read_config()['autosteer']['repeats'])
    results = []

    for _ in range(num_repetitions):
        try:
            timed_result = connector.execute(sql_query, force_explain=True)
            results.append(timed_result)
        # pylint: disable=broad-except
        except Exception as e:
            logger.fatal('Optimizer %s cannot be disabled for %s - skip this config. The error: %s', config.get_disabled_opts_rules(), query_path, e)
            time.sleep(10)
            connector.close()
            time.sleep(10)
            connector.connect()
            return

    # lehl@2024-05-30: Changing the execution to only keep the final (of 3) executions rather than writing down
    # all and extracting the median. In line with our other experiments (see https://arxiv.org/abs/2309.01551)
    if len(results) == (num_repetitions):
        register_query_config_and_measurement(query_path, config.get_disabled_opts_rules(), query_plan, results[-1])
