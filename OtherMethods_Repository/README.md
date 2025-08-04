# GenJoin: Comparison to other LQO methods

We are basing our repository on a [previous evaluation benchmark](https://github.com/edualc/lqo_ml_perspective/)

We have added changes to HybridQO and added AutoSteer, in addition to updating the PostgreSQL Version to 16.

# Setup

This repository holds a variety of learned query optimizer methods and ways to train and evaluate them. All methods are run inside docker container environments using **64 GB of RAM**, **16 CPU cores** and with **access to a GPU** (in our case, NVIDIA Tesla T4). Please refer to the individual `README.md` files in the `docker` subdirectory on how to setup each individual method.

We assume that the JOB dataset has been downloaded and prepared in the `data` subfolder. See the [data/README.md](data/README.md) on how to do this.

## Train/Test Splits

The train/test splits can be found in the following places:
- [HybridQO](hybrid_qo/workload) (Splits are defined as specific JSON files referencing the queries directly)
- [AutoSteer](autosteer/inference/train_test_split.py) (Splits are defined based on the definitions in the `train_test_split.py` file)

## Methods

Information about setting up and running all the methods included in this codebase and can be found in the corresponding READMEs of the docker directory.

Currently we include the following methods:
- AutoSteer
- HybridQO

