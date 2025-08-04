-- Setting up the parameters to allow full parallelization and maximal in-memory work
ALTER DATABASE imdb SET join_collapse_limit=20;
ALTER DATABASE imdb SET max_parallel_workers_per_gather=8;
ALTER DATABASE imdb SET parallel_setup_cost=1000;
ALTER DATABASE imdb SET parallel_tuple_cost=0.1;
ALTER DATABASE imdb SET enable_parallel_hash=on;
ALTER DATABASE imdb SET enable_parallel_append=on;
ALTER DATABASE imdb SET max_parallel_workers=8;
ALTER SYSTEM SET work_mem TO '4GB';
ALTER SYSTEM SET shared_buffers TO '2GB';
ALTER SYSTEM SET effective_cache_size TO '4GB';
-- Specify the `postgres` user as a Superuser
ALTER ROLE postgres SUPERUSER;
