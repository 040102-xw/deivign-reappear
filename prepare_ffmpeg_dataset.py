"""
FFmpeg数据集准备工具

使用FFmpeg源码和漏洞数据库构建DEVIGN训练数据集
"""

import os
import re
import json
import csv
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import sys

class FFmpegDatasetBuilder:
    """FFmpeg数据集构建器"""
    
    def __init__(self, ffmpeg_repo_path: str, output_dir: str = "data"):
        """
        初始化数据集构建器
        
        Args:
            ffmpeg_repo_path: FFmpeg源码仓库路径
            output_dir: 输出目录
        """
        self.repo_path = Path(ffmpeg_repo_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.functions = []  # 提取的函数列表
        self.vulnerabilities = {}  # 漏洞信息
        
    def clone_ffmpeg(self, url: str = "https://github.com/FFmpeg/FFmpeg.git") -> bool:
        """
        克隆FFmpeg仓库
        
        Args:
            url: FFmpeg GitHub URL
            
        Returns:
            是否成功
        """
        if self.repo_path.exists() and (self.repo_path / ".git").exists():
            print(f"✓ FFmpeg仓库已存在: {self.repo_path}")
            return True
        
        print(f"正在克隆FFmpeg仓库... (这可能需要几分钟)")
        try:
            subprocess.run(
                ["git", "clone", "--depth", "1", url, str(self.repo_path)],
                check=True,
                capture_output=True
            )
            print(f"✓ FFmpeg克隆成功")
            return True
        except Exception as e:
            print(f"✗ 克隆失败: {e}")
            print(f"  提示: 你可以手动克隆: git clone {url}")
            return False
    
    def extract_c_files(self) -> List[Path]:
        """
        提取所有C/C++源文件
        
        Returns:
            C文件路径列表
        """
        c_files = list(self.repo_path.rglob("*.c"))
        h_files = list(self.repo_path.rglob("*.h"))
        
        print(f"\n找到文件:")
        print(f"  - .c文件: {len(c_files)}")
        print(f"  - .h文件: {len(h_files)}")
        
        return c_files[:100]  # 限制为前100个文件
    
    def extract_functions(self, c_files: List[Path], max_functions: int = 1000) -> List[Dict]:
        """
        从C文件中提取函数
        
        Args:
            c_files: C文件列表
            max_functions: 最大函数数
            
        Returns:
            函数列表
        """
        print(f"\n提取函数...")
        
        functions = []
        function_pattern = re.compile(
            r"(?:^|\n)"  # 行开始
            r"(?:static\s+)?"  # 可选的static
            r"(?:inline\s+)?"  # 可选的inline
            r"(\w+)\s+"  # 返回类型
            r"(\w+)\s*\("  # 函数名和(
            r"([^{]*?)\)\s*\{",  # 参数
            re.MULTILINE
        )
        
        for file_path in c_files:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                matches = function_pattern.finditer(content)
                
                for match in matches:
                    if len(functions) >= max_functions:
                        break
                    
                    return_type, func_name, params = match.groups()
                    
                    # 简单的启发式漏洞检测
                    has_vulnerability = self._detect_vulnerability_patterns(content)
                    
                    functions.append({
                        'id': len(functions) + 1,
                        'name': func_name,
                        'return_type': return_type,
                        'params': params.strip(),
                        'file': str(file_path.relative_to(self.repo_path)),
                        'vulnerable': 1 if has_vulnerability else 0,
                        'function': match.group(0),  # 完整函数签名
                    })
                    
                    if len(functions) % 100 == 0:
                        print(f"  已提取: {len(functions)} 个函数")
                
                if len(functions) >= max_functions:
                    break
                    
            except Exception as e:
                print(f"  警告: 读取 {file_path} 失败: {e}")
        
        print(f"✓ 共提取 {len(functions)} 个函数")
        return functions
    
    def _detect_vulnerability_patterns(self, code: str) -> bool:
        """
        检测常见的漏洞模式
        
        Args:
            code: 代码字符串
            
        Returns:
            是否检测到漏洞模式
        """
        vulnerable_patterns = [
            r"strcpy\s*\(",  # 缓冲区溢出
            r"strcat\s*\(",  # 缓冲区溢出
            r"sprintf\s*\(",  # 格式字符串
            r"gets\s*\(",  # 缓冲区溢出
            r"scanf\s*\(",  # 缓冲区溢出
            r"malloc.*\*p\s*=[^=]",  # 内存相关
            r"free\s*\([^)]*\)[^;]*\*",  # use-after-free
        ]
        
        for pattern in vulnerable_patterns:
            if re.search(pattern, code, re.IGNORECASE):
                return True
        
        return False
    
    def load_cve_data(self, cve_file: Optional[str] = None) -> Dict:
        """
        加载CVE漏洞数据
        
        Args:
            cve_file: CVE文件路径
            
        Returns:
            CVE数据字典
        """
        cve_data = {}
        
        if cve_file and Path(cve_file).exists():
            try:
                with open(cve_file, 'r') as f:
                    cve_data = json.load(f)
                print(f"✓ 加载CVE数据: {len(cve_data)} 项")
            except Exception as e:
                print(f"警告: 加载CVE数据失败: {e}")
        else:
            print("提示: 没有提供CVE数据文件")
        
        return cve_data
    
    def generate_csv(self, functions: List[Dict], output_file: str = None) -> str:
        """
        生成CSV数据集
        
        Args:
            functions: 函数列表
            output_file: 输出文件名
            
        Returns:
            输出文件路径
        """
        if output_file is None:
            output_file = self.output_dir / f"ffmpeg_dataset_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        else:
            output_file = self.output_dir / output_file
        
        print(f"\n生成CSV文件...")
        
        try:
            with open(output_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(
                    f,
                    fieldnames=['id', 'name', 'file', 'function', 'target'],
                    extrasaction='ignore'
                )
                writer.writeheader()
                
                for func in functions:
                    writer.writerow({
                        'id': func['id'],
                        'name': func['name'],
                        'file': func['file'],
                        'function': func['function'][:500],  # 限制长度
                        'target': func['vulnerable']
                    })
            
            print(f"✓ CSV文件生成成功: {output_file}")
            print(f"  - 总函数数: {len(functions)}")
            print(f"  - 有漏洞: {sum(1 for f in functions if f['vulnerable'] == 1)}")
            print(f"  - 无漏洞: {sum(1 for f in functions if f['vulnerable'] == 0)}")
            
            return str(output_file)
        
        except Exception as e:
            print(f"✗ 生成CSV失败: {e}")
            return None
    
    def generate_json(self, functions: List[Dict], output_file: str = None) -> str:
        """
        生成JSON数据集
        
        Args:
            functions: 函数列表
            output_file: 输出文件名
            
        Returns:
            输出文件路径
        """
        if output_file is None:
            output_file = self.output_dir / f"ffmpeg_dataset_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        else:
            output_file = self.output_dir / output_file
        
        print(f"\n生成JSON文件...")
        
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(functions, f, indent=2, ensure_ascii=False)
            
            print(f"✓ JSON文件生成成功: {output_file}")
            
            return str(output_file)
        
        except Exception as e:
            print(f"✗ 生成JSON失败: {e}")
            return None
    
    def prepare_dataset(self, clone: bool = True, max_functions: int = 1000) -> Dict:
        """
        完整的数据集准备流程
        
        Args:
            clone: 是否克隆FFmpeg仓库
            max_functions: 最大函数数
            
        Returns:
            结果字典
        """
        print("="*60)
        print("FFmpeg数据集准备工具")
        print("="*60)
        
        # 步骤1: 克隆仓库
        if clone:
            if not self.clone_ffmpeg():
                return {'success': False, 'error': '克隆失败'}
        
        # 步骤2: 提取C文件
        c_files = self.extract_c_files()
        if not c_files:
            return {'success': False, 'error': '未找到C文件'}
        
        # 步骤3: 提取函数
        functions = self.extract_functions(c_files, max_functions)
        if not functions:
            return {'success': False, 'error': '未提取到函数'}
        
        # 步骤4: 生成数据集
        csv_file = self.generate_csv(functions, "ffmpeg.csv")
        json_file = self.generate_json(functions, "ffmpeg.json")
        
        print("\n" + "="*60)
        print("✓ 数据集准备完成!")
        print("="*60)
        
        return {
            'success': True,
            'csv_file': csv_file,
            'json_file': json_file,
            'functions': len(functions),
            'vulnerable': sum(1 for f in functions if f['vulnerable'] == 1),
            'safe': sum(1 for f in functions if f['vulnerable'] == 0),
        }


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="FFmpeg数据集准备工具")
    parser.add_argument(
        "--repo",
        type=str,
        default="FFmpeg",
        help="FFmpeg仓库路径 (默认: FFmpeg)"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="data",
        help="输出目录 (默认: data)"
    )
    parser.add_argument(
        "--max-functions",
        type=int,
        default=1000,
        help="最大函数数 (默认: 1000)"
    )
    parser.add_argument(
        "--no-clone",
        action="store_true",
        help="不克隆仓库，使用现有的"
    )
    parser.add_argument(
        "--cve-file",
        type=str,
        default=None,
        help="CVE数据文件路径"
    )
    
    args = parser.parse_args()
    
    # 创建构建器
    builder = FFmpegDatasetBuilder(args.repo, args.output)
    
    # 准备数据集
    result = builder.prepare_dataset(
        clone=not args.no_clone,
        max_functions=args.max_functions
    )
    
    if result['success']:
        print(f"\n数据集已保存到:")
        print(f"  - CSV: {result['csv_file']}")
        print(f"  - JSON: {result['json_file']}")
        print(f"\n统计信息:")
        print(f"  - 总函数数: {result['functions']}")
        print(f"  - 有漏洞: {result['vulnerable']}")
        print(f"  - 无漏洞: {result['safe']}")
        
        print(f"\n接下来:")
        print(f"  python train.py --csv_file {result['csv_file']}")
    else:
        print(f"\n✗ 准备失败: {result.get('error', '未知错误')}")
        sys.exit(1)


if __name__ == "__main__":
    main()
