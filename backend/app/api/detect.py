"""识别模块蓝图：上传图片识别 / 摄像头逐帧识别 / 多模型查询与切换。"""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required

from app.services import detect_service
from app.utils.response import success, error
from app.utils.decorators import login_required
from app.core.detector import get_detector
from app.core.categories import CATEGORY_META

bp = Blueprint("detect", __name__, url_prefix="/api/detect")


@bp.get("/engine")
@jwt_required()
@login_required
def engine_status(user):
    """返回当前激活模型与推理模式信息，供前端展示模型标识。"""
    detector = get_detector()
    active = detector.status()["activeModel"]
    return success({
        **active,
        "categories": [
            {"code": c["code"], "name": c["name"], "color": c["color"]}
            for c in CATEGORY_META
        ],
    })


@bp.get("/models")
@jwt_required()
@login_required
def list_models(user):
    """返回全部预置模型与当前激活模型。"""
    return success(get_detector().status())


@bp.post("/models/switch")
@jwt_required()
@login_required
def switch_model(user):
    """全局切换当前检测模型。"""
    data = request.get_json(silent=True) or {}
    key = data.get("key")
    try:
        get_detector().switch(key)
    except ValueError as e:
        return error(str(e), 400)
    return success(get_detector().status(), "检测模型已切换")


@bp.post("/image")
@jwt_required()
@login_required
def detect_image(user):
    if "file" not in request.files:
        return error("未上传图片文件", 400)
    file = request.files["file"]
    if not file or not file.filename:
        return error("图片文件为空", 400)
    try:
        result = detect_service.detect_from_file(user, file, source="upload")
    except ValueError as e:
        return error(str(e), 400)
    except Exception:
        return error("识别服务异常，请稍后重试", 500)
    return success(result, "识别完成")


@bp.post("/frame")
@jwt_required()
@login_required
def detect_frame(user):
    data = request.get_json(silent=True) or {}
    image_b64 = data.get("imageBase64")
    if not image_b64:
        return error("缺少视频帧数据", 400)
    try:
        result = detect_service.detect_from_frame(user, image_b64, source="camera")
    except ValueError as e:
        return error(str(e), 400)
    except Exception:
        return error("识别服务异常", 500)
    return success(result, "识别完成")
