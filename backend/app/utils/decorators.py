"""权限装饰器：角色校验。后端必须二次校验，前端隐藏不作为安全边界。"""
from functools import wraps
from flask_jwt_extended import get_jwt_identity
from app.extensions import db
from app.models.user import User
from app.utils.response import error


def _current_user():
    """从 JWT 解析当前用户；不存在或被禁用返回 None。"""
    identity = get_jwt_identity()
    if not identity:
        return None
    user = db.session.get(User, int(identity))
    if not user or user.status != 1:
        return None
    return user


def login_required(fn):
    """登录校验（JWT 已由 flask-jwt-extended 注入，这里补充禁用账号拦截）。"""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = _current_user()
        if not user:
            return error("未登录或账号已被禁用", 401)
        return fn(user, *args, **kwargs)
    return wrapper


def admin_required(fn):
    """管理员角色校验。"""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = _current_user()
        if not user:
            return error("未登录或账号已被禁用", 401)
        if user.role != "admin":
            return error("无管理员权限", 403)
        return fn(user, *args, **kwargs)
    return wrapper
