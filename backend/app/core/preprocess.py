"""图像预处理：letterbox 缩放、归一化、通道转换，适配 YOLO 输入。"""


def letterbox(img, target_size=640, color=(114, 114, 114)):
    """等比缩放并填充到 target_size×target_size，返回处理后图像与缩放参数。

    :param img: OpenCV BGR 图像
    :param target_size: 模型输入边长
    :return: (new_img, ratio, (dw, dh))
    """
    h, w = img.shape[:2]
    ratio = min(target_size / h, target_size / w)
    new_h, new_w = int(round(h * ratio)), int(round(w * ratio))
    resized = img.copy()
    if (new_h, new_w) != (h, w):
        import cv2
        resized = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_LINEAR)

    dw = (target_size - new_w) / 2
    dh = (target_size - new_h) / 2
    import cv2
    top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
    left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
    new_img = cv2.copyMakeBorder(resized, top, bottom, left, right,
                                 cv2.BORDER_CONSTANT, value=color)
    return new_img, ratio, (dw, dh)


def to_tensor(img, target_size=640):
    """letterbox → 归一化 0~1 → HWC 转 CHW → 加 batch 维。"""
    import numpy as np
    lb, ratio, pad = letterbox(img, target_size)
    arr = np.ascontiguousarray(lb, dtype=np.float32) / 255.0
    arr = arr.transpose(2, 0, 1)  # HWC -> CHW
    arr = np.expand_dims(arr, axis=0)  # 加 batch 维
    return arr, ratio, pad
