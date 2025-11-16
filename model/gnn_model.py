"""
图神经网络(GNN)模型定义
"""

import torch
import torch.nn as nn
from torch_geometric.nn import GCNConv, global_mean_pool
from typing import Optional

class DEVIGN(nn.Module):
    """DEVIGN: 使用GNN的漏洞检测模型"""
    
    def __init__(
        self,
        input_dim: int = 100,
        hidden_dim: int = 100,
        output_dim: int = 2,
        num_layers: int = 3,
        dropout: float = 0.2
    ):
        """
        初始化DEVIGN模型
        
        Args:
            input_dim: 输入特征维度
            hidden_dim: 隐层维度
            output_dim: 输出维度(二分类)
            num_layers: GCN层数
            dropout: Dropout比例
        """
        super(DEVIGN, self).__init__()
        
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.output_dim = output_dim
        self.num_layers = num_layers
        
        # 嵌入层
        self.embedding = nn.Embedding(1000, input_dim)
        
        # GCN层
        self.gcn_layers = nn.ModuleList()
        self.gcn_layers.append(GCNConv(input_dim, hidden_dim))
        
        for _ in range(num_layers - 2):
            self.gcn_layers.append(GCNConv(hidden_dim, hidden_dim))
        
        self.gcn_layers.append(GCNConv(hidden_dim, hidden_dim))
        
        # 分类头
        self.dropout = nn.Dropout(dropout)
        self.classifier = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, output_dim)
        )
        
    def forward(self, x, edge_index, batch=None):
        """
        前向传播
        
        Args:
            x: 节点特征 [num_nodes, input_dim]
            edge_index: 边索引 [2, num_edges]
            batch: 批次索引 [num_nodes]
            
        Returns:
            logits: 预测logits [batch_size, output_dim]
        """
        # 通过GCN层
        for gcn in self.gcn_layers[:-1]:
            x = gcn(x, edge_index)
            x = torch.relu(x)
            x = self.dropout(x)
        
        # 最后一个GCN层
        x = self.gcn_layers[-1](x, edge_index)
        x = torch.relu(x)
        
        # 图全局池化
        x = global_mean_pool(x, batch)
        
        # 分类
        logits = self.classifier(x)
        
        return logits


class GraphAttention(nn.Module):
    """基于注意力机制的图神经网络(可选增强)"""
    
    def __init__(self, input_dim: int = 100, hidden_dim: int = 100, num_heads: int = 4):
        super(GraphAttention, self).__init__()
        
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.num_heads = num_heads
        
        try:
            from torch_geometric.nn import GATConv
            
            self.gat1 = GATConv(input_dim, hidden_dim, heads=num_heads)
            self.gat2 = GATConv(hidden_dim * num_heads, hidden_dim, heads=1)
            
        except ImportError:
            print("Warning: GATConv not available, using GCN instead")
            self.gat1 = None
            self.gat2 = None
    
    def forward(self, x, edge_index):
        if self.gat1 is None:
            return x
            
        x = self.gat1(x, edge_index)
        x = torch.relu(x)
        x = self.gat2(x, edge_index)
        
        return x
