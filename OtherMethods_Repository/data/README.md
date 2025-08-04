### Data Directory

This directory `data/` holds the data of the various databases. It is used to be mounted through Docker volumes.

#### IMDB

In accordance to how [Balsa](https://github.com/balsa-project/balsa) loads the IMDB data, use the `data/imdb/` folder to put the CSVs in. The `data/preprend_imdb_headers.py` file and the `data/requirements.txt` are set up, so that the script can be used.

```bash
# Switch into the data directory
cd /<repo>/data

# Create a small python env to use the scripts below
python3 -m venv env
. activate_env.sh
pip install -r requirements.txt

# Download JOB files into imdb directory
cd imdb
wget -c http://homepages.cwi.nl/~boncz/job/imdb.tgz && tar -xvzf imdb.tgz

# Prepend headers to CSV files
cd ..
python prepend_imdb_headers.py

# exit env
deactivate
```


#### STACK

This dataset was published in the [Bao paper](https://dl.acm.org/doi/pdf/10.1145/3448016.3452838) and is available [here](https://rmarcus.info/stack.html). We use the PostgreSQL 12 dump. See the [Balsa](../docker/postgres_balsa/README.md) & [Bao](../docker/postgres_balsa/README.md) READMEs on how to install them specifically.

```bash
cd /<repo>/data/stack

# Download PG Dump from Ryan Marcus
wget https://www.dropbox.com/s/98u5ec6yb365913/so_pg12
```

##### STACK Queries

(This step is **not required**, as we already provide the selected subset of STACK queries - but if you want to look at all queries for completeness:)

```bash
cd /<repo>/data/stack

wget https://rmarcus.info/so_queries.tar.zst

sudo apt-get install zstd tar
unzstd so_queries.tar.zst
tar -xvf so_queries.tar
```

#### TPC-H Skew (not used)

The TPC-H Skew dataset is artificially generated according to their [GitHub repository](https://github.com/YSU-Data-Lab/TPC-H-Skew). We use a scale of 10 and Zipf value of -1, meaning each column in the database is skewed differently.

From the README-SKEW.doc:
> zipfValue is any real value >=0. The program generates data for each column in the database from the Zipfian distribution with the specified z value. If zipfValue is –1, the program assigns a random skew value from the set {0, 1, 2, 3, 4} to each column in the database; and generates data for that column with the assigned skew value. Therefore a parameter value of  –1 option allows the user the ability to create a database where different columns have different degree of skew. If the –z option is not used, data is generated for all columns from a uniform distribution (i.e., it is equivalent to –z 0).

If you are running this code on non-linux systems, you might have to use a different makefile (which is provided by the authors of TPC-H Skew). Check their README for more information.

Because the TPC-H Skew generation script generates lines with a trailing '|' delimiter symbol, we have to manually remove those from all generated `.tbl` files with the `remove_trailing_delimiter.py` script.

```bash
cd /<repo>/data/tpch_skew
git clone git@github.com:YSU-Data-Lab/TPC-H-Skew.git

cd TPC-H-Skew

make

./dbgen -f -F -v -s 10 -z -1 -O h

cd ..
python3 remove_trailing_delimiter.py
```

##### TPC-H Queries

To generate the queries, you can use the `./qgen` script. However, the templates generate malformed SQL (with additional semicolons at wrong places). Instead, we used the templates from [here](https://github.com/Data-Science-Platform/tpch-pgsql/tree/master/query_root/perf_query_template). IF you want to generate your own queries, we recommend replacing the queries in `/<repo>/data/tpch_skew/TPC-H-Skew/queries` with the ones from [here](https://github.com/Data-Science-Platform/tpch-pgsql/tree/master/query_root/perf_query_template).

We use query templates 1-19, as 20-22 seem to be missing variable definitions, as given by the error `No variable definitions available for query 20`.

After that, you can use the following python script (from inside the `TPC-H-Skew` folder; you might have to set the environment variable `export DSS_QUERIES=queries`):

```python
import os
import string

alphabet = string.ascii_lowercase
os.makedirs('new_queries', exist_ok=True)

for qid in range(1,23):
    if qid >= 20:
        # Queries 20-22 seem to have an issue with missing definitions, error message:
        # "No variable definitions available for query 20"
        continue

    for i in range(5):
        lines = os.popen(f'./qgen {qid}').read()
        query_path = f'new_queries/{qid}{alphabet[i]}.sql'

        with open(query_path, 'w') as f:
            f.writelines(lines)
```

Alternatively, you can also use [this repository](https://github.com/lmwnshn/tpch-kit), which contains fixes to the query templates for PostgreSQL's dialect and fixes the double semicolons. In that case, set the following environment variables:

```bash
export DSS_CONFIG=<path_to_tpch_repository>/tpch-kit/dbgen
export DSS_QUERY=$DSS_CONFIG/queries
export DSS_PATH=<target_folder>
```


#### Stats (not used)

Ready to use, see the [Balsa](../docker/postgres_balsa/README.md) & [Bao](../docker/postgres_balsa/README.md) READMEs on how to install them specifically.

