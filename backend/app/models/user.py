"""用户表模型。"""
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db


class User(db.Model):
    __tablename__ = "sys_user"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    nickname = db.Column(db.String(50), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user")  # admin / user
    avatar = db.Column(db.String(255), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    email = db.Column(db.String(100), nullable=True)
    points = db.Column(db.Integer, default=0)
    status = db.Column(db.SmallInteger, default=1)  # 1 启用 / 0 禁用
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    # 关联：一个用户多条识别记录
    records = db.relationship("DetectRecord", backref="user", lazy="dynamic", cascade="all, delete-orphan")

    def set_password(self, raw_password: str):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password_hash, raw_password)

    def to_dict(self, include_stats=False):
        data = {
            "id": self.id,
            "username": self.username,
            "nickname": self.nickname,
            "role": self.role,
            "avatar": self.avatar,
            "phone": self.phone,
            "email": self.email,
            "points": self.points,
            "status": self.status,
            "createdAt": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None,
        }
        if include_stats:
            data["recordCount"] = self.records.count()
        return data
