"""
FFmpeg数据集交互式配置工具

帮助用户选择合适的数据集准备方式
"""

import os
import sys
from pathlib import Path


def print_banner():
    """打印欢迎信息"""
    print("\n" + "="*60)
    print("🎯 FFmpeg 数据集准备工具")
    print("="*60)
    print()


def show_menu():
    """显示菜单"""
    print("请选择操作方式:\n")
    print("1️⃣  快速开始 (推荐)")
    print("   - 自动克隆FFmpeg")
    print("   - 提取1000个函数")
    print("   - 生成CSV和JSON")
    print("   耗时: ~10-30分钟\n")
    
    print("2️⃣  自定义参数")
    print("   - 指定函数数量")
    print("   - 指定输出目录")
    print("   - 自定义漏洞规则\n")
    
    print("3️⃣  使用现有FFmpeg仓库")
    print("   - 跳过克隆")
    print("   - 使用本地仓库")
    print("   耗时: ~2-10分钟\n")
    
    print("4️⃣  只查看帮助")
    print("   - 查看文档")
    print("   - 查看示例\n")
    
    print("5️⃣  退出\n")


def option_1_quick_start():
    """快速开始"""
    print("\n" + "-"*60)
    print("快速开始")
    print("-"*60)
    print("\n这会运行以下命令:")
    print("  python prepare_ffmpeg_dataset.py\n")
    
    confirm = input("确定开始吗? (y/n): ").strip().lower()
    if confirm != 'y':
        print("已取消\n")
        return
    
    print("\n正在启动...")
    os.system("python prepare_ffmpeg_dataset.py")


def option_2_custom_params():
    """自定义参数"""
    print("\n" + "-"*60)
    print("自定义参数")
    print("-"*60)
    
    print("\n请输入以下信息 (按Enter使用默认值):\n")
    
    # 函数数量
    func_count = input("最大函数数 (默认 1000): ").strip()
    if not func_count:
        func_count = "1000"
    
    # 输出目录
    output_dir = input("输出目录 (默认 data): ").strip()
    if not output_dir:
        output_dir = "data"
    
    # 仓库路径
    repo_path = input("仓库路径 (默认 FFmpeg): ").strip()
    if not repo_path:
        repo_path = "FFmpeg"
    
    print(f"\n将运行:")
    cmd = f"python prepare_ffmpeg_dataset.py --max-functions {func_count} --output {output_dir} --repo {repo_path}"
    print(f"  {cmd}\n")
    
    confirm = input("确定开始吗? (y/n): ").strip().lower()
    if confirm != 'y':
        print("已取消\n")
        return
    
    print("\n正在启动...")
    os.system(cmd)


def option_3_use_existing():
    """使用现有FFmpeg"""
    print("\n" + "-"*60)
    print("使用现有FFmpeg仓库")
    print("-"*60)
    
    # 检查FFmpeg是否存在
    if Path("FFmpeg").exists():
        print("\n✓ 检测到本地 FFmpeg 仓库")
        repo_path = "FFmpeg"
    else:
        print("\n✗ 未找到本地 FFmpeg 仓库")
        repo_path = input("请输入FFmpeg仓库路径: ").strip()
        
        if not Path(repo_path).exists():
            print(f"✗ 路径不存在: {repo_path}\n")
            return
    
    print(f"\n使用仓库: {repo_path}")
    
    func_count = input("最大函数数 (默认 1000): ").strip()
    if not func_count:
        func_count = "1000"
    
    print(f"\n将运行:")
    cmd = f"python prepare_ffmpeg_dataset.py --no-clone --repo {repo_path} --max-functions {func_count}"
    print(f"  {cmd}\n")
    
    confirm = input("确定开始吗? (y/n): ").strip().lower()
    if confirm != 'y':
        print("已取消\n")
        return
    
    print("\n正在启动...")
    os.system(cmd)


def option_4_help():
    """显示帮助"""
    print("\n" + "-"*60)
    print("帮助信息")
    print("-"*60)
    
    help_text = """
📚 FFmpeg数据集使用指南

【什么是FFmpeg数据集?】
FFmpeg是一个大型开源多媒体框架，包含大量C代码和已知漏洞。
这使它成为DEVIGN论文的完美训练数据集。

【为什么用FFmpeg?】
✓ 真实的代码库
✓ 大量已知漏洞
✓ 论文中使用的原始数据集

【数据集会包含什么?】
- 从FFmpeg代码中提取的C函数
- 标注是否有漏洞 (基于启发式方法)
- CSV格式，可直接用于训练

【快速命令】

1️⃣  一键准备 (最简单)
   python prepare_ffmpeg_dataset.py
   
2️⃣  自定义参数
   python prepare_ffmpeg_dataset.py --max-functions 5000
   
3️⃣  使用现有仓库
   python prepare_ffmpeg_dataset.py --no-clone
   
4️⃣  查看帮助
   python prepare_ffmpeg_dataset.py --help

【准备数据后如何使用?】

1. 查看生成的文件
   ls data/

2. 训练模型
   python train.py --csv_file data/ffmpeg.csv --epochs 100

3. 进行预测
   python predict.py --code "your code here"

【预期耗时】
- 快速版本 (100个函数): ~2 分钟
- 标准版本 (1000个函数): ~10 分钟
- 完整版本 (5000个函数): ~30 分钟

【需要帮助?】
查看详细文档:
  FFmpeg数据集使用指南.md

【常见问题】
Q: 为什么这么慢?
A: 因为要从GitHub克隆1GB+的代码。
   可以用 --no-clone 跳过克隆。

Q: 可以中断吗?
A: 可以，Ctrl+C 中断。
   下次运行时用 --no-clone 跳过克隆。

Q: 数据质量如何?
A: 使用启发式漏洞检测，不如真实CVE准确。
   但足够用于演示和学习。
"""
    print(help_text)


def main():
    """主函数"""
    print_banner()
    
    while True:
        show_menu()
        
        choice = input("请选择 (1-5): ").strip()
        
        if choice == '1':
            option_1_quick_start()
        elif choice == '2':
            option_2_custom_params()
        elif choice == '3':
            option_3_use_existing()
        elif choice == '4':
            option_4_help()
        elif choice == '5':
            print("\n👋 再见!\n")
            sys.exit(0)
        else:
            print("\n❌ 无效选择，请重试\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  操作被中断\n")
        sys.exit(0)
