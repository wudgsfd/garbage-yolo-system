"""识别业务编排：文件校验 → 读图 → 推理 → 画框 → 落库。"""
import json
import os
import uuid
from datetime import datetime

from app.config import Config
from app.extensions import db
from app.models.record import DetectRecord
from app.models.category import GarbageCategory
from app.core.detector import get_detector
from app.core.postprocess import draw_boxes


def _allowed(filename: str) -> bool:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return ext in Config.ALLOWED_EXTENSIONS


def _decode_image(file_bytes):
    """字节流解码为 OpenCV BGR 图像；失败返回 None。"""
    import cv2
    import numpy as np
    arr = np.frombuffer(file_bytes, np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    return img


def _save_image(img, sub_dir, prefix) -> str:
    """保存图像到 uploads/YYYYMMDD/，返回相对访问 URL。"""
    import cv2
    day = datetime.now().strftime("%Y%m%d")
    folder = Config.UPLOAD_DIR / day
    folder.mkdir(parents=True, exist_ok=True)
    fname = f"{prefix}_{uuid.uuid4().hex[:8]}.jpg"
    abs_path = folder / fname
    cv2.imwrite(str(abs_path), img)
    return f"/uploads/{day}/{fname}"


def _pick_main_category(items):
    """从目标列表中取置信度最高者作为主类别。"""
    if not items:
        return None
    top = max(items, key=lambda x: x["confidence"])
    return top


def detect_from_file(user, file_storage, source="upload") -> dict:
    """处理上传图片文件，完成识别并入库。"""
    filename = file_storage.filename or "upload.jpg"
    if not _allowed(filename):
        raise ValueError("仅支持 jpg/jpeg/png/webp 格式图片")

    file_bytes = file_storage.read()
    if len(file_bytes) > Config.MAX_UPLOAD_MB * 1024 * 1024:
        raise ValueError(f"图片大小不能超过 {Config.MAX_UPLOAD_MB}MB")

    img = _decode_image(file_bytes)
    if img is None:
        raise ValueError("图片损坏或无法解析，请更换图片")

    result = get_detector().detect(img)
    items = result["items"]

    # 原图保存
    orig_url = _save_image(img, "orig", "orig")
    # 结果图画框保存
    result_img = draw_boxes(img, items)
    result_url = _save_image(result_img, "result", "result")

    main = _pick_main_category(items)
    category = None
    category_code = category_name = None
    confidence = None
    if main:
        category_code = main["categoryCode"]
        category_name = main["categoryName"]
        confidence = main["confidence"]
        category = GarbageCategory.query.filter_by(code=category_code).first()

    record = DetectRecord(
        user_id=user.id,
        image_url=orig_url,
        result_url=result_url,
        image_name=filename,
        category_id=category.id if category else None,
        category_code=category_code,
        category_name=category_name,
        confidence=confidence,
        boxes_count=len(items),
        result_json=json.dumps(items, ensure_ascii=False),
        source=source,
    )
    db.session.add(record)
    # 识别奖励积分（可选激励）
    user.points = (user.points or 0) + 1
    db.session.commit()

    return _build_response(record, items, result)


def detect_from_frame(user, image_base64: str, source="camera") -> dict:
    """处理摄像头 base64 帧；默认不落库（可按需改为入库）。"""
    import base64
    if "," in image_base64:
        image_base64 = image_base64.split(",", 1)[1]
    try:
        file_bytes = base64.b64decode(image_base64)
    except Exception:
        raise ValueError("base64 图像数据无效")

    img = _decode_image(file_bytes)
    if img is None:
        raise ValueError("视频帧解析失败")

    result = get_detector().detect(img)
    items = result["items"]
    main = _pick_main_category(items)

    # 摄像头帧不落库，仅返回结构化结果与临时结果图（返回 base64 便于前端叠加）
    import cv2
    result_img = draw_boxes(img, items)
    ok, buf = cv2.imencode(".jpg", result_img)
    result_b64 = "data:image/jpeg;base64," + base64.b64encode(buf.tobytes()).decode() if ok else None

    return {
        "items": items,
        "boxesCount": len(items),
        "main": main,
        "resultImage": result_b64,
        "mode": result["mode"],
        "model": result["model"],
        "modelName": result["modelName"],
        "mock": result["mock"],
    }


def _build_response(record: DetectRecord, items, result: dict) -> dict:
    main = _pick_main_category(items)
    category = None
    if main:
        cat = GarbageCategory.query.filter_by(code=main["categoryCode"]).first()
        category = {
            "code": main["categoryCode"],
            "name": main["categoryName"],
            "color": cat.color if cat else None,
            "confidence": main["confidence"],
        }
    return {
        "recordId": record.id,
        "imageUrl": record.image_url,
        "resultUrl": record.result_url,
        "category": category,
        "items": items,
        "boxesCount": record.boxes_count,
        "mode": result["mode"],
        "model": result["model"],
        "modelName": result["modelName"],
        "mock": result["mock"],
    }
