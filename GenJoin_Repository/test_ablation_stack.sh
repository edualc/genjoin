#!/bin/bash
# Test on all available splits on TEST data (STACK)

python scripts/testing/ablation_cvae.py --workload stack --experiment BaseQuerySplitA --pg_live --dump --mode test
python scripts/testing/ablation_cvae.py --workload stack --experiment BaseQuerySplitB --pg_live --dump --mode test
python scripts/testing/ablation_cvae.py --workload stack --experiment BaseQuerySplitC --pg_live --dump --mode test

python scripts/testing/ablation_cvae.py --workload stack --experiment LeaveOneOutSplitA --pg_live --dump --mode test
python scripts/testing/ablation_cvae.py --workload stack --experiment LeaveOneOutSplitB --pg_live --dump --mode test
python scripts/testing/ablation_cvae.py --workload stack --experiment LeaveOneOutSplitC --pg_live --dump --mode test

python scripts/testing/ablation_cvae.py --workload stack --experiment RandomSplitA --pg_live --dump --mode test
python scripts/testing/ablation_cvae.py --workload stack --experiment RandomSplitB --pg_live --dump --mode test
python scripts/testing/ablation_cvae.py --workload stack --experiment RandomSplitC --pg_live --dump --mode test

python scripts/testing/ablation_cvae.py --workload stack  --experiment SlowSplit --pg_live --dump --mode test
