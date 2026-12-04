"""多检测模型注册表。

预置 5 个可在运行时切换的检测模型；每个模型独立配置权重路径、输入尺寸、
置信度 / IoU 阈值与展示元数据。权重缺失时该模型自动回退 Mock 演示模式。

新增模型只需在 MODELS 中追加一条配置，无需改动推理与接口代码。
"""
import os

from app.config import BASE_DIR

# 模型权重目录（backend/app/weights）
WEIGHTS_DIR = BASE_DIR / "app" / "weights"

MODELS = [
    {
        "key": "yolo26n",
        "name": "YOLO26n",
        "family": "Ultralytics YOLO26",
        "year": 2026,
        "scale": "Nano",
        "params": "2.6M",
        "mAP": "41.5",
        "speed": "极快",
        "desc": "2026 最新 SOTA，NMS-free 端到端推理，更轻更快更准。",
        "onnx": "yolo26n.onnx",
        "pt": "yolo26n.pt",
        "imgsz": 640,
        "conf": 0.25,
        "iou": 0.45,
    },
    {
        "key": "yolo11n",
        "name": "YOLO11n",
        "family": "Ultralytics YOLO11",
        "year": 2024,
        "scale": "Nano",
        "params": "2.6M",
        "mAP": "39.5",
        "speed": "极快",
        "desc": "上一代稳定推荐版本，速度与精度均衡，部署成熟。",
        "onnx": "yolo11n.onnx",
        "pt": "yolo11n.pt",
        "imgsz": 640,
        "conf": 0.25,
        "iou": 0.45,
    },
    {
        "key": "yolov8n",
        "name": "YOLOv8n",
        "family": "Ultralytics YOLOv8",
        "year": 2023,
        "scale": "Nano",
        "params": "3.2M",
        "mAP": "37.3",
        "speed": "快",
        "desc": "经典广泛使用版本，社区生态完善，便于二次训练。",
        "onnx": "yolov8n.onnx",
        "pt": "yolov8n.pt",
        "imgsz": 640,
        "conf": 0.25,
        "iou": 0.45,
    },
    {
        "key": "yolov5n",
        "name": "YOLOv5n",
        "family": "Ultralytics YOLOv5",
        "year": 2020,
        "scale": "Nano",
        "params": "1.9M",
        "mAP": "28.0",
        "speed": "快",
        "desc": "轻量老牌模型，资源占用低，适合入门与对比实验。",
        "onnx": "yolov5n.onnx",
        "pt": "yolov5n.pt",
        "imgsz": 640,
        "conf": 0.25,
        "iou": 0.45,
    },
    {
        "key": "rtdetr-r18",
        "name": "RT-DETR-R18",
        "family": "Transformer DETR",
        "year": 2023,
        "scale": "Backbone R18",
        "params": "20.0M",
        "mAP": "48.0",
        "speed": "中等",
        "desc": "Transformer 端到端检测器，作为非 YOLO 架构对比项。",
        "onnx": "rtdetr-r18.onnx",
        "pt": "rtdetr-r18.pt",
        "imgsz": 640,
        "conf": 0.25,
        "iou": 0.45,
    },
]

DEFAULT_KEY = "yolo26n"

# 兼容旧版单权重文件名（best.onnx / best.pt），挂到默认模型上
LEGACY_ONNX = "best.onnx"
LEGACY_PT = "best.pt"


def get_model(key: str):
    for m in MODELS:
        if m["key"] == key:
            return m
    return None


def _exists(filename: str) -> bool:
    return os.path.exists(WEIGHTS_DIR / filename)


def weight_status(model: dict) -> str:
    """返回该模型当前可用的推理方式：onnx / pt / mock。"""
    if _exists(model["onnx"]) or (model["key"] == DEFAULT_KEY and _exists(LEGACY_ONNX)):
        return "onnx"
    if _exists(model["pt"]) or (model["key"] == DEFAULT_KEY and _exists(LEGACY_PT)):
        return "pt"
    return "mock"


def onnx_path(model: dict):
    if _exists(model["onnx"]):
        return str(WEIGHTS_DIR / model["onnx"])
    if model["key"] == DEFAULT_KEY and _exists(LEGACY_ONNX):
        return str(WEIGHTS_DIR / LEGACY_ONNX)
    return None


def pt_path(model: dict):
    if _exists(model["pt"]):
        return str(WEIGHTS_DIR / model["pt"])
    if model["key"] == DEFAULT_KEY and _exists(LEGACY_PT):
        return str(WEIGHTS_DIR / LEGACY_PT)
    return None


def public_info(model: dict) -> dict:
    """返回前端展示用的模型信息（不含本地绝对路径）。"""
    return {
        "key": model["key"],
        "name": model["name"],
        "family": model["family"],
        "year": model["year"],
        "scale": model["scale"],
        "params": model["params"],
        "mAP": model["mAP"],
        "speed": model["speed"],
        "desc": model["desc"],
        "imgsz": model["imgsz"],
        "confThreshold": model["conf"],
        "iouThreshold": model["iou"],
        "mode": weight_status(model),
        "mock": weight_status(model) == "mock",
    }
