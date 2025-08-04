#!/bin/bash
# Test on all available splits on TEST data (JOB)

python scripts/testing/ablation_cvae.py --workload join_order_benchmark  --experiment BaseQuerySplitA --pg_live --dump --mode test
python scripts/testing/ablation_cvae.py --workload join_order_benchmark --experiment BaseQuerySplitB --pg_live --dump --mode test
python scripts/testing/ablation_cvae.py --workload join_order_benchmark --experiment BaseQuerySplitC --pg_live --dump --mode test

python scripts/testing/ablation_cvae.py --workload join_order_benchmark --experiment LeaveOneOutSplitA --pg_live --dump --mode test
python scripts/testing/ablation_cvae.py --workload join_order_benchmark --experiment LeaveOneOutSplitB --pg_live --dump --mode test
python scripts/testing/ablation_cvae.py --workload join_order_benchmark --experiment LeaveOneOutSplitC --pg_live --dump --mode test

python scripts/testing/ablation_cvae.py --workload join_order_benchmark --experiment RandomSplitA --pg_live --dump --mode test
python scripts/testing/ablation_cvae.py --workload join_order_benchmark --experiment RandomSplitB --pg_live --dump --mode test
python scripts/testing/ablation_cvae.py --workload join_order_benchmark --experiment RandomSplitC --pg_live --dump --mode test

python scripts/testing/ablation_cvae.py --workload join_order_benchmark  --experiment SlowSplit --pg_live --dump --mode test
