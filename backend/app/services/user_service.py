"""用户与鉴权业务逻辑。"""
import re

from app.extensions import db
from app.models.user import User


def register(username, password, nickname=None, phone=None, email=None):
    username = (username or "").strip()
    # 校验规则：用户名 4~20 位；密码 ≥ 6 位
    if not re.fullmatch(r"[A-Za-z0-9_]{4,20}", username):
        raise ValueError("用户名为 4~20 位字母、数字或下划线")
    if not password or len(password) < 6:
        raise ValueError("密码长度不能少于 6 位")
    if User.query.filter_by(username=username).first():
        raise ValueError("用户名已被注册")

    nickname = nickname or f"用户{username[-4:]}"
    user = User(username=username, nickname=nickname, role="user",
                phone=phone, email=email, points=0, status=1)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return user


def authenticate(username, password):
    user = User.query.filter_by(username=(username or "").strip()).first()
    if not user or not user.check_password(password or ""):
        raise ValueError("账号或密码错误")
    if user.status != 1:
        raise ValueError("账号已被禁用，请联系管理员")
    return user


def update_profile(user, nickname=None, avatar=None, phone=None, email=None):
    if nickname is not None:
        user.nickname = nickname.strip() or user.nickname
    if avatar is not None:
        user.avatar = avatar
    if phone is not None:
        user.phone = phone
    if email is not None:
        user.email = email
    db.session.commit()
    return user


def change_password(user, old_password, new_password):
    if not user.check_password(old_password or ""):
        raise ValueError("原密码不正确")
    if not new_password or len(new_password) < 6:
        raise ValueError("新密码长度不能少于 6 位")
    user.set_password(new_password)
    db.session.commit()
    return user


# ===== 管理员 =====

def list_users(page, page_size, keyword=None, status=None):
    query = User.query
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(db.or_(
            User.username.like(like), User.nickname.like(like), User.phone.like(like)))
    if status is not None and status != "":
        query = query.filter(User.status == int(status))
    total = query.count()
    users = query.order_by(User.id.asc()) \
        .offset((page - 1) * page_size).limit(page_size).all()
    return [u.to_dict(include_stats=True) for u in users], total


def set_user_status(target: User, status: int):
    target.status = 1 if int(status) == 1 else 0
    db.session.commit()
    return target


def set_user_role(admin: User, target: User, role: str):
    if role not in ("admin", "user"):
        raise ValueError("角色只能是 admin 或 user")
    # 保留至少一个超级管理员：禁止把最后一个 admin 降为 user
    if target.role == "admin" and role == "user":
        admin_count = User.query.filter_by(role="admin").count()
        if admin_count <= 1:
            raise ValueError("系统至少需要保留一个管理员")
    target.role = role
    db.session.commit()
    return target
