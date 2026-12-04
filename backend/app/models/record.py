"""识别记录表模型。"""
from datetime import datetime
from app.extensions import db


class DetectRecord(db.Model):
    __tablename__ = "detect_record"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("sys_user.id"), nullable=False, index=True)
    image_url = db.Column(db.String(255), nullable=False)
    result_url = db.Column(db.String(255), nullable=True)
    image_name = db.Column(db.String(255), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey("garbage_category.id"), nullable=True)
    category_code = db.Column(db.String(20), nullable=True)
    category_name = db.Column(db.String(50), nullable=True)
    confidence = db.Column(db.Float, nullable=True)
    boxes_count = db.Column(db.Integer, default=0)
    result_json = db.Column(db.Text, nullable=True)
    source = db.Column(db.String(10), default="upload")  # upload / camera
    created_at = db.Column(db.DateTime, default=datetime.now, index=True)

    category = db.relationship("GarbageCategory", lazy="joined")

    def to_dict(self, items=None):
        return {
            "id": self.id,
            "userId": self.user_id,
            "username": self.user.nickname if self.user else None,
            "imageUrl": self.image_url,
            "resultUrl": self.result_url,
            "imageName": self.image_name,
            "categoryId": self.category_id,
            "categoryCode": self.category_code,
            "categoryName": self.category_name,
            "categoryColor": self.category.color if self.category else None,
            "confidence": self.confidence,
            "boxesCount": self.boxes_count,
            "items": items if items is not None else self._parse_items(),
            "source": self.source,
            "createdAt": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None,
        }

    def _parse_items(self):
        """解析 result_json 为列表；解析失败返回空列表。"""
        import json
        if not self.result_json:
            return []
        try:
            return json.loads(self.result_json)
        except (ValueError, TypeError):
            return []
