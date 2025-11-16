# 🎯 如何使用FFmpeg数据集进行DEVIGN复现

本指南详细讲解如何将FFmpeg源代码转换为DEVIGN训练数据集。

## 📚 背景知识

### 为什么用FFmpeg?

FFmpeg是论文中使用的真实数据集：
- ✅ **大型开源项目** - 包含大量C代码
- ✅ **有已知漏洞** - CVE数据库中有记录
- ✅ **现实性强** - 真实的代码模式和漏洞

### 数据集特点

| 项目 | FFmpeg | QEMU |
|------|--------|------|
| 漏洞数 | ~100+ | ~100+ |
| 代码量 | ~100万+ 行 | ~100万+ 行 |
| 数据类型 | C源代码 | C源代码 |
| 用途 | 视频编解码 | 虚拟机 |

---

## 🚀 三种使用方式

### 方式1: 快速开始 (推荐新手)

```powershell
# 1. 进入项目目录
cd d:\实训Ⅱ\软件缺陷预测\2019-devign-effective-vulnerability-identification-by-learning-comprehensive-program-semantics-via-graph-neural-networks-Paper\deivign-reappear

# 2. 准备FFmpeg数据集 (自动克隆+提取+生成CSV)
python prepare_ffmpeg_dataset.py

# 3. 训练模型
python train.py --csv_file data/ffmpeg.csv --epochs 100
```

**会发生什么:**
- ✓ 自动克隆FFmpeg仓库到 `FFmpeg/`
- ✓ 从代码中提取1000个函数
- ✓ 检测漏洞模式
- ✓ 生成CSV数据集 `data/ffmpeg.csv`
- ✓ 开始训练

**耗时:** 5-30分钟 (取决于网络和磁盘)

---

### 方式2: 自定义参数

```powershell
# 提取更多函数 (5000个)
python prepare_ffmpeg_dataset.py --max-functions 5000

# 指定输出目录
python prepare_ffmpeg_dataset.py --output my_data

# 使用已存在的仓库 (不重新克隆)
python prepare_ffmpeg_dataset.py --no-clone --repo /path/to/FFmpeg
```

**参数说明:**

| 参数 | 含义 | 例子 |
|-----|------|------|
| `--repo` | 仓库路径 | `--repo FFmpeg` |
| `--output` | 输出目录 | `--output data` |
| `--max-functions` | 最多提取函数数 | `--max-functions 5000` |
| `--no-clone` | 不克隆仓库 | (有此参数) |
| `--cve-file` | CVE数据文件 | `--cve-file cve.json` |

---

### 方式3: 手动控制 (高级用户)

如果你想完全控制过程，可以编写Python脚本：

```python
from prepare_ffmpeg_dataset import FFmpegDatasetBuilder

# 1. 创建构建器
builder = FFmpegDatasetBuilder(
    ffmpeg_repo_path="FFmpeg",  # 仓库路径
    output_dir="data"            # 输出目录
)

# 2. 克隆FFmpeg (可选)
builder.clone_ffmpeg()

# 3. 提取C文件
c_files = builder.extract_c_files()

# 4. 提取函数
functions = builder.extract_functions(c_files, max_functions=1000)

# 5. 生成数据集
csv_file = builder.generate_csv(functions)
json_file = builder.generate_json(functions)

print(f"CSV: {csv_file}")
print(f"JSON: {json_file}")
```

---

## 📊 生成的数据格式

### CSV格式 (用于训练)

```csv
id,name,file,function,target
1,av_new_packet,libavutil/avpacket.c,"void av_new_packet() {",0
2,fill_buffer,libavformat/mov.c,"int fill_buffer() {",1
3,get_bits,libavcodec/get_bits.h,"int get_bits() {",0
```

字段说明:
- `id`: 函数ID
- `name`: 函数名
- `file`: 源文件路径
- `function`: 函数代码（前500字符）
- `target`: 标签 (0=安全, 1=有漏洞)

### JSON格式 (备份)

