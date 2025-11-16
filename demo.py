"""
快速开始演示脚本
"""

import torch
from utils.graph_builder import GraphBuilder
from utils.data_loader import DevignDataset
from model.gnn_model import DEVIGN


def demo_1_graph_building():
    """演示1: 构建代码属性图"""
    print("\n" + "="*60)
    print("演示1: 构建代码属性图")
    print("="*60)
    
    # 示例代码
    code = """
    int vulnerable_function(char* input) {
        char buffer[10];
        strcpy(buffer, input);  // 缓冲区溢出漏洞
        return 0;
    }
    """
    
    # 构建图
    builder = GraphBuilder()
    graph = builder.build_graph(code)
    
    # 获取特征
    features = builder.get_graph_features()
    
    print(f"代码:\n{code}")
    print(f"\n图的统计信息:")
    print(f"  - 节点数: {features['num_nodes']}")
    print(f"  - 边数: {features['num_edges']}")
    print(f"  - 提取的token: {features['tokens'][:10]}...")  # 显示前10个
    print(f"✓ 代码属性图构建成功!")


def demo_2_data_loading():
    """演示2: 数据加载"""
    print("\n" + "="*60)
    print("演示2: 数据加载和预处理")
    print("="*60)
    
    try:
        # 创建数据集
        dataset = DevignDataset(csv_file="csv/ffmpeg.csv")
        
        # 获取数据加载器
        dataloader = dataset.get_dataloader(batch_size=16, max_samples=100)
        
        print(f"数据集加载成功!")
        print(f"  - 样本总数: {len(dataset.data)}")
        print(f"  - 标签总数: {len(dataset.labels)}")
        print(f"  - 数据加载器batch数: {len(dataloader)}")
        
        # 查看第一个batch
        batch = next(iter(dataloader))
        print(f"\n第一个batch的信息:")
        print(f"  - 节点特征形状: {batch.x.shape}")
        print(f"  - 边索引形状: {batch.edge_index.shape}")
        print(f"  - 标签形状: {batch.y.shape}")
        print(f"✓ 数据加载成功!")
        
    except Exception as e:
        print(f"注意: {e}")
        print("这是正常的(数据文件可能太大或格式不同)")


def demo_3_model_creation():
    """演示3: 模型创建和前向传播"""
    print("\n" + "="*60)
    print("演示3: GNN模型创建")
    print("="*60)
    
    # 创建模型
    model = DEVIGN(
        input_dim=100,
        hidden_dim=100,
        output_dim=2,
        num_layers=3,
        dropout=0.2
    )
    
    print(f"模型创建成功!")
    print(f"模型参数统计:")
    print(f"  - 总参数数: {sum(p.numel() for p in model.parameters()):,}")
    print(f"  - 可训练参数: {sum(p.numel() for p in model.parameters() if p.requires_grad):,}")
    
    # 演示前向传播
    print(f"\n执行前向传播...")
    model.eval()
    
    with torch.no_grad():
        # 创建演示数据
        x = torch.randn(10, 100)  # 10个节点的特征
        edge_index = torch.tensor([[0, 1, 2, 3], [1, 2, 3, 4]], dtype=torch.long)
        batch = torch.zeros(10, dtype=torch.long)
        
        output = model(x, edge_index, batch)
        
        print(f"  - 输入形状: x={x.shape}, edge_index={edge_index.shape}")
        print(f"  - 输出形状: {output.shape}")
        print(f"  - 预测概率: {torch.softmax(output, dim=1)}")
    
    print(f"✓ 模型前向传播成功!")


def demo_4_quick_test():
    """演示4: 快速测试完整流程"""
    print("\n" + "="*60)
    print("演示4: 完整流程测试(图+模型)")
    print("="*60)
    
    # 创建一个简单的代码示例
    code = "int foo(int x) { int y = x + 1; return y; }"
    
    print(f"测试代码: {code}\n")
    
    # 步骤1: 构建图
    print("步骤1: 构建代码属性图...")
    builder = GraphBuilder()
    graph = builder.build_graph(code)
    
    # 转换为PyG格式
    edge_index = []
    for src, dst in graph.edges():
        edge_index.append([src, dst])
    
    num_nodes = graph.number_of_nodes()
    print(f"  ✓ 图构建完成: {num_nodes} 个节点")
    
    # 步骤2: 准备特征
    print("步骤2: 准备节点特征...")
    if edge_index:
        edge_index = torch.tensor(edge_index, dtype=torch.long).t().contiguous()
    else:
        edge_index = torch.zeros((2, 0), dtype=torch.long)
    
    # 固定维度的特征向量
    x = torch.randn(num_nodes, 100)  # 随机特征
    batch = torch.zeros(num_nodes, dtype=torch.long)  # 单个图的batch属性
    print(f"  ✓ 特征准备完成: 形状 {x.shape}")
    
    # 步骤3: 模型预测
    print("步骤3: 使用模型进行预测...")
    model = DEVIGN()
    model.eval()
    
    with torch.no_grad():
        logits = model(x, edge_index, batch)
        probs = torch.softmax(logits, dim=1)
        pred = logits.argmax(dim=1).item()
    
    print(f"  ✓ 预测完成!")
    print(f"    - 预测标签: {pred}")
    print(f"    - 预测结果: {'有漏洞 (Vulnerable)' if pred == 1 else '无漏洞 (Safe)'}")
    print(f"    - 置信度: {probs.max().item():.4f}")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 DEVIGN 论文复现 - 快速开始演示")
    print("="*60)
    
    # 运行所有演示
    demo_1_graph_building()
    demo_2_data_loading()
    demo_3_model_creation()
    demo_4_quick_test()
    
    print("\n" + "="*60)
    print("✅ 所有演示完成!")
    print("="*60)
    print("\n接下来的步骤:")
    print("1. 运行训练: python train.py --epochs 100")
    print("2. 进行预测: python predict.py --code \"your code here\"")
    print("3. 查看详细文档: 打开 README.md")
    print("\n" + "="*60)
