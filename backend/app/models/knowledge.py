"""知识文章表模型。"""
from datetime import datetime
from app.extensions import db


class KnowledgeArticle(db.Model):
    __tablename__ = "knowledge_article"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(100), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey("garbage_category.id"), nullable=True)
    cover = db.Column(db.String(255), nullable=True)
    summary = db.Column(db.String(300), nullable=True)
    content = db.Column(db.Text, nullable=False)
    views = db.Column(db.Integer, default=0)
    status = db.Column(db.SmallInteger, default=1)  # 1 发布 / 0 草稿
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    category = db.relationship("GarbageCategory", lazy="joined")

    def to_dict(self, detail=False):
        data = {
            "id": self.id,
            "title": self.title,
            "categoryId": self.category_id,
            "categoryCode": self.category.code if self.category else None,
            "categoryName": self.category.name if self.category else None,
            "categoryColor": self.category.color if self.category else None,
            "cover": self.cover,
            "summary": self.summary,
            "views": self.views,
            "status": self.status,
            "createdAt": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None,
        }
        if detail:
            data["content"] = self.content
            data["updatedAt"] = self.updated_at.strftime("%Y-%m-%d %H:%M:%S") if self.updated_at else None
        return data
