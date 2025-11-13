import os
import sys
sys.path.append(os.getcwd())
import random
import math
import numpy as np
import pandas as pd
import networkx as nx
import argparse
import itertools
from tqdm.auto import tqdm

import torch
import torch.nn as nn
from torch.masked import masked_tensor, as_masked_tensor
from torch.optim.lr_scheduler import ExponentialLR, StepLR
from torch.utils.data import random_split
from scipy import stats

from src.database.postgres_executor import PostgresExecutor
from src.database.query_loader import QueryLoader
from src.database.utils import PlanParser
from src.database.selectivity_extractor import SelectivityExtractorCannotExtractException
from src.encoding.encoder import PSTHistogramEncoder, PSTEncoder, positional_encoding
from src.encoding.join_graph import JoinGraph, JoinType, RedundantJoinException, JoinNotPossibleException
from src.database.utils import ParsingNotPossible
from src.models.cvae import CVAE_G
from src.utils.query_helper import parse_sql_query
# from src.database.utils import SchemaExtractor
from src.utils.path_helper import rl_model_folder_path, WORKLOADS
from src.utils.train_test_splits import get_train_test_split
from src.encoding.database_graph import DatabaseGraph

from tqdm.auto import tqdm
import wandb

import warnings
warnings.filterwarnings(action='ignore', category=UserWarning)
warnings.filterwarnings(action='error', category=RuntimeWarning)

# NUM_POSSIBLE_JOINS = 53  JOB: 53, STACK: 32
NUM_JOIN_TYPES = 3
QUERY_ENCODING_SIZE = 3

DEMO_BASE_PATH = f'data/demonstrations/'
PROCESSED_BASE_PATH = f'data/processed/'
DEMO_TYPE = 'cvae'
LOGS_FILENAME = 'logs'

device = torch.device("cuda")
softmax = nn.Softmax(dim=1)


def kld_gaussians(mu1, std1, mu2, std2):
    """
    KL divergence between 2 Gaussians: N(mu1, std1**2) and N(mu2, std2**2)
    
    Source: https://stats.stackexchange.com/questions/7440/kl-divergence-between-two-univariate-gaussians
    """
    return torch.mean(torch.log(std2 / std1) + (std1**2 + (mu1 - mu2)**2) / (2*std2**2) - 1/2)

def loss_function(loss_fn, pred, out, mu, logvar):
    """
    Reconstruction + KL divergence losses summed over all elements and batch
    
    See Appendix B from VAE paper:
    Kingma and Welling. Auto-Encoding Variational Bayes. ICLR, 2014
    https://arxiv.org/abs/1312.6114
    0.5 * sum(1 + log(sigma^2) - mu^2 - sigma^2)
    """
    mask = (out > 0).detach()
    out[~mask] = float('-inf')
    ce = loss_fn(pred, softmax(out))
    std = torch.exp(0.5*logvar)
    KLD_latent = kld_gaussians(mu, std, 0, 1)
    return ce, KLD_latent

def train(epoch, train_loader, model, optimizerG, loss_G):
    model.train()
    G_loss = 0
    D_loss = 0
    for batch_idx, (i_enc, q_enc, o_enc, p_dist, o_dist, c_dist) in enumerate(train_loader):
        i_enc, q_enc, o_enc, p_dist, o_dist, c_dist = i_enc.to(device), q_enc.to(device), o_enc.to(device), p_dist.to(device), o_dist.to(device), c_dist.to(device)
        ## Updating generator ##
        optimizerG.zero_grad()
        o_pred, mu, logvar, z = model(i_enc, q_enc, c_dist, o_dist)
        loss, kl = loss_function(loss_G, o_pred, o_enc, mu, logvar)
        errG = loss + kl
        errG.backward()
        G_loss += errG.detach().cpu().numpy()
        optimizerG.step()
    if epoch % 5 == 0:
        print(f'Epoch:{epoch} G Loss:{(G_loss / len(train_loader.dataset)):.5f} D Loss:{(D_loss / len(train_loader.dataset)):.5f}')

