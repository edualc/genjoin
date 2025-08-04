#!/bin/bash
# Training on all available splits (STACK)

python scripts/training/train_cvae.py --workload stack --experiment BaseQuerySplitA --run_id 0
python scripts/training/train_cvae.py --workload stack --experiment BaseQuerySplitB --run_id 0
python scripts/training/train_cvae.py --workload stack --experiment BaseQuerySplitC --run_id 0

python scripts/training/train_cvae.py --workload stack --experiment LeaveOneOutSplitA --run_id 0
python scripts/training/train_cvae.py --workload stack --experiment LeaveOneOutSplitB --run_id 0
python scripts/training/train_cvae.py --workload stack --experiment LeaveOneOutSplitC --run_id 0

python scripts/training/train_cvae.py --workload stack --experiment RandomSplitA --run_id 0
python scripts/training/train_cvae.py --workload stack --experiment RandomSplitB --run_id 0
python scripts/training/train_cvae.py --workload stack --experiment RandomSplitC --run_id 0

python scripts/training/train_cvae.py --workload stack --experiment SlowSplit --run_id 0

python scripts/training/train_cvae.py --workload stack --experiment BaseQuerySplitA --run_id 1
python scripts/training/train_cvae.py --workload stack --experiment BaseQuerySplitB --run_id 1
python scripts/training/train_cvae.py --workload stack --experiment BaseQuerySplitC --run_id 1

python scripts/training/train_cvae.py --workload stack --experiment LeaveOneOutSplitA --run_id 1
python scripts/training/train_cvae.py --workload stack --experiment LeaveOneOutSplitB --run_id 1
python scripts/training/train_cvae.py --workload stack --experiment LeaveOneOutSplitC --run_id 1

python scripts/training/train_cvae.py --workload stack --experiment RandomSplitA --run_id 1
python scripts/training/train_cvae.py --workload stack --experiment RandomSplitB --run_id 1
python scripts/training/train_cvae.py --workload stack --experiment RandomSplitC --run_id 1

python scripts/training/train_cvae.py --workload stack --experiment SlowSplit --run_id 1

python scripts/training/train_cvae.py --workload stack --experiment BaseQuerySplitA --run_id 2
python scripts/training/train_cvae.py --workload stack --experiment BaseQuerySplitB --run_id 2
python scripts/training/train_cvae.py --workload stack --experiment BaseQuerySplitC --run_id 2

python scripts/training/train_cvae.py --workload stack --experiment LeaveOneOutSplitA --run_id 2
python scripts/training/train_cvae.py --workload stack --experiment LeaveOneOutSplitB --run_id 2
python scripts/training/train_cvae.py --workload stack --experiment LeaveOneOutSplitC --run_id 2

python scripts/training/train_cvae.py --workload stack --experiment RandomSplitA --run_id 2
python scripts/training/train_cvae.py --workload stack --experiment RandomSplitB --run_id 2
python scripts/training/train_cvae.py --workload stack --experiment RandomSplitC --run_id 2

python scripts/training/train_cvae.py --workload stack --experiment SlowSplit --run_id 2

# Test on all available splits on TEST data (STACK)

python scripts/testing/test_cvae.py --workload stack  --experiment BaseQuerySplitA --pg_live --dump --mode test
python scripts/testing/test_cvae.py --workload stack --experiment BaseQuerySplitB --pg_live --dump --mode test
python scripts/testing/test_cvae.py --workload stack --experiment BaseQuerySplitC --pg_live --dump --mode test

python scripts/testing/test_cvae.py --workload stack --experiment LeaveOneOutSplitA --pg_live --dump --mode test
python scripts/testing/test_cvae.py --workload stack --experiment LeaveOneOutSplitB --pg_live --dump --mode test
python scripts/testing/test_cvae.py --workload stack --experiment LeaveOneOutSplitC --pg_live --dump --mode test

python scripts/testing/test_cvae.py --workload stack --experiment RandomSplitA --pg_live --dump --mode test
python scripts/testing/test_cvae.py --workload stack --experiment RandomSplitB --pg_live --dump --mode test
python scripts/testing/test_cvae.py --workload stack --experiment RandomSplitC --pg_live --dump --mode test

python scripts/testing/test_cvae.py --workload stack --experiment SlowSplit --pg_live --dump --mode test

# Also dumping predictions on TRAIN data for parameters tuning (STACK)

#python scripts/testing/test_cvae.py --workload stack  --experiment BaseQuerySplitA --pg_live --dump --mode train
#python scripts/testing/test_cvae.py --workload stack --experiment BaseQuerySplitB --pg_live --dump --mode train
#python scripts/testing/test_cvae.py --workload stack --experiment BaseQuerySplitC --pg_live --dump --mode train

#python scripts/testing/test_cvae.py --workload stack --experiment LeaveOneOutSplitA --pg_live --dump --mode train
#python scripts/testing/test_cvae.py --workload stack --experiment LeaveOneOutSplitB --pg_live --dump --mode train
#python scripts/testing/test_cvae.py --workload stack --experiment LeaveOneOutSplitC --pg_live --dump --mode train

#python scripts/testing/test_cvae.py --workload stack --experiment RandomSplitA --pg_live --dump --mode train
#python scripts/testing/test_cvae.py --workload stack --experiment RandomSplitB --pg_live --dump --mode train
#python scripts/testing/test_cvae.py --workload stack --experiment RandomSplitC --pg_live --dump --mode train

#python scripts/testing/test_cvae.py --workload stack --experiment SlowSplit --pg_live --dump --mode train

# Fitting bounding boxes
#python scripts/training/train_thresholds.py --workload stack --mode train --n_trials 5000
