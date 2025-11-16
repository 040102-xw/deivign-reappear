"""
模型训练脚本
"""

import os
import torch
import torch.nn as nn
import torch.optim as optim
from pathlib import Path
import argparse
from tqdm import tqdm

from model.gnn_model import DEVIGN
from utils.data_loader import DevignDataset, create_train_val_split


def train_epoch(model, train_loader, optimizer, criterion, device):
    """训练一个epoch"""
    model.train()
    total_loss = 0
    correct = 0
    total = 0
    
    for batch in tqdm(train_loader, desc='Training'):
        batch = batch.to(device)
        
        # 前向传播
        # 处理batch属性：新版本的PyG可能没有batch属性
        batch_attr = batch.batch if hasattr(batch, 'batch') else torch.zeros(batch.x.shape[0], dtype=torch.long, device=device)
        out = model(batch.x, batch.edge_index, batch_attr)
        
        # 计算损失
        loss = criterion(out, batch.y)
        
        # 反向传播
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        
        total_loss += loss.item()
        
        # 计算准确率
        pred = out.argmax(dim=1)
        correct += (pred == batch.y).sum().item()
        total += batch.y.size(0)
    
    avg_loss = total_loss / len(train_loader)
    accuracy = correct / total
    
    return avg_loss, accuracy


def evaluate(model, val_loader, criterion, device):
    """评估模型"""
    model.eval()
    total_loss = 0
    correct = 0
    total = 0
    
    with torch.no_grad():
        for batch in tqdm(val_loader, desc='Evaluating'):
            batch = batch.to(device)
            
            # 处理batch属性
            batch_attr = batch.batch if hasattr(batch, 'batch') else torch.zeros(batch.x.shape[0], dtype=torch.long, device=device)
            out = model(batch.x, batch.edge_index, batch_attr)
            loss = criterion(out, batch.y)
            
            total_loss += loss.item()
            
            pred = out.argmax(dim=1)
            correct += (pred == batch.y).sum().item()
            total += batch.y.size(0)
    
    avg_loss = total_loss / len(val_loader)
    accuracy = correct / total
    
    return avg_loss, accuracy


def train(args):
    """主训练函数"""
    
    # 设置设备
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    # 创建数据集
    print("Loading dataset...")
    csv_file = args.csv_file if args.csv_file else "csv/ffmpeg.csv"
    
    dataset = DevignDataset(csv_file=csv_file)
    train_loader, val_loader = create_train_val_split(dataset, train_ratio=0.8)
    
    print(f"Train samples: {len(train_loader.dataset)}")
    print(f"Val samples: {len(val_loader.dataset)}")
    
    # 创建模型
    print("Creating model...")
    model = DEVIGN(
        input_dim=args.input_dim,
        hidden_dim=args.hidden_dim,
        output_dim=args.output_dim,
        num_layers=args.num_layers,
        dropout=args.dropout
    ).to(device)
    
    print(f"Model parameters: {sum(p.numel() for p in model.parameters())}")
    
    # 优化器和损失函数
    optimizer = optim.Adam(model.parameters(), lr=args.learning_rate, weight_decay=args.weight_decay)
    criterion = nn.CrossEntropyLoss()
    
    # 训练循环
    print(f"Starting training for {args.epochs} epochs...")
    
    best_val_acc = 0
    patience_counter = 0
    
    for epoch in range(args.epochs):
        # 训练
        train_loss, train_acc = train_epoch(model, train_loader, optimizer, criterion, device)
        
        # 评估
        val_loss, val_acc = evaluate(model, val_loader, criterion, device)
        
        print(f"\nEpoch {epoch+1}/{args.epochs}")
        print(f"Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.4f}")
        print(f"Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.4f}")
        
        # 保存最佳模型
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            patience_counter = 0
            
            checkpoint_dir = Path("checkpoint")
            checkpoint_dir.mkdir(exist_ok=True)
            torch.save(model.state_dict(), checkpoint_dir / "best_model.pt")
            print(f"Saved best model with Val Acc: {val_acc:.4f}")
        else:
            patience_counter += 1
            
            if patience_counter >= args.patience:
                print(f"Early stopping at epoch {epoch+1}")
                break
    
    print("\nTraining completed!")
    print(f"Best Val Accuracy: {best_val_acc:.4f}")
    
    return model


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train DEVIGN model")
    
    # 模型参数
    parser.add_argument("--input_dim", type=int, default=100, help="Input dimension")
    parser.add_argument("--hidden_dim", type=int, default=100, help="Hidden dimension")
    parser.add_argument("--output_dim", type=int, default=2, help="Output dimension")
    parser.add_argument("--num_layers", type=int, default=3, help="Number of GCN layers")
    parser.add_argument("--dropout", type=float, default=0.2, help="Dropout rate")
    
    # 训练参数
    parser.add_argument("--learning_rate", type=float, default=0.001, help="Learning rate")
    parser.add_argument("--weight_decay", type=float, default=1e-5, help="Weight decay")
    parser.add_argument("--epochs", type=int, default=100, help="Number of epochs")
    parser.add_argument("--patience", type=int, default=10, help="Early stopping patience")
    
    # 数据参数
    parser.add_argument("--csv_file", type=str, default=None, help="CSV file path")
    
    args = parser.parse_args()
    
    train(args)
