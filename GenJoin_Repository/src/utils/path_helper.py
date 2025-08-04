import os


WORKLOADS = {
    'join_order_benchmark': 'JOB/JOB',
    'join_order_benchmark_extended': 'JOB/JOB-EXTENDED',
    'join_order_benchmark_light': 'JOB/JOB-LIGHT',
    'stats': 'STATS-CEB',
    'stack': 'STACK'
}

DATABASES = {
    'join_order_benchmark': 'imdbload',
    'join_order_benchmark_extended': 'imdbload',
    'join_order_benchmark_light': 'imdbload',
    'stack': 'so'
}

DB_CONFIG = {
    'join_order_benchmark': {
        'DB_PORT': 5431,
        'DB_NAME': 'imdbload'
    },
    'join_order_benchmark_light': {
        'DB_PORT': 5431,
        'DB_NAME': 'imdbload'
    },
    'stack': {
        'DB_PORT': 5432,
        'DB_NAME': 'so'
    }
}


def queries_path():
    return os.path.join('data', 'queries')
    

def db_content_path():
    return os.path.join('data', 'db_content')


def processed_path():
    return os.path.join('data', 'processed')


def models_path():
    return os.path.join('models')


def rl_model_folder_path(subfolder: str):
    return os.path.join(models_path(), 'rl', subfolder)
