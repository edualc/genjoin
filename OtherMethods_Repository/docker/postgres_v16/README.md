# Overview for PG16 Experiments
 TODO

# General Setup

First, [set up](../../data/README.md) the data in the `/data` folder of the respository, such that you have the data downloaded

```bash
cd docker/postgres_v16

. generate_docker_containers.sh

screen -S docker
docker compose up

Ctrl A+D

# Change user to Postgres (linux user password is set to "postgres" in Dockerfile)
docker exec -it pg_16 bash
su postgres

cp /app/postgresql.conf /pgdata/postgresql.conf

# Restart Postgres instance (the container will stop)
pg_ctl restart


docker exec -it pg_16 bash
# (in case it asks for a password, it is "postgres")
su postgres

# LOAD JOB INTO DB
# ==========================================
#
# Run script to load the CSVs into the database. This process takes on the order of 15 minutes.
bash data/imdb/load-postgres/load_job_postgres.sh /data/imdb

# LOAD STACK INTO DB (Takes ~2.5h to restore dump, 17.4s to ANALYZE)
# ==========================================
#
psql -c "CREATE DATABASE so;"
pg_restore -d so -j 4 --clean --no-privileges --no-owner --verbose data/stack/so_pg12
psql -d so -c "ANALYZE verbose;"

```

### Checking if pg_hint_plan is working

Run the following commands in PostgreSQL (`psql` ...)

```bash
LOAD 'pg_hint_plan'; SET pg_hint_plan.enable_hint_table TO off;

# Run the following queries to see, that pg_hint_plan is forcing the joins as expected
/*+ MergeJoin(mc t) */ EXPLAIN ANALYZE SELECT COUNT(*) FROM title AS t JOIN movie_companies AS mc ON mc.movie_id = t.id;

/*+ HashJoin(mc t) */ EXPLAIN ANALYZE SELECT COUNT(*) FROM title AS t JOIN movie_companies AS mc ON mc.movie_id = t.id;

# Variations for STACK
/*+ MergeJoin(tq q) */ EXPLAIN ANALYZE SELECT COUNT(*) FROM tag_question AS tq JOIN question AS q on q.id = tq.question_id;

/*+ HashJoin(tq q) */ EXPLAIN ANALYZE SELECT COUNT(*) FROM tag_question AS tq JOIN question AS q on q.id = tq.question_id;

```

### Checking that the config actually took

(The output of the following command should be FALSE, i.e., autovaccum is disabled. By default it is enabled.)

```bash
SHOW autovacuum;
```

# AutoSteer

## Running AutoSteer Models

You can take the scripts located in [autosteer/run_all__JOB.sh](autosteer/run_all__JOB.sh) and [autosteer/run_all__STACK.sh](autosteer/run_all__STACK.sh) as references for how to run AutoSteer. Note, that you have to update [autosteer/configs/postgres.cfg](autosteer/configs/postgres.cfg) to include your databases host IP address. To set up the environment, create a local environment and install the relevant dependencies as such (you don't need to run AutoSteer from within the `lqo_16` docker container):

```bash
cd autosteer

python3.10 -m venv env
source env/bin/activate

pip install -r requirements

python main.py --database postgres --database_name imdbload --seed 43 --benchmark ../balsa/queries/join-order-benchmark --training --split_type BaseQuerySplitA
python main.py --database postgres --database_name imdbload --seed 43 --benchmark ../balsa/queries/join-order-benchmark --inference --retrain --create_datasets --split_type BaseQuerySplitA
```


# HybridQO
## Running HybridQO Models

The HybridQO Model assumes Python version `3.10`, since the `psqlparse` library cannot be installed with `3.11`. It is fine if the base python of Ubuntu uses a different version, as long as your create the `venv` environment with Python `3.10`. HybridQO logs into [Weights and Biases (WandB)](https://wandb.com/), so make sure to provide your entity and project names in the [hybrid_qo/run_mcts.py](hybrid_qo/run_mcts.py) file or comment out the `wandb` logging.

### Training a HybridQO Model

You can also refer to the [hybrid_qo/run_all_job.sh](hybrid_qo/run_all_job.sh) and [hybrid_qo/run_all_stack.sh](hybrid_qo/run_all_stack.sh) scripts for running the experiments.

> **WARNING**: Make sure, that you change the `hybrid_qo/ImportantConfig.py` file, such that you are running against your desired workload.

```bash
docker exec -it lqo_16 bash

cd /app/hybrid_qo
# Make sure it is using Python 3.10!
python3.10 -m venv env
source env/bin/activate

pip install -r requirements.txt


# YOu can warmup the database using the warmup_database.py script
python warmup_database.py --workload STACK --min_iterations_without_fail 10 --timeout_ms 60000

# Make sure the hybrid_qo/ImportantConfig.py file contains the config that you want to run
# (i.e. queries_file, n_epochs and database entries especially)

python run_mcts.py
```

### Evaluating a HybridQO Model

HybridQO already runs the test set every 5 epochs. As such, you can extract the logs and use the values at the specified epoch after your training run concluded. Logs are automatically saved under `hybrid_qo/logs`.
