"""后处理：NMS、坐标还原、结果画框。"""
import os
from app.core.categories import META_BY_CODE


def nms(boxes, scores, iou_thresh=0.45):
    """简化 NMS，返回保留的索引列表。"""
    import numpy as np
    if len(boxes) == 0:
        return []
    x1, y1, x2, y2 = boxes[:, 0], boxes[:, 1], boxes[:, 2], boxes[:, 3]
    areas = (x2 - x1) * (y2 - y1)
    order = scores.argsort()[::-1]
    keep = []
    while order.size > 0:
        i = order[0]
        keep.append(i)
        rest = order[1:]
        xx1 = np.maximum(x1[i], x1[rest])
        yy1 = np.maximum(y1[i], y1[rest])
        xx2 = np.minimum(x2[i], x2[rest])
        yy2 = np.minimum(y2[i], y2[rest])
        w = np.maximum(0.0, xx2 - xx1)
        h = np.maximum(0.0, yy2 - yy1)
        inter = w * h
        iou = inter / (areas[i] + areas[rest] - inter + 1e-6)
        rest = rest[iou <= iou_thresh]
        order = rest
    return keep


def scale_boxes(boxes, ratio, pad, orig_w, orig_h):
    """把 letterbox 坐标系下的框还原到原图坐标。"""
    import numpy as np
    dw, dh = pad
    boxes[:, [0, 2]] -= dw
    boxes[:, [1, 3]] -= dh
    boxes /= ratio
    boxes[:, [0, 2]] = np.clip(boxes[:, [0, 2]], 0, orig_w)
    boxes[:, [1, 3]] = np.clip(boxes[:, [1, 3]], 0, orig_h)
    return boxes


def draw_boxes(img, items):
    """在原图副本上按类别配色画矩形框与中文标签，返回结果图（BGR）。"""
    import os
    import cv2
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont

    out = img.copy()
    font = _load_font(16)

    # 1) OpenCV 画矩形框
    for it in items:
        box = it["box"]
        x1, y1, x2, y2 = int(box["x1"]), int(box["y1"]), int(box["x2"]), int(box["y2"])
        meta = META_BY_CODE.get(it["categoryCode"])
        color = tuple(int(meta["color"][i:i + 2], 16) for i in (1, 3, 5)) if meta else (34, 197, 94)
        cv2.rectangle(out, (x1, y1), (x2, y2), (color[2], color[1], color[0]), 2)

    # 2) Pillow 绘制中文标签（OpenCV 内置字体不含中文字形）
    pil = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil)
    for it in items:
        box = it["box"]
        x1, y1 = int(box["x1"]), int(box["y1"])
        meta = META_BY_CODE.get(it["categoryCode"])
        rgb = tuple(int(meta["color"][i:i + 2], 16) for i in (1, 3, 5)) if meta else (34, 197, 94)
        label = f"{it['categoryName']} {it['confidence'] * 100:.1f}%"
        bbox = draw.textbbox((0, 0), label, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        ty = max(0, y1 - th - 10)
        draw.rectangle([x1, ty, x1 + tw + 8, ty + th + 6], fill=rgb)
        draw.text((x1 + 4, ty + 3), label, fill=(255, 255, 255), font=font)

    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)


_FONT_CACHE = None
_FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def _load_font(size):
    """懒加载并缓存中文字体，找不到时回退默认字体。"""
    global _FONT_CACHE
    from PIL import ImageFont
    if _FONT_CACHE is not None:
        return _FONT_CACHE
    for path in _FONT_CANDIDATES:
        if os.path.exists(path):
            try:
                _FONT_CACHE = ImageFont.truetype(path, size)
                return _FONT_CACHE
            except Exception:
                continue
    _FONT_CACHE = ImageFont.load_default()
    return _FONT_CACHE
