# -*- coding: utf-8 -*-
"""
train.py
======================================================================
基于深度学习 YOLOv12 的道路坑洼识别检测系统 —— 模型训练脚本

用法：
    python train.py                       # 使用默认配置 yolo12s + data.yaml
    python train.py --model yolo12n       # 切换模型规模
    python train.py --epochs 200 --batch 16
    python train.py --data data.yaml --device 0
======================================================================
"""

import argparse
import os
import torch
from ultralytics import YOLO

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def parse_args():
    parser = argparse.ArgumentParser(description="YOLOv12 道路坑洼检测训练")
    parser.add_argument("--model", type=str, default="yolo12s",
                        choices=["yolo12n", "yolo12s", "yolo12m",
                                 "yolo12b", "yolo12l", "yolo12x"],
                        help="模型规模: n/s/m/b/l/x")
    parser.add_argument("--data", type=str, default="data.yaml",
                        help="数据集配置文件路径")
    parser.add_argument("--epochs", type=int, default=100, help="训练轮数")
    parser.add_argument("--batch", type=int, default=8, help="每批图像数")
    parser.add_argument("--img", type=int, default=640, help="输入分辨率")
    parser.add_argument("--device", type=str, default="0",
                        help="训练设备, 如 '0' / 'cpu' / '0,1'")
    parser.add_argument("--workers", type=int, default=0, help="数据加载线程")
    parser.add_argument("--project", type=str, default="runs", help="输出目录")
    parser.add_argument("--name", type=str, default="exp", help="实验名称")
    parser.add_argument("--patience", type=int, default=50, help="早停 patience")
    return parser.parse_args()


def main():
    args = parse_args()

    print("=" * 60)
    print("YOLOv12 道路坑洼识别检测 —— 模型训练")
    print("=" * 60)
    print(f"模型规模   : {args.model}")
    print(f"数据集     : {args.data}")
    print(f"训练轮数   : {args.epochs}")
    print(f"批大小     : {args.batch}")
    print(f"分辨率     : {args.img}")
    print(f"设备       : {args.device} "
          f"(CUDA可用: {torch.cuda.is_available()})")
    print("=" * 60)

    model_path = f"{args.model}.pt"
    data_path = args.data if os.path.isabs(args.data) \
        else os.path.join(BASE_DIR, args.data)

    model = YOLO(model_path)
    results = model.train(
        data=data_path,
        epochs=args.epochs,
        batch=args.batch,
        imgsz=args.img,
        device=args.device,
        workers=args.workers,
        patience=args.patience,
        project=os.path.join(BASE_DIR, args.project),
        name=args.name,
        exist_ok=True,
        pretrained=True,
        optimizer="auto",
        seed=42,
        verbose=True,
    )

    print("=" * 60)
    print("训练完成！")
    print(f"最佳权重: {results.save_dir}")
    print(f"权重路径: {os.path.join(results.save_dir, 'weights', 'best.pt')}")
    print("=" * 60)

    # 在验证集上评估最佳模型
    best = os.path.join(results.save_dir, "weights", "best.pt")
    if os.path.exists(best):
        print("\n正在使用最佳权重进行验证集评估 ...")
        metrics = YOLO(best).val(data=data_path, device=args.device)
        print(f"mAP50    : {metrics.box.map50:.4f}")
        print(f"mAP50-95 : {metrics.box.map:.4f}")
        print(f"Precision: {metrics.box.mp:.4f}")
        print(f"Recall   : {metrics.box.mr:.4f}")


if __name__ == "__main__":
    main()
