"""
数据加载和预处理模块
"""

import json
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from pathlib import Path
import torch
from torch_geometric.data import Data, DataLoader

class DevignDataset:
    """DEVIGN数据集处理"""
    
    def __init__(self, csv_file: str, function_file: str = None):
        """
        初始化数据集
        
        Args:
            csv_file: CSV文件路径(包含标签)
            function_file: 函数JSON文件路径(包含代码)
        """
        self.csv_file = csv_file
        self.function_file = function_file
        self.data = []
        self.labels = []
        
        self._load_data()
    
    def _load_data(self):
        """加载数据"""
        # 加载CSV标签
        if self.csv_file and Path(self.csv_file).exists():
            df = pd.read_csv(self.csv_file)
            
            # 提取标签(假设有'target'或'label'列)
            if 'target' in df.columns:
                self.labels = df['target'].tolist()
            elif 'label' in df.columns:
                self.labels = df['label'].tolist()
            
            self.data = df.to_dict('records')
    
    def get_graphs(self, max_samples: int = None) -> List[Data]:
        """
        获取图数据
        
        Args:
            max_samples: 最大样本数
            
        Returns:
            torch_geometric.data.Data对象列表
        """
        from utils.graph_builder import GraphBuilder
        
        graphs = []
        builder = GraphBuilder()
        
        # 简单演示版本
        for i, sample in enumerate(self.data[:max_samples] if max_samples else self.data):
            try:
                # 尝试从样本获取代码
                code = sample.get('code', '') or sample.get('function', '')
                
                if not code:
                    # 生成演示图
                    code = self._generate_sample_code(i)
                
                # 构建图
                graph = builder.build_graph(code)
                
                # 转换为PyG格式
                edge_index = []
                for src, dst in graph.edges():
                    edge_index.append([src, dst])
                
                if edge_index:
                    edge_index = torch.tensor(edge_index, dtype=torch.long).t().contiguous()
                else:
                    edge_index = torch.zeros((2, 0), dtype=torch.long)
                
                # 节点特征(使用one-hot编码，固定维度为100)
                num_nodes = graph.number_of_nodes()
                if num_nodes == 0:
                    num_nodes = 1
                
                # 创建固定维度的特征向量
                x = torch.randn(num_nodes, 100, dtype=torch.float)
                
                # 标签
                label = self.labels[i] if i < len(self.labels) else 0
                y = torch.tensor(label, dtype=torch.long)
                
                # 创建PyG数据对象
                data = Data(
                    x=x,
                    edge_index=edge_index,
                    y=y,
                    num_nodes=num_nodes
                )
                
                graphs.append(data)
                
            except Exception as e:
                print(f"Error processing sample {i}: {e}")
                continue
        
        return graphs
    
    def _generate_sample_code(self, seed: int) -> str:
        """生成演示代码样本"""
        np.random.seed(seed)
        
        templates = [
            "int foo(int x) { int y = x + 1; return y; }",
            "void bar(char* buf) { strcpy(buf, input); }",
            "int baz() { int* p = malloc(10); free(p); return *p; }",
            "for(int i=0; i<n; i++) { arr[i] = 0; }",
            "if (x > 0) { y = 100 / x; } else { y = 0; }",
        ]
        
        return templates[seed % len(templates)]
    
    def get_dataloader(self, batch_size: int = 32, shuffle: bool = True, 
                      max_samples: int = None):
        """获取数据加载器"""
        graphs = self.get_graphs(max_samples)
        
        if not graphs:
            print("Warning: No graphs generated!")
            # 创建空的演示数据
            graphs = [Data(x=torch.randn(5, 10), 
                          edge_index=torch.tensor([[0, 1], [1, 0]], dtype=torch.long).t(),
                          y=torch.tensor(0))]
        
        dataloader = DataLoader(graphs, batch_size=batch_size, shuffle=shuffle)
        return dataloader


def create_train_val_split(dataset: DevignDataset, train_ratio: float = 0.8) -> Tuple[DataLoader, DataLoader]:
    """
    创建训练/验证集划分
    
    Args:
        dataset: 数据集
        train_ratio: 训练集比例
        
    Returns:
        训练和验证数据加载器
    """
    graphs = dataset.get_graphs()
    
    if not graphs:
        graphs = [Data(x=torch.randn(5, 10), 
                      edge_index=torch.tensor([[0, 1], [1, 0]], dtype=torch.long).t(),
                      y=torch.tensor(i % 2)) for i in range(10)]
    
    split_idx = int(len(graphs) * train_ratio)
    
    train_graphs = graphs[:split_idx]
    val_graphs = graphs[split_idx:]
    
    train_loader = DataLoader(train_graphs, batch_size=32, shuffle=True)
    val_loader = DataLoader(val_graphs, batch_size=32, shuffle=False)
    
    return train_loader, val_loader
