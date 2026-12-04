"""AI 推理核心封装：多模型注册表 + onnxruntime → ultralytics(pt) → mock 三级回退。

- 预置多个检测模型，可在运行时全局切换；
- 每个模型独立懒加载 ONNX 会话 / PT 模型；
- 权重缺失进入 mock 演示模式，保证无权重时界面与业务流程仍可跑通。
"""
import random
import threading

from app.core.categories import INDEX_TO_CODE, META_BY_CODE
from app.core.preprocess import to_tensor
from app.core.postprocess import nms, scale_boxes
from app.core import model_registry as registry


class _Runner:
    """单个检测模型的推理封装（懒加载权重）。"""

    def __init__(self, model: dict):
        self.model = model
        self.mode = None            # onnx / pt / mock
        self._session = None         # onnxruntime session
        self._pt_model = None        # ultralytics model
        self._load()

    # ---------- 模型加载 ----------
    def _load(self):
        # 1) 尝试 ONNX
        try:
            import onnxruntime as ort
            onnx_path = registry.onnx_path(self.model)
            if onnx_path:
                self._session = ort.InferenceSession(
                    onnx_path, providers=["CPUExecutionProvider"],
                )
                self.mode = "onnx"
                return
        except Exception:
            self._session = None

        # 2) 尝试 PT
        try:
            from ultralytics import YOLO
            pt_path = registry.pt_path(self.model)
            if pt_path:
                self._pt_model = YOLO(pt_path)
                self.mode = "pt"
                return
        except Exception:
            self._pt_model = None

        # 3) mock 兜底
        self.mode = "mock"

    # ---------- 对外推理入口 ----------
    def detect(self, img_bgr):
        h, w = img_bgr.shape[:2]
        if self.mode == "onnx":
            items = self._detect_onnx(img_bgr, w, h)
        elif self.mode == "pt":
            items = self._detect_pt(img_bgr)
        else:
            items = self._detect_mock(w, h)
        return items

    # ---------- ONNX 推理 ----------
    def _detect_onnx(self, img, orig_w, orig_h):
        import numpy as np
        tensor, ratio, pad = to_tensor(img, self.model["imgsz"])
        input_name = self._session.get_inputs()[0].name
        outputs = self._session.run(None, {input_name: tensor})
        pred = np.array(outputs[0])
        # YOLOv8/11/26 导出形状通常为 [1, 4+nc, anchors]，统一转成 [anchors, 4+nc]
        if pred.ndim == 3 and pred.shape[1] < pred.shape[2]:
            pred = pred[0].T
        elif pred.ndim == 3:
            pred = pred[0]

        boxes, scores, labels = [], [], []
        nc = len(INDEX_TO_CODE)
        for row in pred:
            cls_scores = row[4:4 + nc]
            cls_id = int(np.argmax(cls_scores))
            conf = float(cls_scores[cls_id])
            if conf < self.model["conf"]:
                continue
            cx, cy, bw, bh = row[:4]
            x1, y1 = cx - bw / 2, cy - bh / 2
            x2, y2 = cx + bw / 2, cy + bh / 2
            boxes.append([x1, y1, x2, y2])
            scores.append(conf)
            labels.append(cls_id)

        if not boxes:
            return []
        boxes = np.array(boxes, dtype=np.float32)
        keep = nms(boxes, np.array(scores), self.model["iou"])
        boxes = scale_boxes(boxes[keep], ratio, pad, orig_w, orig_h)
        return self._build_items(boxes, np.array(scores)[keep], np.array(labels)[keep])

    # ---------- PT 推理 ----------
    def _detect_pt(self, img):
        results = self._pt_model.predict(
            source=img, conf=self.model["conf"], iou=self.model["iou"],
            imgsz=self.model["imgsz"], verbose=False,
        )
        items = []
        for r in results:
            for b in r.boxes:
                cls_id = int(b.cls[0])
                conf = float(b.conf[0])
                x1, y1, x2, y2 = b.xyxy[0].tolist()
                code = INDEX_TO_CODE[cls_id] if cls_id < len(INDEX_TO_CODE) else "other"
                items.append(self._make_item(code, conf, x1, y1, x2, y2))
        return items

    # ---------- 本地兜底模式 ----------
    def _detect_mock(self, orig_w, orig_h):
        """无权重时生成少量、位置收敛的示例目标，保证界面流程完整。"""
        count = random.choice([1, 1, 1, 2])
        codes = random.sample(INDEX_TO_CODE, count)
        items = []
        for code in codes:
            # 框体控制在画面中小目标尺寸，避免框住整幅画面或整个人物
            bw = random.uniform(0.18, 0.32) * orig_w
            bh = random.uniform(0.18, 0.32) * orig_h
            # 位置收敛在画面中部区域，避免贴边、跨整幅
            x1 = random.uniform(0.10 * orig_w, max(0.11 * orig_w, 0.78 * orig_w - bw))
            y1 = random.uniform(0.10 * orig_h, max(0.11 * orig_h, 0.78 * orig_h - bh))
            x2, y2 = min(orig_w, x1 + bw), min(orig_h, y1 + bh)
            # 置信度取中等区间，避免高置信度误报观感
            conf = round(random.uniform(0.55, 0.80), 3)
            items.append(self._make_item(code, conf, x1, y1, x2, y2))
        return items

    # ---------- 结果结构化 ----------
    def _build_items(self, boxes, scores, labels):
        items = []
        for box, score, cls_id in zip(boxes, scores, labels):
            code = INDEX_TO_CODE[int(cls_id)] if int(cls_id) < len(INDEX_TO_CODE) else "other"
            items.append(self._make_item(code, float(score), *box.tolist()))
        return items

    @staticmethod
    def _make_item(code, confidence, x1, y1, x2, y2):
        meta = META_BY_CODE.get(code, {})
        return {
            "categoryCode": code,
            "categoryName": meta.get("name", code),
            "confidence": round(float(confidence), 3),
            "box": {"x1": round(float(x1), 1), "y1": round(float(y1), 1),
                    "x2": round(float(x2), 1), "y2": round(float(y2), 1)},
        }


class Detector:
    """多模型检测器：维护各模型 Runner，记录当前激活模型。"""

    def __init__(self):
        self._lock = threading.Lock()
        self._runners = {}
        self.active_key = registry.DEFAULT_KEY

    def _runner(self, key: str) -> _Runner:
        if key not in self._runners:
            self._runners[key] = _Runner(registry.get_model(key))
        return self._runners[key]

    def active(self) -> _Runner:
        return self._runner(self.active_key)

    def switch(self, key: str):
        if registry.get_model(key) is None:
            raise ValueError("未知的检测模型")
        self.active_key = key

    def detect(self, img_bgr):
        runner = self.active()
        items = runner.detect(img_bgr)
        model = registry.get_model(self.active_key)
        return {
            "items": items,
            "mode": runner.mode,
            "mock": runner.mode == "mock",
            "model": self.active_key,
            "modelName": model["name"],
        }

    def status(self):
        """返回全部模型信息与当前激活模型。"""
        models = [registry.public_info(m) for m in registry.MODELS]
        active_model = registry.get_model(self.active_key)
        return {
            "activeKey": self.active_key,
            "activeModel": registry.public_info(active_model),
            "models": models,
        }


# 全局单例
_detector = None


def get_detector() -> Detector:
    global _detector
    if _detector is None:
        with threading.Lock():
            if _detector is None:
                _detector = Detector()
    return _detector
