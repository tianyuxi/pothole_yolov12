# -*- coding: utf-8 -*-=
"""
prepare_dataset.py
=====================================================================
道路坑洼数据集准备工具

功能：
  1. 把散放的图片 + 标注整理成 YOLO 标准目录结构
  2. 按 1265 / 401 / 118 的比例自动划分 训练集 / 验证集 / 测试集
  3. 自动生成 data.yaml

用法：
    # 已有 images/ 与 labels/ 平铺在同一目录
    python prepare_dataset.py --src F:\\道路坑洼检测数据集 --out datasets/pothole

    # 仅按现有结构划分（不移动文件）
    python prepare_dataset.py --src F:\\道路坑洼检测数据集 --out datasets/pothole --no-move
======================================================================
"""

import os
import shutil
import random
from pathlib import Path

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
RATIOS = {"train": 1265, "val": 401, "test": 118}


def collect_pairs(src: Path):
    """扫描 src 下的图片，按同名规则找到对应的 .txt 标注。"""
    pairs = []
    for img in sorted(src.rglob("*")):
        if img.suffix.lower() not in IMAGE_EXTS:
            continue
        # 优先查找同目录下的同名 txt
        label = img.with_suffix(".txt")
        if not label.exists():
            # 再尝试 labels/ 子目录结构
            label = src / "labels" / f"{img.stem}.txt"
        pairs.append((img, label if label.exists() else None))
    return pairs


def split_pairs(pairs, ratios=None, seed=42):
    """按比例划分数据集。"""
    random.seed(seed)
    items = list(pairs)
    random.shuffle(items)

    ratios = ratios or RATIOS
    total = sum(ratios.values())
    n = len(items)

    n_train = ratios["train"]
    n_val = ratios["val"]

    # 若样本不足，按比例缩放
    if n < total:
        n_train = int(n * ratios["train"] / total)
        n_val = int(n * ratios["val"] / total)

    n_test = max(0, n - n_train - n_val)

    train = items[:n_train]
    val = items[n_train:n_train + n_val]
    test = items[n_train + n_val:n_train + n_val + n_test]
    return {"train": train, "val": val, "test": test}


def organize(pairs_by_split, out: Path, move=False):
    """把划分后的数据写入标准目录结构。"""
    for split, pairs in pairs_by_split.items():
        img_dir = out / "images" / split
        lbl_dir = out / "labels" / split
        img_dir.mkdir(parents=True, exist_ok=True)
        lbl_dir.mkdir(parents=True, exist_ok=True)

        for idx, (img, label) in enumerate(pairs):
            stem = f"{split}_{idx:06d}{img.suffix.lower()}"
            dst_img = img_dir / stem
            dst_lbl = lbl_dir / f"{Path(stem).stem}.txt"

            if move:
                shutil.move(str(img), str(dst_img))
            else:
                shutil.copy2(str(img), str(dst_img))

            if label is not None:
                content = label.read_text(encoding="utf-8", errors="ignore")
                if move:
                    shutil.move(str(label), str(dst_lbl))
                else:
                    dst_lbl.write_text(content, encoding="utf-8")
            else:
                # 无标注的空文件，Ultralytics 视为背景图
                dst_lbl.write_text("", encoding="utf-8")

        print(f"  {split:5s} -> {len(pairs):5d} 张  ({img_dir})")


def write_yaml(out: Path):
    """生成 data.yaml。"""
    out.mkdir(parents=True, exist_ok=True)
    yaml_path = out / "data.yaml"
    yaml_path.write_text(
        "# 自动生成的数据集配置\n"
        f"train: {out.as_posix()}/images/train\n"
        f"val: {out.as_posix()}/images/val\n"
        f"test: {out.as_posix()}/images/test\n"
        "\n"
        "# 类别数\n"
        "nc: 1\n"
        "\n"
        "# 类别名称\n"
        "names: ['pothole']\n",
        encoding="utf-8",
    )
    print(f"\n已生成数据集配置: {yaml_path}")


def main():
    import argparse

    parser = argparse.ArgumentParser(description="道路坑洼数据集准备工具")
    parser.add_argument("--src", required=True, type=str,
                        help="原始数据目录（包含图片与标注）")
    parser.add_argument("--out", default="datasets/pothole", type=str,
                        help="输出目录")
    parser.add_argument("--no-move", action="store_true",
                        help="复制而非移动原始文件")
    parser.add_argument("--seed", type=int, default=42, help="随机种子")
    args = parser.parse_args()

    src = Path(args.src)
    out = Path(args.out)

    if not src.exists():
        print(f"错误: 源目录不存在 -> {src}")
        return

    print(f"扫描源目录: {src}")
    pairs = collect_pairs(src)
    print(f"共找到 {len(pairs)} 张图片")

    labeled = sum(1 for _, l in pairs if l is not None)
    print(f"其中 {labeled} 张带标注, {len(pairs) - labeled} 张无标注")

    if not pairs:
        print("没有找到任何图片，请检查 --src 参数。")
        return

    print("\n划分数据集 (train/val/test = 1265/401/118) ...")
    splits = split_pairs(pairs, seed=args.seed)
    organize(splits, out, move=not args.no_move)
    write_yaml(out)


if __name__ == "__main__":
    main()
