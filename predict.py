"""
模型推理和预测脚本
"""

import torch
import argparse
from pathlib import Path
from typing import Dict 

from model.gnn_model import DEVIGN
from utils.graph_builder import GraphBuilder


def predict_vulnerability(code: str, model_path: str = "checkpoint/best_model.pt") -> Dict:
    """
    预测代码是否存在漏洞
    
    Args:
        code: 代码字符串
        model_path: 模型检查点路径
        
    Returns:
        预测结果字典
    """
    # 设置设备
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    
    # 加载模型
    model = DEVIGN().to(device)
    
    if Path(model_path).exists():
        model.load_state_dict(torch.load(model_path, map_location=device))
        print(f"Loaded model from {model_path}")
    else:
        print(f"Model not found at {model_path}, using untrained model")
    
    model.eval()
    
    # 构建代码图
    builder = GraphBuilder()
    graph = builder.build_graph(code)
    
    # 转换为PyG格式
    edge_index = []
    for src, dst in graph.edges():
        edge_index.append([src, dst])
    
    if edge_index:
        edge_index = torch.tensor(edge_index, dtype=torch.long).t().contiguous().to(device)
    else:
        edge_index = torch.zeros((2, 0), dtype=torch.long).to(device)
    
    # 节点特征
    num_nodes = graph.number_of_nodes()
    if num_nodes == 0:
        num_nodes = 1
    
    # 使用固定维度的特征向量
    x = torch.randn(num_nodes, 100, device=device)
    
    # 创建batch属性（只有一个图）
    batch = torch.zeros(num_nodes, dtype=torch.long, device=device)
    
    # 推理
    with torch.no_grad():
        out = model(x, edge_index, batch)
        probs = torch.softmax(out, dim=1)
        pred = out.argmax(dim=1).item()
    
    return {
        'prediction': pred,
        'label': 'Vulnerable' if pred == 1 else 'Safe',
        'probabilities': probs.cpu().numpy().tolist(),
        'confidence': float(probs.max().item())
    }


def main():
    parser = argparse.ArgumentParser(description="Predict vulnerability")
    parser.add_argument("--code", type=str, help="Code string to analyze")
    parser.add_argument("--code_file", type=str, help="Path to code file")
    parser.add_argument("--model", type=str, default="checkpoint/best_model.pt", help="Model path")
    
    args = parser.parse_args()
    
    # 获取代码
    if args.code:
        code = args.code
    elif args.code_file:
        with open(args.code_file, 'r') as f:
            code = f.read()
    else:
        print("Error: Please provide --code or --code_file")
        return
    
    # 预测
    result = predict_vulnerability(code, args.model)
    
    print("\n" + "="*50)
    print("PREDICTION RESULT")
    print("="*50)
    print(f"Label: {result['label']}")
    print(f"Confidence: {result['confidence']:.4f}")
    print(f"Probabilities: {result['probabilities']}")
    print("="*50)


if __name__ == "__main__":
    main()
