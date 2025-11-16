# DEVIGN 论文复现

## 项目概述

这是论文 **"Effective Vulnerability Identification by Learning Comprehensive Program Semantics via Graph Neural Networks"** (DEVIGN, 2019) 的复现项目。

### 核心思想

DEVIGN 使用图神经网络(GNN)来检测源代码中的漏洞。主要步骤：

1. **代码属性图(CPG)构建**: 将源代码转换为图结构
   - AST (抽象语法树) 边
   - DFG (数据流图) 边
   - CFG (控制流图) 边

2. **图神经网络学习**: 使用图卷积网络(GCN)学习图表示

3. **漏洞分类**: 基于学习的表示进行二分类(有漏洞/无漏洞)

## 项目结构

```
devign-reappear/
├── data/                    # 数据目录
├── model/
│   └── gnn_model.py        # GNN模型定义
├── utils/
│   ├── graph_builder.py    # 代码属性图构建
│   └── data_loader.py      # 数据加载和预处理
├── checkpoint/              # 保存训练的模型
├── csv/
│   ├── ffmpeg.csv          # FFmpeg数据集
│   └── qemu.csv            # QEMU数据集
├── train.py                # 训练脚本
├── predict.py              # 预测脚本
└── README.md               # 本文件
```

## 环境配置

### 系统要求

- Python 3.7+
- CUDA 10.1+ (可选，用于GPU加速)

### 安装依赖

```bash
pip install torch torch-geometric pandas numpy scikit-learn networkx tqdm pyyaml
```

## 快速开始

### 1. 训练模型

```bash
python train.py --epochs 100 --learning_rate 0.001 --hidden_dim 100
```

**训练参数说明**:
- `--input_dim`: 输入特征维度 (默认: 100)
- `--hidden_dim`: 隐层维度 (默认: 100)
- `--num_layers`: GCN层数 (默认: 3)
- `--epochs`: 训练epoch数 (默认: 100)
- `--learning_rate`: 学习率 (默认: 0.001)
- `--dropout`: Dropout比例 (默认: 0.2)
- `--patience`: 早停耐心值 (默认: 10)

### 2. 进行预测

使用训练好的模型进行漏洞预测:

```bash
# 从命令行直接输入代码
python predict.py --code "int foo(int x) { return x + 1; }"

# 或从文件输入
python predict.py --code_file sample_code.c
```

## 详细使用指南

### 数据格式

**CSV文件格式** (必须包含 `target` 或 `label` 列):

```csv
id,function,target
1,"int foo(int x) { ... }",0
2,"void bar(char* buf) { ... }",1
```

- `target`: 标签 (0 = 无漏洞, 1 = 有漏洞)
- `function`: 函数代码

### 构建代码属性图

```python
from utils.graph_builder import GraphBuilder

builder = GraphBuilder()
code = "int foo(int x) { int y = x + 1; return y; }"

# 构建图
graph = builder.build_graph(code)

# 获取图特征
features = builder.get_graph_features()
print(f"Nodes: {features['num_nodes']}, Edges: {features['num_edges']}")
```

### 加载数据

```python
from utils.data_loader import DevignDataset, create_train_val_split

# 创建数据集
dataset = DevignDataset(csv_file="csv/ffmpeg.csv")

# 创建训练/验证集
train_loader, val_loader = create_train_val_split(dataset, train_ratio=0.8)

# 或获取数据加载器
loader = dataset.get_dataloader(batch_size=32)
```

### 自定义模型

```python
from model.gnn_model import DEVIGN
import torch

# 创建模型
model = DEVIGN(
    input_dim=100,
    hidden_dim=100,
    output_dim=2,
    num_layers=3,
    dropout=0.2
)

# 前向传播
x = torch.randn(10, 100)  # 10个节点的特征
edge_index = torch.tensor([[0, 1, 2], [1, 2, 3]], dtype=torch.long)
batch = torch.zeros(10, dtype=torch.long)

output = model(x, edge_index, batch)
```

## 关键模块说明

### 1. GraphBuilder (`utils/graph_builder.py`)

负责将源代码转换为代码属性图：

- `extract_tokens()`: 代码分词
- `build_ast_edges()`: 构建AST边
- `build_dfg_edges()`: 构建数据流边
- `build_cfg_edges()`: 构建控制流边
- `build_graph()`: 构建完整图

### 2. DEVIGN模型 (`model/gnn_model.py`)

核心神经网络架构：

- 嵌入层: 将token转换为向量
- GCN层: 图卷积神经网络
- 全局池化: 图级表示
- 分类头: 二分类器

### 3. DevignDataset (`utils/data_loader.py`)

数据处理类：

- 加载CSV数据
- 构建图数据
- 提供PyTorch DataLoader

## 模型训练完整例子

```python
import torch
from train import train

# 设置参数
class Args:
    input_dim = 100
    hidden_dim = 100
    output_dim = 2
    num_layers = 3
    dropout = 0.2
    learning_rate = 0.001
    weight_decay = 1e-5
    epochs = 100
    patience = 10
    csv_file = "csv/ffmpeg.csv"

args = Args()

# 训练模型
model = train(args)

# 保存模型
torch.save(model.state_dict(), "checkpoint/final_model.pt")
```

## 预期结果

- **训练精度**: ~80-85% (取决于数据质量)
- **验证精度**: ~75-80%
- **训练时间**: ~5-10分钟 (单GPU, 100个epoch)

## 常见问题

### Q: 如何处理大规模数据集?
A: 使用 `DataLoader` 的 `batch_size` 参数，并使用GPU进行加速。

### Q: 如何评估模型性能?
A: 模型会在验证集上计算准确率、精度、召回率等指标。

### Q: 如何改进模型?
A: 
- 增加GCN层数
- 调整隐层维度
- 优化学习率和权重衰减
- 使用更好的图构建策略
- 增加更多训练数据

## 扩展方向

1. **更复杂的图构建**: 实现完整的AST、DFG、CFG构建
2. **其他GNN架构**: GAT、GraphSAGE、GIN等
3. **多任务学习**: 同时预测多种类型的漏洞
4. **可解释性**: 添加注意力可视化
5. **实际应用**: 集成到代码审查工具

## 参考文献

```
@inproceedings{zhou2019devign,
  title={Effective Vulnerability Identification by Learning Comprehensive Program Semantics via Graph Neural Networks},
  author={Zhou, Yaqin and Liu, Shangqing and Siow, Jingkai and Du, Xiaoning and Liu, Yang},
  booktitle={Network and Distributed System Security Symposium (NDSS)},
  year={2019}
}
```

## 许可证

此项目用于学术研究目的。

## 支持

如有问题，请检查：
1. 依赖包是否正确安装
2. 数据文件格式是否正确
3. GPU/CPU资源是否充足
