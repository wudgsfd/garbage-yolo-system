"""垃圾分类字典表模型。"""
from app.extensions import db


class GarbageCategory(db.Model):
    __tablename__ = "garbage_category"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    name = db.Column(db.String(50), nullable=False)
    color = db.Column(db.String(20), nullable=False)
    icon = db.Column(db.String(50), nullable=True)
    description = db.Column(db.String(500), nullable=True)
    disposal_tip = db.Column(db.String(500), nullable=True)
    examples = db.Column(db.String(500), nullable=True)
    sort_order = db.Column(db.Integer, default=0)
    status = db.Column(db.SmallInteger, default=1)

    def to_dict(self):
        return {
            "id": self.id,
            "code": self.code,
            "name": self.name,
            "color": self.color,
            "icon": self.icon,
            "description": self.description,
            "disposalTip": self.disposal_tip,
            "examples": self.examples.split("，") if self.examples else [],
            "sortOrder": self.sort_order,
        }
