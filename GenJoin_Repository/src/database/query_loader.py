import os
import sys
import numpy as np
import pandas as pd

from src.utils.path_helper import queries_path


WORKLOADS = {
    'join_order_benchmark': 'JOB/JOB',
    'join_order_benchmark_extended': 'JOB/JOB-EXTENDED',
    'join_order_benchmark_light': 'JOB/JOB-LIGHT',
    'stats': 'STATS-CEB',
    'stack': 'STACK'
}


class QueryLoader:
    def __init__(self, workload, debug=False):
        self.workload = workload

        workload_path = os.path.join(queries_path(), WORKLOADS[self.workload])
        assert os.path.exists(workload_path) and os.path.isdir(workload_path), f"Should choose a workload that exists. Are you sure that the directory {workload_path} exists?"
        self.workload_path = workload_path
        self._init_loader()
        
        if debug:
            print(f"There are {self.num_queries()} queries in the workload '{self.workload}' located at '{self.workload_path}'.")
    
    def _init_loader(self):
        if self.workload == 'stats':
            self.loader = SingleFileLoader(self.workload, self.workload_path)
        else:
            self.loader = MultipleFileLoader(self.workload, self.workload_path)

    @staticmethod
    def available_workloads():
        return WORKLOADS.keys()

    def sample(self):
        qid = np.random.choice(self.queries())
        return self.get_query(qid)

    def queries(self):
        try:
            self.query_files
        except AttributeError:
            self.query_files = self.loader.get_query_files()
        
        return self.query_files

    def get_query(self, query_ident):
        return self.loader.get_query(query_ident)

    def num_queries(self):
        return len(self.queries())


class FileLoader:
    def __init__(self, workload, workload_path):
        self.workload = workload
        self.workload_path = workload_path

class MultipleFileLoader(FileLoader):
    def get_query_files(self):
        return [f for f in os.listdir(self.workload_path) if f.endswith('.sql')]

    def get_query(self, query_ident):
        if not query_ident.endswith('.sql'):
            query_ident += '.sql'

        if query_ident.startswith('0'):
            query_ident = query_ident.strip('0')

        query_file_path = os.path.join(self.workload_path, query_ident)
        if not os.path.exists(query_file_path):
            raise FileNotFoundError(f"The file {query_file_path} does not exist.")

        with open(query_file_path, 'r') as f:
            return ''.join(f.readlines())
        
class SingleFileLoader(FileLoader):
    def __init__(self, workload, workload_path):
        super().__init__(workload, workload_path)
    
        if self.workload == 'stats':
            self.df = pd.read_csv(os.path.join(workload_path, 'stats_CEB.sql'), sep='|', header=None)
            self.df.columns = ['cardinality', '1', 'query']
        else:
            raise ValueError(f"Workload {self.workload} should be added to SingleFileLoader.")

    def get_query_files(self):
        return list(range(self.df.shape[0]))

    def get_query(self, query_ident):
        return self.df.loc[int(query_ident), 'query']