def main(args):
    
    torch.manual_seed(1234)
    np.random.seed(1234)
    
    WORKLOAD_NAME = args.workload
    SCHEMA_FOLDER = WORKLOADS[WORKLOAD_NAME]
    
    pg_df = pd.read_csv(os.path.join(PROCESSED_BASE_PATH, SCHEMA_FOLDER, 'postgres16_execution_time.csv'))

    config = {'join_order_benchmark': {
                    'NUM_POSSIBLE_JOINS': 53,
                    'batch_size': 128,  # 128
                    'max_batch_size': 2**12,  # 2**11
                    'lr': 1e-3,  # 1e-3
                    'epochs': 150,  # 150
                    'latent_size': 100,  # 50
                    'layers_size': [275, 225],
                    'step_size': 25
                    },
              'stack': {
                    'NUM_POSSIBLE_JOINS': 32,
                    'batch_size': 128,  # 128
                    'max_batch_size': 2**12,
                    'lr': 1e-3,  # 1e-3
                    'epochs': 150,  # 150
                    'latent_size': 50,  # 50
                    'layers_size': [75, 60],
                    'step_size': 25
              }
    }
    
    all_query_enc = []
    all_input_enc = []
    all_out_enc = []
    all_pg_dist = []
    all_out_dist = []
    all_conf_dist = []
    
    train_queries, _ = get_train_test_split(args.experiment, workload_name=WORKLOAD_NAME)
    print(args.experiment)
    
    # if False:
    if os.path.exists(os.path.join(PROCESSED_BASE_PATH, SCHEMA_FOLDER, DEMO_TYPE, args.experiment)):
        query_enc = torch.load(os.path.join(PROCESSED_BASE_PATH, SCHEMA_FOLDER, DEMO_TYPE, args.experiment, 'query_enc.pt'))
        input_enc = torch.load(os.path.join(PROCESSED_BASE_PATH, SCHEMA_FOLDER, DEMO_TYPE, args.experiment, 'input_enc.pt'))
        out_enc = torch.load(os.path.join(PROCESSED_BASE_PATH, SCHEMA_FOLDER, DEMO_TYPE, args.experiment, 'out_enc.pt'))
        pg_dist = torch.load(os.path.join(PROCESSED_BASE_PATH, SCHEMA_FOLDER, DEMO_TYPE, args.experiment, 'pg_dist.pt'))
        out_dist = torch.load(os.path.join(PROCESSED_BASE_PATH, SCHEMA_FOLDER, DEMO_TYPE, args.experiment, 'out_dist.pt'))
        conf_dist = torch.load(os.path.join(PROCESSED_BASE_PATH, SCHEMA_FOLDER, DEMO_TYPE, args.experiment, 'conf_dist.pt'))
    else:
        os.makedirs(os.path.join(PROCESSED_BASE_PATH, SCHEMA_FOLDER, DEMO_TYPE, args.experiment))
        for train_query in tqdm(train_queries, desc="Processing training queries ...", total=len(train_queries)):
            # counter = 0
            query_enc = torch.load(os.path.join(DEMO_BASE_PATH, SCHEMA_FOLDER, DEMO_TYPE, train_query, 'query_enc.pt'))
            plan_enc = torch.load(os.path.join(DEMO_BASE_PATH, SCHEMA_FOLDER, DEMO_TYPE, train_query, 'plan_enc.pt'))
            exec_times = torch.load(os.path.join(DEMO_BASE_PATH, SCHEMA_FOLDER, DEMO_TYPE, train_query, 'exec_times.pt'))
            exec_time = torch.mean(exec_times, axis=1)
            exec_time, indices = torch.sort(exec_time, descending=True)
            plan_enc = plan_enc[indices]
            
            pg_times = pg_df[pg_df.query_ident == f'{train_query}'].execution_time.values
            
            for in_id, out_id in itertools.combinations(np.arange(0, len(exec_time) - 1), 2):
                # Problem with calculating p-values when data is close to identical
                try:
                    _, out_dist = stats.ttest_ind(exec_times[in_id].numpy(), exec_times[out_id].numpy(),
                                                alternative='greater')
                except RuntimeWarning:
                    out_dist = 1.0
                if math.isnan(out_dist):
                    out_dist = 1.0
                try:
                    _, pg_dist = stats.ttest_ind(exec_times[in_id].numpy(), pg_times,
                                                alternative='greater')
                except RuntimeWarning:
                    pg_dist = 1.0
                if math.isnan(pg_dist):
                    pg_dist = 1.0
                try:
                    _, conf_dist = stats.ttest_ind(pg_times, exec_times[out_id].numpy(),
                                                alternative='greater')
                except RuntimeWarning:
                    conf_dist = 1.0
                if math.isnan(conf_dist):
                    conf_dist = 1.0
                
                if out_dist < 0.025:
                    all_query_enc.append(query_enc.view(1, -1))
                    all_input_enc.append(plan_enc[in_id].view(1, -1))
                    all_out_enc.append(plan_enc[out_id].view(1, -1))
                    all_pg_dist.append(torch.tensor([pg_dist]).float().view(1, -1))
                    all_out_dist.append(torch.tensor([out_dist]).float().view(1, -1))
                    all_conf_dist.append(torch.tensor([conf_dist]).float().view(1, -1))

        query_enc = torch.cat(all_query_enc)
        input_enc = torch.cat(all_input_enc)
        out_enc = torch.cat(all_out_enc)
        pg_dist = torch.cat(all_pg_dist)
        out_dist = torch.cat(all_out_dist)
        conf_dist = torch.cat(all_conf_dist)

        torch.save(query_enc, os.path.join(PROCESSED_BASE_PATH, SCHEMA_FOLDER, DEMO_TYPE, args.experiment, 'query_enc.pt'))
        torch.save(input_enc, os.path.join(PROCESSED_BASE_PATH, SCHEMA_FOLDER, DEMO_TYPE, args.experiment, 'input_enc.pt'))
        torch.save(out_enc, os.path.join(PROCESSED_BASE_PATH, SCHEMA_FOLDER, DEMO_TYPE, args.experiment, 'out_enc.pt'))
        torch.save(pg_dist, os.path.join(PROCESSED_BASE_PATH, SCHEMA_FOLDER, DEMO_TYPE, args.experiment, 'pg_dist.pt'))
        torch.save(out_dist, os.path.join(PROCESSED_BASE_PATH, SCHEMA_FOLDER, DEMO_TYPE, args.experiment, 'out_dist.pt'))
        torch.save(conf_dist, os.path.join(PROCESSED_BASE_PATH, SCHEMA_FOLDER, DEMO_TYPE, args.experiment, 'conf_dist.pt'))
    
    
    print(f"Train data size: {len(query_enc)}")
    
    model_name = f'cvae_{args.experiment}.pt'
    
    out_dist = (torch.exp(out_dist) - 1) / (np.exp(0.025) - 1)
    pg_dist = (torch.exp(pg_dist) - 1) / (np.exp(1) - 1)
    conf_dist = (torch.exp(conf_dist) - 1) / (np.exp(1) - 1)
    
    train_data = torch.utils.data.TensorDataset(input_enc, query_enc, out_enc, pg_dist, out_dist, conf_dist)
    if WORKLOAD_NAME == 'join_order_benchmark':
        train_ratio = 0.3
    elif WORKLOAD_NAME == 'stack':
        train_ratio = 0.45
    train_len = int(len(train_data)*train_ratio)
    train_data, _ = random_split(train_data, [train_len, len(train_data) - train_len])
    print(f"Train data size after filtering: {len(train_data)}")
    train_dataloader = torch.utils.data.DataLoader(train_data, 
                                                   batch_size=config[WORKLOAD_NAME]['batch_size'],
                                                   shuffle=True, drop_last=True)

    # create a CVAE model
    model = CVAE_G(config[WORKLOAD_NAME]['NUM_POSSIBLE_JOINS'] * NUM_JOIN_TYPES, 
                 config[WORKLOAD_NAME]['latent_size'],
                 config[WORKLOAD_NAME]['layers_size'],
                 config[WORKLOAD_NAME]['NUM_POSSIBLE_JOINS'] * QUERY_ENCODING_SIZE).to(device)
    
    optimizerG = torch.optim.RMSprop(model.parameters(), lr=config[WORKLOAD_NAME]['lr'])
    schedulerG = StepLR(optimizerG, step_size=config[WORKLOAD_NAME]['step_size'], gamma=0.75)
    # kld_loss = nn.KLDivLoss(reduction='batchmean')
    ce_loss = nn.CrossEntropyLoss()
    # bce_loss = nn.BCEWithLogitsLoss()
    # mse_loss = nn.MSELoss()
    # nl_loss = nn.NLLLoss()
    
    for epoch in range(1, config[WORKLOAD_NAME]['epochs'] + 1):
        train(epoch, train_dataloader, model, optimizerG, ce_loss)
        schedulerG.step()
        if epoch % 25 == 0:
            torch.save(model, os.path.join('models', SCHEMA_FOLDER, f'{DEMO_TYPE}', f'run{args.run_id}', model_name))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--workload', type=str, required=True, help='Defines the worload to be used, i.e. as of now only `join_order_benchmark` for JOB or `stack` for STACK.')
    parser.add_argument('--experiment', type=str, required=True, help='Defines which train-test split to use (see #get_train_test_split method).')
    parser.add_argument('--threshold', type=float, default=None, help='Defines filter threshold on significance (p-value) between 2 execution times.')
    parser.add_argument('--run_id', type=int, default=2, help='The run_id that is to be used for testing of N models for the purposes of stability.')
    args = parser.parse_args()

    main(args)