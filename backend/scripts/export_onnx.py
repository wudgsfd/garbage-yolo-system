"""把训练得到的 best.pt 导出为 best.onnx，放入 app/weights/。

在外部 GPU 环境训练完成后执行：
    python scripts/export_onnx.py
"""
from pathlib import Path
from ultralytics import YOLO

WEIGHTS_DIR = Path(__file__).resolve().parent.parent / "app" / "weights"


def main(pt_path: str = "best.pt"):
    model = YOLO(pt_path)
    exported = model.export(format="onnx", imgsz=640, opset=12)
    WEIGHTS_DIR.mkdir(parents=True, exist_ok=True)
    print(f"ONNX 已导出：{exported}")
    print(f"请将生成的 best.onnx 复制到：{WEIGHTS_DIR / 'best.onnx'}")


if __name__ == "__main__":
    main()