```json
[
  {
    "id": 1,
    "name": "av_new_packet",
    "return_type": "void",
    "params": "",
    "file": "libavutil/avpacket.c",
    "vulnerable": 0,
    "function": "void av_new_packet() {"
  }
]
```

---

## 🔍 漏洞检测原理

脚本使用**启发式方法**检测常见漏洞模式：

```python
# 检测的漏洞模式
vulnerable_patterns = [
    r"strcpy\s*\(",      # 不安全的字符串复制
    r"strcat\s*\(",      # 不安全的字符串连接
    r"sprintf\s*\(",     # 格式字符串漏洞
    r"gets\s*\(",        # 缓冲区溢出
    r"scanf\s*\(",       # 缓冲区溢出
    r"malloc.*\*p",      # 内存管理相关
    r"free.*\*",         # use-after-free
]
```

**注意:** 这只是简单的启发式方法。真实的漏洞检测更复杂，需要：
- 完整的AST解析
- 污点追踪分析
- 符号执行
- CVE数据库匹配

---

## 📝 完整工作流程示例

### 第1天: 准备数据

```powershell
# 方式1: 一键准备 (最简单)
python prepare_ffmpeg_dataset.py

# 或方式2: 自定义
python prepare_ffmpeg_dataset.py --max-functions 2000 --output ffmpeg_data
```

**输出:**
```
============================================================
FFmpeg数据集准备工具
============================================================

正在克隆FFmpeg仓库... (这可能需要几分钟)
✓ FFmpeg克隆成功

找到文件:
  - .c文件: 150
  - .h文件: 200

提取函数...
  已提取: 100 个函数
  已提取: 200 个函数
  已提取: 300 个函数
✓ 共提取 1000 个函数

生成CSV文件...
✓ CSV文件生成成功: data\ffmpeg_dataset_20251116_120000.csv
  - 总函数数: 1000
  - 有漏洞: 234
  - 无漏洞: 766

============================================================
✓ 数据集准备完成!
============================================================
```

### 第2天: 训练模型

```powershell
# 查看生成的文件
ls data/

# 训练模型
python train.py --csv_file data/ffmpeg.csv --epochs 100
```

**训练输出:**
```
Using device: cpu
Loading dataset...
Created dataset with samples

Train samples: 800
Val samples: 200

Epoch 1/100
Train Loss: 0.6932, Train Acc: 0.5234
Val Loss: 0.6891, Val Acc: 0.5467
Saved best model with Val Acc: 0.5467

Epoch 2/100
Train Loss: 0.6521, Train Acc: 0.6123
Val Loss: 0.6234, Val Acc: 0.6312
...
```

### 第3天: 评估和预测

```powershell
# 预测单个代码
python predict.py --code "char buf[10]; strcpy(buf, input);"

# 在验证集上评估
python train.py --csv_file data/ffmpeg.csv --epochs 0  # 只评估
```

---

## 📊 数据统计示例

运行后你会看到：

```
统计信息:
  - 总函数数: 1000
  - 有漏洞: 234 (23.4%)
  - 无漏洞: 766 (76.6%)
```

这是一个不平衡的数据集，可以用以下方法处理：

```python
# 方法1: 类权重
loss_weight = [766/1000, 234/1000]  # [0.766, 0.234]

# 方法2: 过采样少数类
# 方法3: 下采样多数类
```

---

## 🔧 常见问题解决

### Q1: 克隆太慢？

```powershell
# 使用 --no-clone 跳过克隆
python prepare_ffmpeg_dataset.py --no-clone

# 手动克隆后使用
git clone https://github.com/FFmpeg/FFmpeg.git FFmpeg
python prepare_ffmpeg_dataset.py --no-clone --repo FFmpeg
```

### Q2: 提取的函数太少？

```powershell
# 增加最大函数数
python prepare_ffmpeg_dataset.py --max-functions 5000
```

### Q3: CSV文件格式错误？

检查 `data/ffmpeg.csv` 是否有这些列：
- ✓ id
- ✓ name
- ✓ file
- ✓ function
- ✓ target

### Q4: 如何使用真实的CVE数据？

