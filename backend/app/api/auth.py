"""认证模块蓝图：注册 / 登录 / 资料 / 改密。"""
from flask import Blueprint, request
from flask_jwt_extended import create_access_token, jwt_required

from app.services import user_service
from app.utils.response import success, error
from app.utils.decorators import login_required

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    try:
        user = user_service.register(
            username=data.get("username"),
            password=data.get("password"),
            nickname=data.get("nickname"),
            phone=data.get("phone"),
            email=data.get("email"),
        )
    except ValueError as e:
        return error(str(e), 400)
    return success(user.to_dict(), "注册成功")


@bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    try:
        user = user_service.authenticate(data.get("username"), data.get("password"))
    except ValueError as e:
        return error(str(e), 401)
    access_token = create_access_token(identity=str(user.id))
    return success({
        "accessToken": access_token,
        "user": user.to_dict(),
    }, "登录成功")


@bp.get("/profile")
@jwt_required()
@login_required
def profile(user):
    return success(user.to_dict())


@bp.put("/profile")
@jwt_required()
@login_required
def update_profile(user):
    data = request.get_json(silent=True) or {}
    user = user_service.update_profile(
        user, nickname=data.get("nickname"), avatar=data.get("avatar"),
        phone=data.get("phone"), email=data.get("email"),
    )
    return success(user.to_dict(), "资料已更新")


@bp.put("/password")
@jwt_required()
@login_required
def change_password(user):
    data = request.get_json(silent=True) or {}
    try:
        user_service.change_password(user, data.get("oldPassword"), data.get("newPassword"))
    except ValueError as e:
        return error(str(e), 400)
    return success({}, "密码修改成功")
