"""YOLOv8n 训练脚本（在带 GPU 的外部环境执行，本机无 CUDA 不运行）。

数据集目录结构见方案文档 3.4.2 节；data.yaml 中类别顺序必须为：
0 recyclable, 1 kitchen, 2 hazardous, 3 other。

依赖：ultralytics==8.3.x、PyTorch(GPU 版)。
运行：python scripts/train.py
"""
from ultralytics import YOLO


def main():
    # 可选 yolov8n.pt / yolo11n.pt，按需替换
    model = YOLO("yolov8n.pt")

    model.train(
        data="datasets/garbage/data.yaml",
        epochs=120,
        batch=16,
        imgsz=640,
        optimizer="AdamW",
        lr0=0.01,
        device=0,            # GPU 卡号；CPU 训练改为 device="cpu"（很慢，不推荐）
        project="runs/garbage",
        name="yolov8n",
        # 数据增强
        hsv_h=0.015, hsv_s=0.6, hsv_v=0.4,
        fliplr=0.5, flipud=0.0,
        degrees=15.0, scale=0.5, mosaic=1.0,
        patience=20,
    )

    # 训练评估：mAP、Precision、Recall、PR 曲线、混淆矩阵由 Ultralytics 自动输出
    metrics = model.val()
    print(f"mAP@0.5: {metrics.box.map50:.4f}")
    print(f"mAP@0.5:0.95: {metrics.box.map:.4f}")


if __name__ == "__main__":
    main()
