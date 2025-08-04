#!/bin/bash
# Training on all available splits (JOB)

python scripts/training/train_cvae.py --workload join_order_benchmark --experiment BaseQuerySplitA --run_id 0
python scripts/training/train_cvae.py --workload join_order_benchmark --experiment BaseQuerySplitB --run_id 0
python scripts/training/train_cvae.py --workload join_order_benchmark --experiment BaseQuerySplitC --run_id 0

python scripts/training/train_cvae.py --workload join_order_benchmark --experiment LeaveOneOutSplitA --run_id 0
python scripts/training/train_cvae.py --workload join_order_benchmark --experiment LeaveOneOutSplitB --run_id 0
python scripts/training/train_cvae.py --workload join_order_benchmark --experiment LeaveOneOutSplitC --run_id 0

python scripts/training/train_cvae.py --workload join_order_benchmark --experiment RandomSplitA --run_id 0
python scripts/training/train_cvae.py --workload join_order_benchmark --experiment RandomSplitB --run_id 0
python scripts/training/train_cvae.py --workload join_order_benchmark --experiment RandomSplitC --run_id 0

python scripts/training/train_cvae.py --workload join_order_benchmark --experiment SlowSplit --run_id 0

python scripts/training/train_cvae.py --workload join_order_benchmark --experiment BaseQuerySplitA --run_id 1
python scripts/training/train_cvae.py --workload join_order_benchmark --experiment BaseQuerySplitB --run_id 1
python scripts/training/train_cvae.py --workload join_order_benchmark --experiment BaseQuerySplitC --run_id 1

python scripts/training/train_cvae.py --workload join_order_benchmark --experiment LeaveOneOutSplitA --run_id 1
python scripts/training/train_cvae.py --workload join_order_benchmark --experiment LeaveOneOutSplitB --run_id 1
python scripts/training/train_cvae.py --workload join_order_benchmark --experiment LeaveOneOutSplitC --run_id 1

python scripts/training/train_cvae.py --workload join_order_benchmark --experiment RandomSplitA --run_id 1
python scripts/training/train_cvae.py --workload join_order_benchmark --experiment RandomSplitB --run_id 1
python scripts/training/train_cvae.py --workload join_order_benchmark --experiment RandomSplitC --run_id 1

python scripts/training/train_cvae.py --workload join_order_benchmark --experiment SlowSplit --run_id 1

python scripts/training/train_cvae.py --workload join_order_benchmark --experiment BaseQuerySplitA --run_id 2
python scripts/training/train_cvae.py --workload join_order_benchmark --experiment BaseQuerySplitB --run_id 2
python scripts/training/train_cvae.py --workload join_order_benchmark --experiment BaseQuerySplitC --run_id 2

python scripts/training/train_cvae.py --workload join_order_benchmark --experiment LeaveOneOutSplitA --run_id 2
python scripts/training/train_cvae.py --workload join_order_benchmark --experiment LeaveOneOutSplitB --run_id 2
python scripts/training/train_cvae.py --workload join_order_benchmark --experiment LeaveOneOutSplitC --run_id 2

python scripts/training/train_cvae.py --workload join_order_benchmark --experiment RandomSplitA --run_id 2
python scripts/training/train_cvae.py --workload join_order_benchmark --experiment RandomSplitB --run_id 2
python scripts/training/train_cvae.py --workload join_order_benchmark --experiment RandomSplitC --run_id 2

python scripts/training/train_cvae.py --workload join_order_benchmark --experiment SlowSplit --run_id 2

# Test on all available splits on TEST data (JOB)

python scripts/testing/test_cvae.py --workload join_order_benchmark  --experiment BaseQuerySplitA --pg_live --dump --mode test
python scripts/testing/test_cvae.py --workload join_order_benchmark --experiment BaseQuerySplitB --pg_live --dump --mode test
python scripts/testing/test_cvae.py --workload join_order_benchmark --experiment BaseQuerySplitC --pg_live --dump --mode test

python scripts/testing/test_cvae.py --workload join_order_benchmark --experiment LeaveOneOutSplitA --pg_live --dump --mode test
python scripts/testing/test_cvae.py --workload join_order_benchmark --experiment LeaveOneOutSplitB --pg_live --dump --mode test
python scripts/testing/test_cvae.py --workload join_order_benchmark --experiment LeaveOneOutSplitC --pg_live --dump --mode test

python scripts/testing/test_cvae.py --workload join_order_benchmark --experiment RandomSplitA --pg_live --dump --mode test
python scripts/testing/test_cvae.py --workload join_order_benchmark --experiment RandomSplitB --pg_live --dump --mode test
python scripts/testing/test_cvae.py --workload join_order_benchmark --experiment RandomSplitC --pg_live --dump --mode test

python scripts/testing/test_cvae.py --workload join_order_benchmark  --experiment SlowSplit --pg_live --dump --mode test