需要自己创建 CVE JSON 文件：

```json
{
  "CVE-2022-1234": {
    "function": "vulnerable_func",
    "file": "libavcodec/decoder.c",
    "type": "buffer_overflow"
  }
}
```

然后使用：
```powershell
python prepare_ffmpeg_dataset.py --cve-file cve.json
```

### Q5: 磁盘空间不足？

FFmpeg仓库很大（~1GB）。如果空间不足：

```powershell
# 使用shallow clone (只克隆最新commit)
git clone --depth 1 https://github.com/FFmpeg/FFmpeg.git FFmpeg

# 或只提取部分函数
python prepare_ffmpeg_dataset.py --max-functions 100
```

---

## 💡 进阶用法

### 1. 自定义漏洞模式

编辑 `prepare_ffmpeg_dataset.py`：

```python
def _detect_vulnerability_patterns(self, code: str) -> bool:
    """添加更多漏洞模式"""
    vulnerable_patterns = [
        r"strcpy\s*\(",
        r"strcat\s*\(",
        # 添加你的模式
        r"your_pattern\s*\(",
    ]
    ...
```

### 2. 集成真实CVE数据

```python
def match_with_cve(self, functions: List[Dict], cve_data: Dict) -> List[Dict]:
    """将函数与CVE匹配"""
    for func in functions:
        for cve_id, cve_info in cve_data.items():
            if func['name'] == cve_info.get('function'):
                func['vulnerable'] = 1
                func['cve_id'] = cve_id
    return functions
```

### 3. 添加更多代码分析

```python
def extract_advanced_features(self, code: str) -> Dict:
    """提取高级特征"""
    return {
        'has_buffer_ops': 'memcpy' in code or 'strcpy' in code,
        'has_pointers': '*' in code,
        'has_loops': 'for' in code or 'while' in code,
        'complexity': len(code.split('\n')),
    }
```

---

## 📖 推荐后续步骤

1. **生成数据**
   ```powershell
   python prepare_ffmpeg_dataset.py
   ```

2. **探索数据**
   ```python
   import pandas as pd
   df = pd.read_csv('data/ffmpeg.csv')
   print(df.head())
   print(df['target'].value_counts())
   ```

3. **训练模型**
   ```powershell
   python train.py --csv_file data/ffmpeg.csv --epochs 100
   ```

4. **分析结果**
   ```python
   # 查看哪些函数被错分
   # 分析模型学习的特征
   # 改进漏洞检测规则
   ```

5. **改进算法**
   - 实现完整的AST解析
   - 添加CFG分析
   - 使用真实CVE数据
   - 集成符号执行

---

## 🎯 预期结果

| 阶段 | 准备时间 | 训练时间 | 精度 |
|-----|--------|--------|------|
| 快速演示 | 5分钟 | 1分钟 | ~50% |
| 完整数据 | 20分钟 | 10分钟 | ~60-70% |
| 优化版本 | 1小时 | 30分钟 | ~75-85% |

精度取决于：
- 数据质量 (是否有真实CVE匹配)
- 数据量 (函数数越多越好)
- 模型配置 (隐层维度、层数等)

---

## 🚀 快速命令速查

```powershell
# 一键准备 (最推荐)
python prepare_ffmpeg_dataset.py

# 提取5000个函数
python prepare_ffmpeg_dataset.py --max-functions 5000

# 不克隆，使用现有仓库
python prepare_ffmpeg_dataset.py --no-clone

# 在已准备的数据上训练
python train.py --csv_file data/ffmpeg.csv --epochs 100

# 评估模型
python predict.py --code_file sample.c
```

---

## ✨ 关键点总结

✅ FFmpeg数据集包含真实代码和已知漏洞  
✅ `prepare_ffmpeg_dataset.py` 自动化了所有步骤  
✅ 生成的CSV文件直接可用于训练  
✅ 可以自定义漏洞检测规则  
✅ 可以集成真实CVE数据  

**现在就开始:**
```powershell
python prepare_ffmpeg_dataset.py
```

祝你成功复现论文！🎉
