"""
代码属性图(Code Property Graph)构建模块
将程序代码转换为图结构
"""

import re
import networkx as nx
from typing import Dict, List, Tuple, Set

class GraphBuilder:
    """构建代码属性图"""
    
    def __init__(self):
        self.graph = nx.DiGraph()
        self.node_id = 0
        self.token_to_id = {}
        
    def extract_tokens(self, code: str) -> List[str]:
        """提取代码中的tokens"""
        # 移除注释
        code = re.sub(r'//.*$', '', code, flags=re.MULTILINE)
        code = re.sub(r'/\*.*?\*/', '', code, flags=re.DOTALL)
        
        # 分词
        tokens = re.findall(r'\w+|[(){}\[\];,.]', code)
        return tokens
    
    def build_ast_edges(self, tokens: List[str]) -> List[Tuple[int, int, str]]:
        """构建AST边(简化版本)"""
        edges = []
        for i in range(len(tokens) - 1):
            # 创建相邻token间的边
            src = self._get_token_id(tokens[i])
            dst = self._get_token_id(tokens[i + 1])
            edges.append((src, dst, 'AST'))
        return edges
    
    def build_dfg_edges(self, tokens: List[str]) -> List[Tuple[int, int, str]]:
        """构建数据流图(DFG)边"""
        edges = []
        # 查找变量定义和使用
        var_defs = {}
        
        for i, token in enumerate(tokens):
            if token == '=':
                # 简单的赋值检测
                if i > 0 and i < len(tokens) - 1:
                    var = tokens[i - 1]
                    val = tokens[i + 1]
                    var_id = self._get_token_id(var)
                    val_id = self._get_token_id(val)
                    edges.append((val_id, var_id, 'DFG'))
                    var_defs[var] = i
        
        return edges
    
    def build_cfg_edges(self, tokens: List[str]) -> List[Tuple[int, int, str]]:
        """构建控制流图(CFG)边"""
        edges = []
        
        # 查找控制结构
        control_keywords = {'if', 'while', 'for', 'else', 'switch', 'case'}
        
        for i, token in enumerate(tokens):
            if token in control_keywords and i < len(tokens) - 1:
                src = self._get_token_id(token)
                next_token = tokens[i + 1]
                dst = self._get_token_id(next_token)
                edges.append((src, dst, 'CFG'))
        
        return edges
    
    def _get_token_id(self, token: str) -> int:
        """获取或创建token ID"""
        if token not in self.token_to_id:
            self.token_to_id[token] = self.node_id
            self.graph.add_node(self.node_id, token=token)
            self.node_id += 1
        return self.token_to_id[token]
    
    def build_graph(self, code: str) -> nx.DiGraph:
        """构建完整的代码属性图"""
        self.graph = nx.DiGraph()
        self.token_to_id = {}
        self.node_id = 0
        
        tokens = self.extract_tokens(code)
        
        # 构建各类型的边
        ast_edges = self.build_ast_edges(tokens)
        dfg_edges = self.build_dfg_edges(tokens)
        cfg_edges = self.build_cfg_edges(tokens)
        
        # 添加到图中
        for src, dst, edge_type in ast_edges + dfg_edges + cfg_edges:
            self.graph.add_edge(src, dst, edge_type=edge_type)
        
        return self.graph
    
    def get_graph_features(self) -> Dict:
        """获取图的特征"""
        return {
            'num_nodes': self.graph.number_of_nodes(),
            'num_edges': self.graph.number_of_edges(),
            'tokens': list(self.token_to_id.keys())
        }
